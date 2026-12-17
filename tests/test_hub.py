import unittest,tempfile
from pathlib import Path
from hub import Hub
class TestHub(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.h=Hub(Path(self.tmp.name)/'test.db')
        self.a=self.h.add_agent('Programador A','ChatGPT','contexto')
    def test_renew(self):
        self.assertEqual(self.h.renew(self.a)['title'],'Programador A — Chat 2')
        self.assertEqual(self.h.renew(self.a)['number'],3)
    def test_quota(self):
        self.assertEqual(self.h.renew(self.a,'quota')['number'],1)
    def test_task(self):
        self.assertGreater(self.h.add_task(self.a,'test'),0)
    def test_invalid(self):
        with self.assertRaises(ValueError): self.h.renew(999)
