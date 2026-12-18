# Security policy

This repository distributes Telegram development instructions and example code.
It does not operate a hosted Telegram bot or collect bot credentials.

## Report a vulnerability

Do not put tokens, API hashes, MTProto session strings, webhook secrets, private
chat data or working exploit details into a public issue or pull request.

Use [GitHub private vulnerability reporting](https://github.com/Aztech-1729/telegram-skills/security/advisories/new)
if available. If that form is unavailable, contact the repository maintainer
through their [GitHub profile](https://github.com/Aztech-1729) to arrange a private
reporting channel. Share a minimal, redacted reproduction, affected skill or
starter, dependency version, impact and proposed mitigation where possible.

If credentials have been exposed, revoke or rotate them with the relevant provider.
Deleting a public comment or commit alone does not make a leaked credential safe.

## Scope and expectations

Reports about unsafe guidance, authentication, session handling, webhook
verification, payments, dependency vulnerabilities and starter code are relevant.
Test against systems and accounts you own or have explicit permission to assess.
Use a dedicated development environment and synthetic data.

Automated checks exercise selected behavior and dependency builds; they do not
certify a deployment as secure. Review the [validation boundaries](docs/VALIDATION.md)
and applicable Telegram permissions before deploying an example.
