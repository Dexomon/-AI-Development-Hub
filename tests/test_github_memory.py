import unittest
from unittest.mock import patch
from github_memory import GitHubMemory

class MemoryTests(unittest.TestCase):
    def test_invalid_repo(self):
        with self.assertRaises(ValueError): GitHubMemory('https://example.org')
    def test_snapshot(self):
        import base64
        def fake(path,params=None):
            if path.startswith('commits/'): return {'sha':'abc'}
            if path.startswith('contents/'):
                self.assertEqual(params['ref'],'abc')
                return {'sha':'blob','content':base64.b64encode(b'coordination').decode()}
            return []
        with patch.object(GitHubMemory,'get',side_effect=fake):
            result=GitHubMemory('owner/repo').snapshot()
        self.assertEqual(result['head'],'abc')
        self.assertEqual(len(result['files']),4)
        self.assertEqual(result['files'][0]['text'],'coordination')
