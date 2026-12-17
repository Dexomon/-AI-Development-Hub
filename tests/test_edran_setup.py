import tempfile, unittest, sqlite3
from pathlib import Path
from hub import Hub
class EdranSetupTests(unittest.TestCase):
    def test_setup(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            first=h.setup_edran()
            self.assertEqual(len(first['created']),4)
            self.assertEqual(h.setup_edran()['created'],[])
            with sqlite3.connect(h.path) as db:
                self.assertEqual(db.execute("SELECT provider FROM agents WHERE name='Programador C'").fetchone()[0],'Codex')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM sessions').fetchone()[0],4)
