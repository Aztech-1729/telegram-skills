"""Offline state/filter checks. Does not start polling or connect to Redis."""

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from aiogram import Bot
from aiogram.filters import CommandObject
from aiogram.methods import AnswerCallbackQuery, GetMe
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotFullInfo, CallbackQuery, Update, User

import bot


class StarterChecks(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.storage = MemoryStorage()
        self.state = FSMContext(self.storage, StorageKey(bot_id=1, chat_id=10, user_id=20))

    async def asyncTearDown(self):
        await self.storage.close()

    async def test_form_rejects_age_without_ending(self):
        await self.state.set_state(bot.Form.age)
        await self.state.set_data({"name": "A&B"})
        for invalid in ("yes", "131", "-1", "9" * 100):
            message = SimpleNamespace(text=invalid, answer=AsyncMock())
            await bot.receive_age(message, self.state)
            self.assertEqual(await self.state.get_state(), bot.Form.age.state)

    async def test_success_escapes_name_and_clears_state(self):
        await self.state.set_state(bot.Form.age)
        await self.state.set_data({"name": "<Ada>"})
        message = SimpleNamespace(text="30", answer=AsyncMock())
        await bot.receive_age(message, self.state)
        message.answer.assert_awaited_once_with("Demo response: &lt;Ada&gt;, age 30.")
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})

    async def test_cancellation_clears_partial_data(self):
        await self.state.set_state(bot.Form.name)
        await self.state.set_data({"partial": True})
        await bot.cancel(SimpleNamespace(answer=AsyncMock()), self.state)
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})

    async def test_callback_bound_and_router_subscription(self):
        packed = bot.MenuCB(action="close", owner=20).pack()
        self.assertEqual(bot.MenuCB.unpack(packed).action, "close")
        with self.assertRaises(ValueError):
            bot.MenuCB(action="x" * 65, owner=20).pack()
        dp = bot.build_dispatcher()
        self.assertEqual(set(dp.resolve_used_update_types()), {"message", "callback_query"})
        await dp.fsm.close()
        self.assertEqual(CommandObject(command="remind", args="30 Buy milk").args, "30 Buy milk")

    async def test_foreign_callback_cannot_edit(self):
        message = SimpleNamespace(edit_text=AsyncMock())
        query = SimpleNamespace(from_user=SimpleNamespace(id=99), message=message, answer=AsyncMock())
        await bot.close_menu(query, bot.MenuCB(action="close", owner=20))
        query.answer.assert_awaited_once_with("This menu belongs to another user.", show_alert=True)
        message.edit_text.assert_not_awaited()

    async def test_get_me_returns_bot_full_info(self):
        self.assertIs(GetMe.__returning__, BotFullInfo)
        self.assertNotIn("last_name", BotFullInfo.model_fields)

    async def test_authorized_inline_callback_edits_without_message(self):
        client = SimpleNamespace(edit_message_text=AsyncMock())
        query = SimpleNamespace(from_user=SimpleNamespace(id=20), message=None,
                                inline_message_id="inline-demo", bot=client,
                                answer=AsyncMock())
        await bot.close_menu(query, bot.MenuCB(action="close", owner=20))
        query.answer.assert_awaited_once_with()
        client.edit_message_text.assert_awaited_once_with(
            text="Menu closed.", inline_message_id="inline-demo", reply_markup=None
        )

    async def test_redis_state_and_locks_are_namespaced_by_bot(self):
        dp = bot.build_dispatcher("redis://localhost:6379/15")
        try:
            storage = dp.fsm.storage
            first = StorageKey(bot_id=1, chat_id=10, user_id=20)
            second = StorageKey(bot_id=2, chat_id=10, user_id=20)
            self.assertNotEqual(storage.key_builder.build(first, "state"), storage.key_builder.build(second, "state"))
            self.assertIs(dp.fsm.events_isolation.key_builder, storage.key_builder)
            self.assertNotEqual(storage.key_builder.build(first, "lock"), storage.key_builder.build(second, "lock"))
        finally:
            await dp.fsm.close()

    async def test_stale_callback_dispatch_acknowledges_without_edit(self):
        dp = bot.build_dispatcher()
        client = Bot(token="123456:offline-placeholder")
        client.session = AsyncMock()
        try:
            update = Update(update_id=1, callback_query=CallbackQuery(
                id="offline", from_user=User(id=20, is_bot=False, first_name="Ada"),
                chat_instance="chat", data="old:unknown",
            ))
            await dp.feed_update(client, update)
            client.session.assert_awaited_once()
            request = client.session.await_args.args[1]
            self.assertIsInstance(request, AnswerCallbackQuery)
            self.assertEqual(request.text, "This menu expired. Open /menu again.")
        finally:
            await dp.fsm.close()
            await client.session.close()

    async def test_failed_completion_preserves_state(self):
        await self.state.set_state(bot.Form.age)
        await self.state.set_data({"name": "Ada"})
        message = SimpleNamespace(text="30", answer=AsyncMock(side_effect=RuntimeError("offline failure")))
        with self.assertRaises(RuntimeError):
            await bot.receive_age(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.age.state)
        self.assertEqual(await self.state.get_data(), {"name": "Ada"})

    async def test_failed_next_prompt_keeps_name_step_until_retry(self):
        await self.state.set_state(bot.Form.name)
        await self.state.set_data({"draft": "retained"})
        message = SimpleNamespace(text="Ada", answer=AsyncMock(side_effect=RuntimeError("offline failure")))
        with self.assertRaises(RuntimeError):
            await bot.receive_name(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.name.state)
        self.assertEqual(await self.state.get_data(), {"draft": "retained"})
        message.answer = AsyncMock()
        await bot.receive_name(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.age.state)
        self.assertEqual(await self.state.get_data(), {"draft": "retained", "name": "Ada"})
        message.answer.assert_awaited_once_with("How old are you? Send an integer from 0 to 130.")

    async def test_failed_reentry_keeps_existing_answers_until_retry(self):
        await self.state.set_state(bot.Form.age)
        await self.state.set_data({"name": "Ada"})
        message = SimpleNamespace(answer=AsyncMock(side_effect=RuntimeError("offline failure")))
        with self.assertRaises(RuntimeError):
            await bot.begin_form(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.age.state)
        self.assertEqual(await self.state.get_data(), {"name": "Ada"})
        message.answer = AsyncMock()
        await bot.begin_form(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.name.state)
        self.assertEqual(await self.state.get_data(), {})

    async def test_failed_cancellation_keeps_existing_answers_until_retry(self):
        await self.state.set_state(bot.Form.age)
        await self.state.set_data({"name": "Ada"})
        message = SimpleNamespace(answer=AsyncMock(side_effect=RuntimeError("offline failure")))
        with self.assertRaises(RuntimeError):
            await bot.cancel(message, self.state)
        self.assertEqual(await self.state.get_state(), bot.Form.age.state)
        self.assertEqual(await self.state.get_data(), {"name": "Ada"})
        message.answer = AsyncMock()
        await bot.cancel(message, self.state)
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})


if __name__ == "__main__":
    unittest.main()
