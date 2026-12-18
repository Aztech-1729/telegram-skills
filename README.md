<p align="center">
  <img src="assets/plugin-icon.svg" width="72" alt="Telegram Skills">
</p>
<h1 align="center">Telegram Skills</h1>
<p align="center">Build Telegram bots and Mini Apps with your AI coding agent.</p>
<p align="center">
  <a href="https://github.com/Aztech-1729/telegram-skills/actions/workflows/validate.yml"><img src="https://github.com/Aztech-1729/telegram-skills/actions/workflows/validate.yml/badge.svg" alt="Validation"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT license"></a>
  <a href="https://skills.sh/aztech-1729/telegram-skills"><img src="https://skills.sh/b/aztech-1729/telegram-skills" alt="Skills.sh installs"></a>
</p>

**21 agent skills · 7 languages · Bot API + MTProto**

Practical instructions, API references and reusable starters for **Codex, Claude Code, OpenCode** and other compatible coding agents.

## Install

```sh
npx --yes skills add Aztech-1729/telegram-skills --all
```

Run in your project. Requires Node.js 22.20+, npm and Git. No Telegram token needed to install.

[Native plugins, global installs and updates →](docs/INSTALLATION.md)

## Start here

After installation, ask your agent:

> Build a Telegram bot using the skills in this project. Keep my existing framework, follow the relevant references and run offline tests.

Or ask it to build a Mini App, add Stars payments, design bot menus or review an existing bot.

## Framework skills

| Language | Frameworks |
|---|---|
| Python | [aiogram](telegram-bot-aiogram/SKILL.md) · [python-telegram-bot](telegram-bot-python-telegram-bot/SKILL.md) · [Telethon](telegram-bot-telethon/SKILL.md) |
| Go | [Bot API](telegram-bot-go-botapi/SKILL.md) · [gotd](telegram-bot-gotd/SKILL.md) · [gotd/contrib](telegram-bot-gotd-contrib/SKILL.md) |
| JavaScript / TypeScript | [grammY / Telegraf](telegram-bot-javascript/SKILL.md) |
| Java | [TelegramBots / Pengrad](telegram-bot-java/SKILL.md) |
| C# / .NET | [Telegram.Bot](telegram-bot-dotnet/SKILL.md) |
| PHP | [Telegram Bot SDK](telegram-bot-php/SKILL.md) |
| Rust | [teloxide](telegram-bot-rust/SKILL.md) |

## Feature and product skills

| Area | Skills |
|---|---|
| Core | [Fundamentals](telegram-bot-fundamentals/SKILL.md) · [Advanced features](telegram-bot-advanced-features/SKILL.md) · [Recipes](telegram-bot-recipes/SKILL.md) |
| Bot UI | [Keyboards](telegram-bot-keyboards-ui/SKILL.md) · [Rich messaging](telegram-bot-rich-messaging/SKILL.md) · [Bot UX](telegram-bot-ux/SKILL.md) |
| Mini Apps | [SDK & authentication](telegram-bot-miniapps/SKILL.md) · [Design](telegram-bot-miniapp-design/SKILL.md) · [Accessibility](telegram-bot-accessibility/SKILL.md) |
| Payments | [Telegram Stars](telegram-bot-payments-stars/SKILL.md) |

## Documentation

[Skill catalog & task bundles](docs/SKILL_CATALOG.md) · [Demos](docs/DEMOS.md) · [Validation](docs/VALIDATION.md) · [API versions](docs/RESEARCH.md) · [Maintenance](docs/AUTOMATION.md)

Automated checks cover installation, offline behavior and language builds. Live Telegram behavior and deployment require separate testing.

## Contributing

[Contribute](CONTRIBUTING.md) · [Report a security issue](SECURITY.md) · [MIT license](LICENSE)

If this pack helps you build something, consider starring the repository.
