import tempfile, unittest
from pathlib import Path
from hub import Hub
class DependencyTests(unittest.TestCase):
    def test_dependency(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('A','ChatGPT')
            b=h.add_agent('B','Codex')
            t=h.add_task(a,'Foundation')
            u=h.add_task(b,'Integration')
            h.add_dependency(u,t)
            self.assertIsNone(h.work_queue(1)[1]['next_task'])
            with self.assertRaises(ValueError): h.add_dependency(t,u)
            h.set_task_status(t,'done')
            self.assertEqual(h.work_queue(1)[1]['next_task']['id'],u)
