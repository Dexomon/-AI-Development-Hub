import unittest,tempfile,threading,json
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from hub import Hub
from api import handler_for
class TestAPI(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),handler_for(Hub(Path(self.tmp.name)/'test.db')))
        self.addCleanup(self.server.server_close)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.addCleanup(self.server.shutdown)
        self.base='http://127.0.0.1:'+str(self.server.server_port)
    def call(self,path,data=None,origin=None):
        headers={'Content-Type':'application/json'}
        if origin: headers['Origin']=origin
        with urlopen(Request(self.base+path,data=None if data is None else json.dumps(data).encode(),headers=headers)) as r:
            return json.load(r)
    def test_flow(self):
        self.assertEqual(self.call('/health')['status'],'ok')
        a=self.call('/agents',{'name':'A','provider':'ChatGPT'},self.base)['id']
        self.assertEqual(self.call('/sessions/renew',{'agent':a})['number'],2)
        self.assertEqual(len(self.call('/sessions')),2)
        self.call('/tasks',{'agent':a,'description':'test'})
        self.assertEqual(len(self.call('/tasks')),1)
    def test_dashboard(self):
        with urlopen(self.base+'/') as r:
            self.assertIn(b'AI Development Hub',r.read())
    def test_cross_origin(self):
        with self.assertRaises(HTTPError) as e:
            self.call('/agents',{'name':'A','provider':'ChatGPT'},'https://example.com')
        self.assertEqual(e.exception.code,403)
