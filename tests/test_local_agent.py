import unittest
from unittest.mock import patch
from local_agent import inventory
class LocalInventoryTests(unittest.TestCase):
    @patch('local_agent.shutil.which',side_effect=lambda name: '/bin/git' if name=='git' else None)
    def test_inventory(self,which):
        result=inventory()
        self.assertTrue(result['tools']['git']['found_on_path'])
        self.assertFalse(result['tools']['codex']['found_on_path'])
        self.assertFalse(result['remote_execution'])
        self.assertNotIn('/bin/git',str(result))
