from fearModule import FearClient, Module

from handlers import sleep


class Sleep(Module):
    name: str = "Sleep"
    version: str = "1.0.0"
    author: str = "Keva1z"

    def __init__(self, client: FearClient) -> None:
        super().__init__(client)

    def on_load(self) -> None:
        self.add_commands([sleep.command_sleep, sleep.command_exclude])

    def on_unload(self) -> None:
        pass
