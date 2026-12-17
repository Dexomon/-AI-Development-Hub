import tempfile, unittest, json
from pathlib import Path
from chat_import import import_chatgpt
from catalog import list_chats
class ImportTests(unittest.TestCase):
    def test_import(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'hub.db')
            raw=json.dumps([{'id':'abc','title':'Edran','mapping':{'private':'message'}},{'id':'../bad','title':'bad'}])
            self.assertEqual(import_chatgpt(path,raw),{'processed':1,'skipped':1})
            import_chatgpt(path,raw)
            self.assertEqual(len(list_chats(path)),1)
            self.assertNotIn('message',str(list_chats(path)))
