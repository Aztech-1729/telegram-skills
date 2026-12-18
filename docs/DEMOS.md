# Try the examples

Use a disposable checkout and virtual environment. These examples are shipped
with the pack; their offline tests do not need Telegram credentials. The pack
is not a deployed service.

## 1. Python bot: a runnable aiogram starter

From the repository root on a POSIX shell (on Windows use the equivalent
virtual-environment activation):

```sh
python -m venv .venv
. .venv/bin/activate
cd telegram-bot-aiogram/assets/starter
python -m pip install -r requirements.txt
python offline_check.py
```

The [starter](../telegram-bot-aiogram/assets/starter/bot.py) demonstrates
polling, routing, callback handling and conversational state. To run it live,
configure a dedicated development bot's BOT_TOKEN through your environment or
secret manager, then run `python bot.py`. Do not use a production token,
share a token in an issue or run two receivers on one bot token.

## 2. Mini App: signed login and a todo list

From the repository root with the development dependencies installed:

```sh
python -m pip install -r requirements-dev.txt
cd telegram-bot-miniapps/scripts
python -m unittest discover -p 'test_*.py'
node --test test_frontend.mjs
```

The [frontend](../telegram-bot-miniapps/assets/todo/index.html) and
[FastAPI backend](../telegram-bot-miniapps/assets/todo/app.py) are included.
The tests cover selected authentication, session, storage and frontend
recovery behavior. For live testing, follow the
[Mini App guide](../telegram-bot-miniapps/references/guide.md) and use a
dedicated bot and HTTPS origin. A standalone browser without signed Telegram
initData cannot authenticate to the real app.

## 3. Payments and reliability without moving money

From the repository root, with development dependencies installed:

```sh
python -m unittest discover -s telegram-bot-payments-stars/scripts -p 'test_*.py'
python -m unittest discover -s telegram-bot-advanced-features/scripts -p 'test_*.py'
```

These suites exercise selected ledger and delivery failure paths using
local data. They do not charge users or prove production payment handling.

## What to show when sharing a demo

Record the exact commit, language and dependency versions, the actual result,
and whether the scenario is offline, a mock, or a live development bot.
Do not present screenshots of a mock as evidence of live Telegram behavior.
