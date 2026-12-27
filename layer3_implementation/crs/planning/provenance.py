# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

"""Revision-pinned identities and multi-parent derivation provenance."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


class IdentityKind(str, Enum):
    SOURCE_SCORE = "SOURCE_SCORE"
    SOURCE_EVENT = "SOURCE_EVENT"
    TAXONOMY = "TAXONOMY"
    EVIDENCE = "EVIDENCE"
    PROFILE = "PROFILE"
    ALGORITHM = "ALGORITHM"
    REVIEW = "REVIEW"
    PLAN = "PLAN"


@dataclass(frozen=True)
class PinnedIdentity:
    kind: IdentityKind
    identity: str
    revision: str
    uri: str | None = None
    sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.identity or not self.revision:
            raise ValueError("provenance identity and revision must be non-empty")
        if self.sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", self.sha256):
            raise ValueError("sha256 must contain exactly 64 hexadecimal characters")


@dataclass(frozen=True)
class DerivationActivity:
    activity_id: str
    algorithm: PinnedIdentity
    parent_refs: tuple[str, ...]
    output_refs: tuple[str, ...]
    configuration_sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.activity_id or not self.parent_refs or not self.output_refs:
            raise ValueError("derivation requires an ID, all parent refs and output refs")
        if self.configuration_sha256 is not None and not re.fullmatch(
            r"[0-9a-fA-F]{64}", self.configuration_sha256
        ):
            raise ValueError("configuration_sha256 must be 64 hexadecimal characters")


@dataclass(frozen=True)
class ProvenanceRecord:
    record_id: str
    identities: tuple[PinnedIdentity, ...]
    activities: tuple[DerivationActivity, ...] = ()

    def __post_init__(self) -> None:
        if not self.record_id:
            raise ValueError("record_id must be non-empty")
        keys = [(item.kind, item.identity, item.revision) for item in self.identities]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate pinned provenance identity")
        known = {item.identity for item in self.identities}
        pinned = {(item.kind, item.identity, item.revision) for item in self.identities}
        for activity in self.activities:
            if (activity.algorithm.kind, activity.algorithm.identity, activity.algorithm.revision) not in pinned:
                raise ValueError("derivation algorithm must be present as a revision-pinned identity")
            missing = set(activity.parent_refs + activity.output_refs) - known
            if missing:
                raise ValueError(f"derivation references unknown provenance identities: {sorted(missing)}")
