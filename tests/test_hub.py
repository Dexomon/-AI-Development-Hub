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
    def test_import(self):
        a=self.h.add_agent('B','ChatGPT','old',8)
        self.h.link_session(a,8,'https://chatgpt.com/c/example')
        self.h.update_context(a,'new')
        result=self.h.renew(a)
        self.assertEqual(result['number'],9)
        self.assertEqual(result['context'],'new')
    def test_invalid_link(self):
        for url in ['javascript:alert(1)','https://chatgpt.com.example.org/c/a','https://claude.ai/chat/a']:
            with self.assertRaises(ValueError): self.h.link_session(self.a,1,url)
    def test_projects(self):
        p=self.h.add_project('Edran')
        a=self.h.add_agent('A','Claude',project=p)
        self.assertEqual(self.h.renew(a)['number'],2)
        import sqlite3
        with sqlite3.connect(self.h.path) as db:
            self.assertEqual(db.execute('SELECT project FROM agents WHERE id=?',(a,)).fetchone()[0],p)
    def test_continuity_tasks(self):
        t=self.h.add_task(self.a,'pending task',1)
        self.h.update_context(self.a,'updated')
        self.assertEqual(self.h.continuity(self.a)['context'],'updated')
        self.assertEqual(self.h.continuity(self.a)['tasks'][0]['priority'],1)
        self.h.set_task_status(t,'done')
        self.assertEqual(self.h.continuity(self.a)['tasks'],[])
    def test_messages(self):
        b=self.h.add_agent('B','Claude')
        self.assertGreater(self.h.send_message(self.a,b,'hello'),0)
        p=self.h.add_project('Other')
        c=self.h.add_agent('C','Gemini',project=p)
        with self.assertRaises(ValueError): self.h.send_message(self.a,c,'no')
