# Contributing to Telegram Skills

Contributions that improve accuracy, usability and reproducible examples are welcome.
The pack has 21 skills across seven languages; changes should preserve that scope
and the framework already selected by an application.

## Where to start

- Report an incorrect SDK signature, outdated Telegram capability or broken example.
- Improve a starter with a deterministic regression test.
- Improve an installation instruction, accessibility pattern or task-routing example.

Before opening an issue, search existing reports. Include the affected skill path,
framework and exact dependency version, expected behavior, actual behavior, and
minimal reproduction. Use synthetic data and remove tokens, session strings,
personal data and account identifiers. For vulnerabilities, follow [SECURITY.md](SECURITY.md).

## Validate changes locally

From a checkout, with the prerequisites in the [installation guide](docs/INSTALLATION.md):

```sh
python -m pip install -r requirements-dev.txt
npm ci --ignore-scripts
python scripts/validate_pack.py
python scripts/run_offline_checks.py
python -m unittest discover -s tests -p 'test_*.py'
python scripts/check_installation.py
git diff --check
```

Run the affected starter's language-specific tests or build as well. See the
[validation record](docs/VALIDATION.md) for what CI covers and what requires
separate live verification.

## Pull request checklist

- Link primary sources for changed API behavior and record version assumptions.
- Keep instructions concise; put detailed examples in relevant references or assets.
- Update tests for changed behavior and report the actual checks run.
- Preserve protocol, permission, payment and security boundaries.
- Do not add credentials, personal data, generated debris or unsupported claims.
- Do not weaken required validation to obtain a green check.

The [automation guide](docs/AUTOMATION.md) explains maintenance and generated files.
Keep PRs focused. Maintainers review changes before merging; passing CI is not a
claim that live Telegram delivery, payments or deployment were verified.

By submitting a contribution, you agree to license your original contribution under the repository's [MIT license](LICENSE). Only submit material you have the right to share.
