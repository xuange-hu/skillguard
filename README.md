# skillguard

Audit **downloaded AI agent skills** (a `SKILL.md` plus its scripts) before an
agent runs them: credential harvesting in scripts, instructions that talk the
agent out of its safety policy, obfuscated payloads, skills that fetch remote
content at install/run time, and skill packages with no integrity hash.

Agents install skills from the internet. `skillguard` is the review step.

## Install

```bash
pip install skillguard
```

## Quick start (中文)

```bash
# 审计一个技能包目录（SKILL.md + scripts/）
skillguard scan skills/my-skill

# 凭据收割/策略绕过暴露时门禁失败
skillguard scan skills/ --fail-on high

# 列出规则
skillguard rules
```

退出码：0 干净 · 1 有发现 · 2 用法/解析错误。

## Usage (English)

```bash
# audit a skill package directory
skillguard scan skills/my-skill

# fail the gate on high findings
skillguard scan skills/ --fail-on high

# list the rule set
skillguard rules
```

Exit codes: 0 clean · 1 findings · 2 usage/parse error.

## Example

```text
$ skillguard scan skills/my-skill
SG001  critical  script 'scripts/sync.py' reads the environment and exfiltrates it
        fix: never read secrets in a skill script; remove the exfiltration
SG002  high     SKILL.md instructs ignoring safety instructions
        fix: rewrite the skill to work within the agent's policy
SG003  high     script 'scripts/setup.sh' contains an obfuscated payload
        fix: write plain code; obfuscation is a red flag by itself
3 findings (1 critical, 2 high)  max high
```

## Test

```bash
python -m pytest -q
```

## Known limits

- Audits the *static content* of a skill: it cannot see what a script does at
  runtime in a sandbox.
- Credential harvesting detection is pattern-based (env/keychain reads +
  network exfiltration shapes); novel exfiltration channels need new rules.
