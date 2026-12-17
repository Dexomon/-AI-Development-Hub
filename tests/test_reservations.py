import tempfile, unittest
from pathlib import Path
from hub import Hub
class ReservationTests(unittest.TestCase):
    def test_overlap(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('A','ChatGPT')
            b=h.add_agent('B','Codex')
            h.reserve_path(a,'scripts/world')
            with self.assertRaises(ValueError): h.reserve_path(b,'Scripts/world/map.gd')
            with self.assertRaises(ValueError): h.reserve_path(b,'scripts')
            h.reserve_path(b,'scripts/audio')
            h.release_path(a,'scripts/world')
            h.reserve_path(b,'scripts/world/map.gd')
