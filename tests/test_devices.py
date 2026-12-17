import tempfile, unittest
from pathlib import Path
from devices import Devices
class DeviceTests(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            store=Devices(str(Path(d)/'hub.db'))
            device=store.enroll('PC')
            self.assertNotIn('token',store.list()[0])
            self.assertNotIn('token_hash',store.list()[0])
            with self.assertRaises(ValueError): store.heartbeat(device['id'],'wrong')
            store.heartbeat(device['id'],device['token'])
            self.assertIsNotNone(store.list()[0]['last_seen'])
            store.revoke(device['id'])
            with self.assertRaises(ValueError): store.heartbeat(device['id'],device['token'])
