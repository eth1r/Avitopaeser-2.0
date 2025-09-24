from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, Optional


class OutputDispatcher(ABC):
    @abstractmethod
    def dispatch(self, text: str) -> None:
        ...


class ConsoleDispatcher(OutputDispatcher):
    def dispatch(self, text: str) -> None:
        print(text)


class Forwarder(Protocol):
    def forward(self, payload: str) -> None:  # pragma: no cover
        ...


class ForwardingDispatcher(OutputDispatcher):
    def __init__(self, forwarder: Forwarder, tee_console: bool = True) -> None:
        self._forwarder = forwarder
        self._tee_console = tee_console

    def dispatch(self, text: str) -> None:
        if self._tee_console:
            print(text)
        self._forwarder.forward(text)



