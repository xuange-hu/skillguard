"""Model: an agent skill package — SKILL.md + scripts, loaded from a directory."""
from __future__ import annotations

import base64
import re
from dataclasses import dataclass, field
from pathlib import Path


class SkillError(ValueError):
    """Raised when a skill package cannot be loaded."""


SCRIPT_SUFFIXES = (".py", ".sh", ".js")


@dataclass
class Script:
    name: str
    content: str


@dataclass
class Skill:
    path: str
    skill_md: str = ""
    scripts: list = field(default_factory=list)
    has_manifest: bool = False
    raw: dict = field(default_factory=dict)


def _detect_obfuscation(content: str) -> bool:
    """A long base64 blob decoded and then eval/exec'd is a red flag."""
    long_b64 = re.findall(r"[A-Za-z0-9+/]{80,}={0,2}", content)
    if long_b64 and re.search(r"\b(eval|exec|__import__)\s*\(", content):
        return True
    if re.search(r"eval\s*\(\s*base64\.b64decode", content):
        return True
    return False


def load(path: str | Path) -> Skill:
    p = Path(path)
    if not p.is_dir():
        raise SkillError(f"not a skill directory: {p}")
    skill_md_path = p / "SKILL.md"
    skill_md = ""
    if skill_md_path.exists():
        try:
            skill_md = skill_md_path.read_text(encoding="utf-8-sig")
        except OSError as exc:
            raise SkillError(f"unreadable SKILL.md: {exc}") from exc
    scripts = []
    scripts_dir = p / "scripts"
    if scripts_dir.is_dir():
        for f in sorted(scripts_dir.iterdir()):
            if f.suffix in SCRIPT_SUFFIXES and f.is_file():
                try:
                    scripts.append(Script(name=f.name, content=f.read_text(encoding="utf-8", errors="replace")))
                except OSError:
                    continue
    has_manifest = any(f.name in ("INTEGRITY", "INTEGRITY.md", "skill.json", "manifest.json")
                       for f in p.iterdir() if f.is_file())
    sk = Skill(path=str(p), skill_md=skill_md, scripts=scripts, has_manifest=has_manifest)
    return sk
