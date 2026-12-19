from typing import TYPE_CHECKING

from fearModule import FearClient, Module

if TYPE_CHECKING:
    from handlers import sleep

from .handlers import sleep  # ty: ignore[import-not-found]


class Sleep(Module):
    name: str = "Sleep"
    version: str = "1.0.3"
    author: str = "Keva1z"

    def __init__(self, client: FearClient) -> None:
        super().__init__(client)

    def on_load(self) -> None:
        self.add_commands([sleep.command_sleep, sleep.command_exclude])

    def on_unload(self) -> None:
        pass
