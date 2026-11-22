import unittest

from bot.long_polling import poll_once
from tests.fake import Fake


class LongPollingTest(unittest.TestCase):
    def test_advances_offset(self):
        messenger = Fake({"get_updates": lambda **_: [{"update_id": 5}]})
        dispatcher = Fake({"dispatch": lambda _: None})
        new_offset = poll_once(dispatcher, messenger, 0)
        self.assertEqual(new_offset, 6)

    def test_empty_updates_no_change(self):
        messenger = Fake({"get_updates": lambda **_: []})
        dispatcher = Fake({"dispatch": lambda _: None})
        new_offset = poll_once(dispatcher, messenger, 10)
        self.assertEqual(new_offset, 10)

    def test_max_offset_logic(self):
        updates = [{"update_id": 5}, {"update_id": 3}]
        messenger = Fake({"get_updates": lambda **_: updates})
        dispatcher = Fake({"dispatch": lambda _: None})
        new_offset = poll_once(dispatcher, messenger, 0)
        self.assertEqual(new_offset, 6)
