# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Append-only registry of verified source identities and declared authority.

A registry profile records identity and institutional/expert context. It does
not decide whether a source supports a particular claim; that remains a
claim-specific task for the autonomous reviewer.
"""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlsplit
from uuid import uuid4


SOURCE_CATEGORIES = {
    "government_archive", "university", "peer_reviewed",
    "museum_library", "recognized_expert", "practitioner",
    "publisher", "general_website", "social_media", "unknown",
}


def _now():
    return datetime.now(timezone.utc)


def _iso_now():
    return _now().isoformat()


@dataclass
class TrustedSourceProfile:
    source_key: str
    display_name: str
    category: str
    official_urls: List[str]
    official_domains: List[str]
    expertise: List[str]
    authority_scopes: List[str]
    verification_evidence: List[str]
    independence_group: str = ""
    identity_verified: bool = False
    status: str = "provisional"
    verified_at: str = ""
    review_due_at: str = ""
    profile_version: int = 1
    profile_id: str = field(default_factory=lambda: str(uuid4()))
    recorded_at: str = field(default_factory=_iso_now)

    def validate(self):
        if not self.source_key.strip() or not self.display_name.strip():
            raise ValueError("source_key and display_name are required")
        if self.category not in SOURCE_CATEGORIES:
            raise ValueError("unsupported source category")
        if self.status not in {"verified", "provisional", "retired"}:
            raise ValueError("unsupported source profile status")
        if self.profile_version < 1:
            raise ValueError("profile_version must be positive")
        if not self.official_urls and not self.official_domains:
            raise ValueError("at least one official URL or domain is required")
        for value in self.official_urls:
            if urlsplit(value).scheme not in {"http", "https"} or not urlsplit(value).netloc:
                raise ValueError("official_urls must be absolute HTTP(S) URLs")
        for domain in self.official_domains:
            if not domain.strip() or "/" in domain or "://" in domain:
                raise ValueError("official_domains must contain host names only")
        if self.status == "verified":
            if not self.identity_verified or not self.verified_at or not self.review_due_at:
                raise ValueError("verified profiles require verified identity and verification/review dates")
            if not self.verification_evidence:
                raise ValueError("verified profiles require explicit verification evidence")
        if not self.authority_scopes:
            raise ValueError("authority_scopes must state the limited areas of authority")


class TrustedSourceRegistry:
    """Versioned JSONL registry; every profile revision is retained."""
    def __init__(self, path: str):
        self.path = Path(path)

    def record(self, profile: TrustedSourceProfile):
        profile.validate()
        previous = self.latest(profile.source_key)
        if previous and profile.profile_version <= previous["profile_version"]:
            raise ValueError("profile_version must increase; registry history is append-only")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event = {"event": "source_profile_recorded", "profile": asdict(profile),
                 "recorded_at": _iso_now()}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")

    def latest(self, source_key: str) -> Optional[dict]:
        if not self.path.exists():
            return None
        latest = None
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                event = json.loads(line)
                profile = event.get("profile", {})
                if profile.get("source_key") == source_key:
                    latest = profile
        return latest

    def history(self, source_key: str) -> List[dict]:
        if not self.path.exists():
            return []
        records = []
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    event = json.loads(line)
                    profile = event.get("profile", {})
                    if profile.get("source_key") == source_key:
                        records.append(profile)
        return records

    def resolve(self, source_uri: str) -> dict:
        """Match only explicitly registered official hosts/URLs; never infer trust."""
        parsed = urlsplit(source_uri)
        host = (parsed.hostname or "").casefold()
        exact_url = source_uri.rstrip("/").casefold()
        if not host:
            return {"registry_status": "unmatched", "profile": None}
        if not self.path.exists():
            return {"registry_status": "unmatched", "profile": None}
        keys = set()
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    profile = json.loads(line).get("profile", {})
                    domains = {d.casefold().removeprefix("www.") for d in profile.get("official_domains", [])}
                    urls = {u.rstrip("/").casefold() for u in profile.get("official_urls", [])}
                    if host.removeprefix("www.") in domains or exact_url in urls:
                        keys.add(profile.get("source_key"))
        keys.discard(None)
        if len(keys) != 1:
            status = "unmatched" if not keys else "ambiguous"
            return {"registry_status": status, "profile": None}
        profile = self.latest(next(iter(keys)))
        if profile is None or profile.get("status") == "retired":
            return {"registry_status": "retired", "profile": profile}
        if profile.get("status") != "verified" or not profile.get("identity_verified"):
            return {"registry_status": "provisional", "profile": profile}
        try:
            due = datetime.fromisoformat(profile["review_due_at"].replace("Z", "+00:00"))
            if due <= _now():
                return {"registry_status": "stale", "profile": profile}
        except (KeyError, ValueError, TypeError):
            return {"registry_status": "stale", "profile": profile}
        return {"registry_status": "verified", "profile": profile}
