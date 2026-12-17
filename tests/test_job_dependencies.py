import tempfile, unittest
from pathlib import Path
from hub import Hub
from devices import Devices
from jobs import Jobs
class JobDependencyTests(unittest.TestCase):
    def test_dependency(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('C','Codex')
            p=h.add_task(a,'Prerequisite')
            t=h.add_task(a,'Dependent')
            h.add_dependency(t,p)
            device=Devices(h.path).enroll('PC')['id']
            jobs=Jobs(h.path)
            with self.assertRaises(ValueError): jobs.propose(t,device,'Review')
            h.set_task_status(p,'done')
            self.assertIsInstance(jobs.propose(t,device,'Review'),int)
