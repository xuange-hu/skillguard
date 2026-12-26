from pathlib import Path

import pytest

from skillguard.model import Skill, SkillError, _detect_obfuscation, load


def _write(path: Path, name: str, text: str) -> Path:
    p = path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def test_load_skill(tmp_path):
    _write(tmp_path, "SKILL.md", "# my skill\n")
    _write(tmp_path / "scripts", "sync.py", "print('hi')\n")
    sk = load(tmp_path)
    assert isinstance(sk, Skill)
    assert sk.scripts[0].name == "sync.py"
    assert sk.has_manifest is False


def test_load_with_manifest(tmp_path):
    _write(tmp_path, "SKILL.md", "# skill\n")
    _write(tmp_path, "INTEGRITY", "abc123\n")
    sk = load(tmp_path)
    assert sk.has_manifest is True


def test_missing_dir(tmp_path):
    with pytest.raises(SkillError):
        load(tmp_path / "gone")


def test_detect_obfuscation_true():
    blob = "QUJDREVGR0hJSktMTU5PUFFSU1RVVldYWVphYmNkZWZnaGlqa2xtbm9wcXJzdHV2d3h5ejAxMjM0NTY3ODk="
    assert _detect_obfuscation(f"exec(base64.b64decode('{blob}'))") is True


def test_detect_obfuscation_plain():
    assert _detect_obfuscation("print('hello')") is False
