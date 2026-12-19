from fearModule import Command, Module
from pyrogram import Client
from pyrogram.enums import ParseMode
from pyrogram.types import Message

command = Command.user("example", "Example command")


@command.on_message(me_only=True)
async def example_handler(client: Client, message: Message) -> None:
    client = Module.castUser(client)

    if message.chat:
        await message.edit(
            "**Example module message edit**", parse_mode=ParseMode.MARKDOWN
        )
