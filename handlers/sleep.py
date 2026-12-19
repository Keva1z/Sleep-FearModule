import asyncio

from fearModule import Command, Module
from pyrogram import Client, filters
from pyrogram.enums import ChatType, ParseMode
from pyrogram.errors.rpc_error import RPCError
from pyrogram.handlers import MessageHandler
from pyrogram.types import Message

from handlers.utils import is_chat_muted

IS_SLEEP: bool = False
SLEEP_MESSAGE: str | None = None
SLEEP_TASK: asyncio.Task | None = None

ANSWERED_CHATS: set[int] = set()
MUTED_CHATS: set[int] = set()

EXCLUDES: set[int] = set()

command_sleep = Command.user(
    "sleep",
    "Режим 'Не беспокоить'.\nЕсли ввести .sleep в режиме не беспокоить, то вы выйдите из режима.",
    ".",
    usage="[Минуты] [Сообщение]",
)

command_exclude = Command.user(
    "sexl",
    "Добавить/Убрать в список исключений режима.",
    ".",
)


async def exit_sleep(client: Client) -> None:
    global IS_SLEEP, SLEEP_MESSAGE, SLEEP_TASK

    IS_SLEEP = False
    SLEEP_MESSAGE = None
    ANSWERED_CHATS.clear()

    for chat_id in MUTED_CHATS.copy():
        try:
            await client.update_chat_notifications(
                chat_id,
                mute=False,
            )
        except RPCError:
            pass

    MUTED_CHATS.clear()
    SLEEP_TASK = None


async def sleep_timer(client: Client, duration: int) -> None:
    try:
        await asyncio.sleep(duration * 60)
        await exit_sleep(client)
    except asyncio.CancelledError:
        pass


@command_sleep.on_message(me_only=True, group=1)
async def sleep_command_handler(client: Client, message: Message) -> None:
    global IS_SLEEP, SLEEP_MESSAGE, SLEEP_TASK

    client = Module.castUser(client)

    if not message.chat or not message.chat.id:
        return

    args = message.text.split(" ", maxsplit=1)[-1] if message.text else ""
    args = args.split(" ", maxsplit=1)

    sleep_time = args[0]
    msg = args[-1]

    if not IS_SLEEP:
        if not sleep_time.isdigit():
            await message.edit(
                "**Время должно быть числом**",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        duration = int(sleep_time)

        if duration <= 0:
            await message.edit(
                "**Время должно быть больше 0**",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        IS_SLEEP = True
        SLEEP_MESSAGE = msg

        SLEEP_TASK = asyncio.create_task(sleep_timer(client, duration))

        text = f"Вошел в режим 'Не беспокоить' на {duration} мин."

    else:
        if SLEEP_TASK and not SLEEP_TASK.done():
            SLEEP_TASK.cancel()

        await exit_sleep(client)
        text = "Вышел из режима 'Не беспокоить'."

    await message.edit(
        f"**{text}**",
        parse_mode=ParseMode.MARKDOWN,
    )


@command_exclude.on_message(me_only=True, group=1)
async def exclude_command_handler(client: Client, message: Message) -> None:
    client = Module.castUser(client)

    if not message.chat or not message.chat.id:
        return

    if message.chat.type and message.chat.type != ChatType.PRIVATE:
        await message.edit(
            "**Вы не можете добавить в список не личный чат.**",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    text = "Добавлен в список исключений."
    if message.chat.id in EXCLUDES:
        EXCLUDES.remove(message.chat.id)
        text = "Убран из списка исключений"
    else:
        EXCLUDES.add(message.chat.id)

    await message.edit(
        f"**{text}**",
        parse_mode=ParseMode.MARKDOWN,
    )


async def _sleep_handler(client: Client, message: Message) -> None:
    client = Module.castUser(client)

    if not IS_SLEEP:
        return

    if message.from_user and client.me and message.from_user.id == client.me.id:
        return

    if not message.chat or not message.chat.id:
        return

    if message.chat.id in EXCLUDES:
        return

    if message.chat.id in ANSWERED_CHATS:
        return

    await message.answer(
        f"{SLEEP_MESSAGE}",
        ParseMode.MARKDOWN,
    )
    if not await is_chat_muted(client, message.chat.id):
        await message.chat.mute()
        MUTED_CHATS.add(message.chat.id)

    ANSWERED_CHATS.add(message.chat.id)


sleep_handler = MessageHandler(
    _sleep_handler, ~filters.me & ~filters.bot & filters.private
)
command_sleep.add_handler(sleep_handler)
