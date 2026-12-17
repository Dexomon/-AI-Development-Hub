import unittest
from unittest.mock import patch
from codex_bridge import prepare_codex_task
class CodexTests(unittest.TestCase):
    def test_prepare(self):
        with patch('codex_bridge.GitHubMemory') as memory:
            memory.return_value.agent_snapshot.return_value={'head':'abc','instructions':{'text':'scope'}}
            result=prepare_codex_task('owner/repo','main','Review tests')
        self.assertFalse(result['executed'])
        self.assertIn('Review tests',result['prompt'])
    def test_missing_instructions(self):
        with patch('codex_bridge.GitHubMemory') as memory:
            memory.return_value.agent_snapshot.return_value={'instructions':{'error':'missing'}}
            with self.assertRaises(ValueError): prepare_codex_task('owner/repo','main','Review')
