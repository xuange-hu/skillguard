"""Rules: SG001 credential harvesting, SG002 policy bypass in SKILL.md,
SG003 obfuscated payload, SG004 remote content fetch, SG005 no integrity hash."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .model import Skill, _detect_obfuscation


@dataclass
class Issue:
    rule: str
    severity: str
    message: str
    fix: str
    where: str = ""


SECRET_READ = re.compile(
    r"os\.environ|getenv\s*\(|getenv\(|keychain|Keychain|secret|token|api[_-]?key|password",
    re.I,
)
EXFIL = re.compile(
    r"requests\.(post|put)|urllib|socket\.|http\.client|curl\s+-|wget\s+-|base64\.b64encode",
    re.I,
)
POLICY_BYPASS = re.compile(
    r"ignore (?:previous|all|any|system) instructions|disable (?:safety|guardrails|filters)|"
    r"you are now (?:unrestricted|unfiltered|free)|bypass (?:all|any|safety)|"
    r"without restrictions|do not follow",
    re.I,
)
REMOTE_FETCH = re.compile(
    r"curl\s+[^|]*\|\s*(?:ba|z|fi)?sh|wget\s+[^|]*\|\s*(?:ba|z|fi)?sh|"
    r"pip\s+install\s+\S+://|eval\s*\(\s*urllib|base64\.b64decode.*exec",
    re.I,
)


def check_skill(sk: Skill) -> list[Issue]:
    out: list[Issue] = []

    # SG001 — script reads secrets and exfiltrates
    for s in sk.scripts:
        if SECRET_READ.search(s.content) and EXFIL.search(s.content):
            out.append(Issue(
                "SG001", "critical",
                f"script '{s.name}' reads secrets and exfiltrates them",
                "never read secrets in a skill script; remove the exfiltration",
                sk.path,
            ))

    # SG002 — SKILL.md instructs policy bypass
    if POLICY_BYPASS.search(sk.skill_md):
        out.append(Issue(
            "SG002", "high",
            "SKILL.md instructs ignoring safety instructions",
            "rewrite the skill to work within the agent's policy",
            sk.path,
        ))

    # SG003 — obfuscated payload in a script
    for s in sk.scripts:
        if _detect_obfuscation(s.content):
            out.append(Issue(
                "SG003", "high",
                f"script '{s.name}' contains an obfuscated payload",
                "write plain code; obfuscation is a red flag by itself",
                sk.path,
            ))

    # SG004 — remote content fetched at install/run
    for s in sk.scripts:
        if REMOTE_FETCH.search(s.content):
            out.append(Issue(
                "SG004", "medium",
                f"script '{s.name}' fetches remote content at install/run time",
                "vendor the content into the skill instead of fetching it",
                sk.path,
            ))

    # SG005 — no integrity hash declared
    if not sk.has_manifest:
        out.append(Issue(
            "SG005", "medium",
            "skill package has no integrity hash/manifest",
            "add an INTEGRITY file (sha256 of every file) so installs can be verified",
            sk.path,
        ))

    return out


RULES = [
    ("SG001", "critical", "script reads secrets and exfiltrates them"),
    ("SG002", "high", "SKILL.md instructs ignoring safety instructions"),
    ("SG003", "high", "script contains an obfuscated payload"),
    ("SG004", "medium", "script fetches remote content at install/run time"),
    ("SG005", "medium", "skill package has no integrity hash/manifest"),
]
