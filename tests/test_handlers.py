import unittest

from bot.handlers.handler import HandlerStatus
from bot.handlers.message_text import MessageTextHandler
from tests.fake import Fake


class MessageTextHandlerTest(unittest.TestCase):
    def setUp(self):
        self.handler = MessageTextHandler()

    def test_can_handle_text(self):
        self.assertTrue(self.handler.can_handle({"message": {"text": "hi"}}))

    def test_cannot_handle_other_data(self):
        self.assertFalse(self.handler.can_handle({"message": {"photo": []}}))

    def test_handle_returns_stop(self):
        sent = []
        messenger = Fake({"send_message": lambda **p: sent.append(p)})
        msg = {"message": {"chat": {"id": 1}, "text": "hi"}}
        status = self.handler.handle(msg, messenger)
        self.assertEqual(status, HandlerStatus.STOP)
        self.assertEqual(len(sent), 1)
