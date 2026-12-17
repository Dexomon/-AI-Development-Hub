import tempfile, unittest
from pathlib import Path
from hub import Hub
from catalog import import_links, list_chats, associate_chat
class CatalogLinkTests(unittest.TestCase):
    def test_links(self):
        with tempfile.TemporaryDirectory() as d:
            h=Hub(str(Path(d)/'hub.db'))
            a=h.add_agent('A','Gemini')
            b=h.add_agent('B','ChatGPT')
            self.assertEqual(import_links(h.path,'Gemini',[{'title':'Design','url':'https://gemini.google.com/app/abc'},{'title':'Bad','url':'https://example.org/x'}]),{'processed':1,'skipped':1})
            cid=list_chats(h.path)[0]['id']
            with self.assertRaises(ValueError): associate_chat(h,cid,b,1)
            associate_chat(h,cid,a,1)
