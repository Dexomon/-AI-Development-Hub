import tempfile, unittest, threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from hub import Hub
from api import handler_for
from devices import Devices
from device_client import heartbeat
from unittest.mock import patch
class ClientTests(unittest.TestCase):
    def test_local_heartbeat(self):
        with tempfile.TemporaryDirectory() as d, patch.dict('os.environ',{'HUB_PASSWORD':'test'},clear=True):
            hub=Hub(str(Path(d)/'hub.db'))
            device=Devices(hub.path).enroll('PC')
            server=ThreadingHTTPServer(('127.0.0.1',0),handler_for(hub))
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                self.assertEqual(heartbeat(device['id'],device['token'],'test',server.server_port),{'status':'accepted'})
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
