import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from memory_store import MemoryStore
class MemoryTests(unittest.TestCase):
    def test_history(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'hub.db')
            store=MemoryStore(path)
            with patch('memory_store.GitHubMemory') as m:
                m.return_value.snapshot.side_effect=[{'head':'a'},{'head':'a'},{'head':'b'}]
                self.assertTrue(store.sync('x/y','main')['changed'])
                self.assertFalse(store.sync('x/y','main')['changed'])
                last=store.sync('x/y','main')
                self.assertEqual(last['previous_head'],'a')
            reopened=MemoryStore(path)
            self.assertEqual(len(reopened.history('x/y','main')),3)
            self.assertEqual(reopened.load(last['id'])['head'],'b')
