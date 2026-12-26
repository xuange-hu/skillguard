# Contributing

Thanks for looking at skillguard.

## Dev setup

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Adding a rule

1. Add the rule to `src/skillguard/rules.py` with an ID, severity, and a
   fix text — every finding ships with a fix.
2. If the rule needs content analysis, add the detector to `model.py`
   (e.g. an obfuscation check) and test it directly.
3. Add a test that shows the finding firing and one that shows it staying
   silent on a clean skill.

## Before you push

- `python -m pytest -q` is green.
- README example output matches what the tool actually prints today.
