import tempfile, unittest
from pathlib import Path
from hub import Hub
class QueueTests(unittest.TestCase):
    def test_queue(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('A','ChatGPT')
            h.add_task(a,'Low',3)
            t=h.add_task(a,'High',1)
            self.assertEqual(h.work_queue(1)[0]['next_task']['id'],t)
            h.renew(a,'quota')
            self.assertEqual(h.work_queue(1)[0]['state'],'waiting_quota')
            self.assertEqual(h.work_queue(1)[0]['next_task']['id'],t)
