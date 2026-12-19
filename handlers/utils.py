import time

from pyrogram import Client, raw
from pyrogram.errors.rpc_error import RPCError


async def is_chat_muted(client: Client, chat_id: int) -> bool:
    peer = await client.resolve_peer(chat_id)

    if not peer:
        raise RPCError("Cant parse Peer on 'is_chat_muted'")

    settings = await client.invoke(
        raw.functions.account.GetNotifySettings(
            peer=raw.types.InputNotifyPeer(peer=peer),
        )
    )

    mute_until = settings.mute_until

    if mute_until is None or mute_until == 0:
        return False

    return mute_until > int(time.time())
