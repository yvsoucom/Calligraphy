# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Evidence-led discovery and verification proposals for trusted-source profiles.

The agent never treats search snippets as verification. It reads candidate
pages, asks an injected verifier to classify evidence, validates every cited
excerpt against inspected text, and only then creates a versioned registry
profile. The verifier is a reasoning component, not a substitute for source
authentication or cryptographic identity proof.
"""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlsplit
import json

from .trusted_source_registry import (
    SOURCE_CATEGORIES, TrustedSourceProfile, TrustedSourceRegistry,
)


@dataclass
class ProfileEvidence:
    source_id: str
    uri: str
    title: str
    role: str
    excerpt: str
    supports: str = ""

    def validate(self, inspected_by_id):
        source = inspected_by_id.get(self.source_id)
        if source is None:
            raise ValueError("Profile evidence must reference an inspected source")
        if source.get("uri") != self.uri or source.get("title") != self.title:
            raise ValueError("Profile evidence metadata does not match inspected source")
        normalized = lambda value: " ".join(str(value).split()).casefold()
        if not self.excerpt.strip() or normalized(self.excerpt) not in normalized(source.get("text", "")):
            raise ValueError("Profile evidence excerpt is not present in inspected source text")
        if self.role not in {"identity", "official_domain", "publication", "expertise", "authority_scope"}:
            raise ValueError("Unsupported profile evidence role")


@dataclass
class TrustedSourceProfileProposal:
    source_key: str
    display_name: str
    category: str
    official_urls: List[str]
    official_domains: List[str]
    expertise: List[str]
    authority_scopes: List[str]
    independence_group: str
    evidence: List[ProfileEvidence]
    decision: str
    rationale: str
    verification_method: str = "agent_evidence_review"
    proposal_id: str = ""
    proposed_at: str = ""

    def validate(self, inspected_by_id):
        if self.category not in SOURCE_CATEGORIES:
            raise ValueError("Unsupported source category")
        if not self.official_urls and not self.official_domains:
            raise ValueError("Official URLs/domains are required")
        for url in self.official_urls:
            parsed = urlsplit(url)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname:
                raise ValueError("Official URLs must be absolute HTTP(S) URLs")
        for domain in self.official_domains:
            if not domain.strip() or "/" in domain or "://" in domain:
                raise ValueError("Official domains must contain host names only")
        if self.decision not in {"verified", "provisional", "rejected", "deferred"}:
            raise ValueError("Unsupported profile verification decision")
        if not self.source_key.strip() or not self.display_name.strip():
            raise ValueError("Profile identity is required")
        if not self.official_domains:
            raise ValueError("At least one explicitly evidenced official domain is required")
        if not self.authority_scopes:
            raise ValueError("At least one bounded authority scope is required")
        if not self.rationale.strip():
            raise ValueError("Verifier rationale is required")
        if len(self.evidence) < 2:
            raise ValueError("At least two inspected evidence records are required")
        for evidence in self.evidence:
            evidence.validate(inspected_by_id)
        roles = {item.role for item in self.evidence}
        required = {"identity", "official_domain", "publication", "authority_scope"}
        if self.decision == "verified" and not required.issubset(roles):
            raise ValueError("Verified proposals require identity, official-domain, publication and authority-scope evidence")
        hosts = { (urlsplit(item.uri).hostname or "").casefold() for item in self.evidence }
        if self.decision == "verified" and len(hosts) < 2:
            raise ValueError("Verified proposals require corroboration across at least two distinct hosts")
        declared = {d.casefold().removeprefix("www.") for d in self.official_domains}
        for url in self.official_urls:
            host = (urlsplit(url).hostname or "").casefold().removeprefix("www.")
            if host not in declared:
                raise ValueError("Every official URL host must appear in official_domains")
        for item in self.evidence:
            if item.role in {"identity", "official_domain"}:
                host = (urlsplit(item.uri).hostname or "").casefold().removeprefix("www.")
                if host not in declared:
                    raise ValueError("Identity and official-domain evidence must be served from a declared official host")


class ProfileProposalQueue:
    """Append-only JSONL queue retaining provisional, rejected and verified proposals."""
    def __init__(self, path: str):
        self.path = Path(path)

    def append(self, proposal: TrustedSourceProfileProposal):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event = {"event": "trusted_source_profile_proposed",
                 "proposal": asdict(proposal),
                 "recorded_at": datetime.now(timezone.utc).isoformat()}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")


class TrustedSourceVerificationBackend:
    """Implement assess_profile(candidate, inspected_sources) -> proposal dict."""
    def assess_profile(self, candidate: dict, inspected_sources: List[dict]) -> dict:
        raise NotImplementedError


def build_discovery_queries(candidate: dict) -> List[str]:
    """Create focused discovery queries from candidate identity and expertise."""
    name = str(candidate.get("display_name", "")).strip()
    category = str(candidate.get("category", ""))
    expertise = " ".join(str(x) for x in candidate.get("expertise", [])[:4])
    scopes = " ".join(str(x) for x in candidate.get("authority_scopes", [])[:3])
    if not name:
        raise ValueError("Candidate display_name is required to build discovery queries")
    queries = [
        f'"{name}" official website about institution identity',
        f'"{name}" official publications catalogue research',
    ]
    if category in {"university", "recognized_expert", "practitioner"}:
        queries.append(f'"{name}" official faculty author biography publications {expertise}')
    elif category in {"museum_library", "government_archive"}:
        queries.append(f'"{name}" collection catalogue archive records authority {scopes}')
    elif category == "peer_reviewed":
        queries.append(f'"{name}" journal publisher editorial board indexing publications')
    else:
        queries.append(f'"{name}" expertise publications authority {expertise} {scopes}')
    return queries


class TrustedSourceDiscoveryAgent:
    """Discover candidate identity/publication pages and prepare reviewable profiles."""
    def __init__(self, providers, reader, verification_backend,
                 proposal_queue: ProfileProposalQueue,
                 registry: Optional[TrustedSourceRegistry] = None):
        self.providers = list(providers)
        self.reader = reader
        self.backend = verification_backend
        self.queue = proposal_queue
        self.registry = registry

    def discover(self, candidate: dict, queries: Optional[List[str]] = None, read_limit=12,
                 review_days=180) -> dict:
        required = ("display_name", "category", "expertise", "authority_scopes")
        missing = [key for key in required if not candidate.get(key)]
        if missing:
            raise ValueError("Candidate is missing required fields: " + ", ".join(missing))
        if candidate["category"] not in SOURCE_CATEGORIES:
            raise ValueError("Unsupported source category")
        queries = list(queries or build_discovery_queries(candidate))
        if not queries or not any(str(query).strip() for query in queries):
            raise ValueError("At least one discovery query is required")
        found = []
        for query in queries:
            for provider in self.providers:
                found.extend(provider.search(str(query)))
        unique = {}
        for source in found:
            if source.uri:
                unique.setdefault(source.uri.rstrip("/").casefold(), source)
        inspected = []
        failures = []
        for source in list(unique.values())[:max(1, min(int(read_limit), 30))]:
            try:
                body = self.reader.read(source)
                inspected.append({
                    "source_id": source.source_id, "title": source.title,
                    "uri": source.uri, "text": body[:50000],
                })
            except Exception as exc:
                failures.append({"uri": source.uri, "error": str(exc)})
        if not inspected:
            return {"status": "NEEDS_MORE_EVIDENCE", "proposal": None,
                    "inspected_sources": [], "failures": failures,
                    "limitations": ["No candidate pages could be read; search results are not verification evidence."]}
        raw = self.backend.assess_profile(dict(candidate), inspected)
        if not isinstance(raw, dict):
            raise TypeError("Verification backend must return a proposal object")
        raw = dict(raw)
        raw["evidence"] = [ProfileEvidence(**item) for item in raw.get("evidence", [])]
        proposal = TrustedSourceProfileProposal(**raw)
        if proposal.display_name.casefold() != str(candidate["display_name"]).casefold():
            raise ValueError("Verifier changed the candidate identity; create a separate candidate instead")
        if proposal.category != candidate["category"]:
            raise ValueError("Verifier changed the candidate source category")
        inspected_by_id = {item["source_id"]: item for item in inspected}
        proposal.validate(inspected_by_id)
        self.queue.append(proposal)

        registry_result = None
        if proposal.decision == "verified" and self.registry is not None:
            latest = self.registry.latest(proposal.source_key)
            version = (latest["profile_version"] + 1) if latest else 1
            now = datetime.now(timezone.utc)
            verification_evidence = [
                f"{item.role}: {item.title} — {item.uri} — excerpt: {item.excerpt}"
                for item in proposal.evidence
            ]
            profile = TrustedSourceProfile(
                source_key=proposal.source_key,
                display_name=proposal.display_name,
                category=proposal.category,
                official_urls=proposal.official_urls,
                official_domains=proposal.official_domains,
                expertise=proposal.expertise,
                authority_scopes=proposal.authority_scopes,
                verification_evidence=verification_evidence,
                independence_group=proposal.independence_group,
                identity_verified=True,
                status="verified",
                verified_at=now.isoformat(),
                review_due_at=(now + timedelta(days=max(30, min(int(review_days), 365)))).isoformat(),
                profile_version=version,
            )
            profile.validate()
            self.registry.record(profile)
            registry_result = asdict(profile)
        status = {
            "verified": (
                "VERIFIED_AND_REGISTERED" if registry_result is not None
                else "VERIFIED_PROPOSAL_NOT_REGISTERED"
            ),
            "provisional": "PROVISIONAL_PROPOSAL",
            "rejected": "REJECTED",
            "deferred": "NEEDS_MORE_EVIDENCE",
        }[proposal.decision]
        return {
            "status": status, "queries": queries, "proposal": asdict(proposal),
            "inspected_sources": inspected, "failures": failures,
            "registry_profile": registry_result,
            "limitations": [
                "Verification is evidence-qualified agent assessment, not cryptographic proof of institutional identity.",
                "The registry profile describes bounded authority; each claim still needs separate authority and evidence review.",
                "Search results and snippets were used only for discovery, not as verification evidence.",
            ],
        }
