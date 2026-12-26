"""skillguard — AI agent skill supply-chain auditor."""
__version__ = "0.1.0"

from skillguard.model import Script, Skill, SkillError, _detect_obfuscation, load
from skillguard.rules import RULES, check_skill
from skillguard.engine import Report, exit_code, scan_file, scan_paths, summary_line

__all__ = [
    "Script", "Skill", "SkillError", "_detect_obfuscation", "load",
    "RULES", "check_skill",
    "Report", "exit_code", "scan_file", "scan_paths", "summary_line",
]
