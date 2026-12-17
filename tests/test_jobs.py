import unittest,tempfile
from pathlib import Path
from hub import Hub
from devices import Devices
from jobs import Jobs
class JobTests(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('C','Codex')
            t=h.add_task(a,'Review project')
            device=Devices(h.path).enroll('PC')['id']
            j=Jobs(h.path)
            ident=j.propose(t,device,'Review code')
            with self.assertRaises(ValueError): j.propose(t,device,'Duplicate')
            j.cancel(ident)
            self.assertEqual(j.list()[0]['status'],'cancelled')
            Devices(h.path).revoke(device)
            with self.assertRaises(ValueError): j.propose(t,device,'Review')
