# Release and launch checklist

After the adoption PR merges and the exact main revision passes validation,
publish a release using a previously unused tag. Confirm whether the existing
plugin version 1.1.7 is suitable; do not overwrite an existing tag.

```sh
gh release create v1.1.7 --repo Aztech-1729/telegram-skills --target main --title "Telegram Skills v1.1.7" --notes-file docs/RELEASE_NOTES.md
```

Suggested repository description:
**21 Telegram agent skills for bots, Mini Apps and MTProto across seven languages. Tested starters for Codex, Claude Code and OpenCode.**

Suggested additional topics (within GitHub's limit):
agent-skills, ai-agents, telegram, telegram-bot, telegram-mini-apps, mtproto,
bot-api, codex, claude-code, opencode, python, golang, typescript, rust,
java, dotnet, php, aiogram, grammY (lowercase grammy), developer-tools.

Skills.sh discovers public skills from genuine installs using its CLI. The
root grouping file customizes the directory view when available; there is
no separate leaderboard submission. Do not generate fake installs or stars.

## Announcement copy

I built Telegram Skills: 21 reusable skills for AI coding agents to build
Telegram bots and Mini Apps across Python, Go, TypeScript/JavaScript, Java,
.NET, PHP and Rust. Includes runnable starters, UI/UX guidance, Stars payments,
MTProto and offline validation.

Install: `npx skills add Aztech-1729/telegram-skills --all`

Source: https://github.com/Aztech-1729/telegram-skills

I would love feedback on missing APIs, example quality and which framework
you use. Live deployment and payments still need separate testing.

Adapt this for X, relevant developer forums or a Show HN submission. Follow
each community's self-promotion rules, disclose that you maintain the project,
and avoid duplicate posts. No paid or artificial engagement.
