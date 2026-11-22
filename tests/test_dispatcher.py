import unittest
from typing import Any

from bot.dispatcher import Dispatcher
from bot.handlers.handler import HandlerStatus
from tests.fake import Fake


class DispatcherTest(unittest.TestCase):
    def test_stop_breaks_chain(self):
        calls = []

        class StopHandler:
            def can_handle(self, _: Any):
                return True

            def handle(self, _: Any, __: Any):
                calls.append(1)
                return HandlerStatus.STOP

        d = Dispatcher(Fake({}))
        d.add_handlers(StopHandler(), StopHandler())
        d.dispatch({"test": "data"})
        self.assertEqual(len(calls), 1)

    def test_continue_calls_next(self):
        calls = []

        class ContinueHandler:
            def can_handle(self, _: Any):
                return True

            def handle(self, _: Any, __: Any):
                calls.append(1)
                return HandlerStatus.CONTINUE

        d = Dispatcher(Fake({}))
        d.add_handlers(ContinueHandler(), ContinueHandler())
        d.dispatch({"test": "data"})
        self.assertEqual(len(calls), 2)
