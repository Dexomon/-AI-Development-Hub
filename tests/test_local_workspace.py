import tempfile, unittest
from pathlib import Path
from local_workspace import inspect_workspace
class WorkspaceTests(unittest.TestCase):
    def test_checkout(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaises(ValueError): inspect_workspace(root)
            (root/'.git').mkdir()
            (root/'.git/HEAD').write_text('ref: refs/heads/play/godot\n')
            (root/'project.godot').touch()
            report=inspect_workspace(root)
            self.assertEqual(report['branch'],'play/godot')
            self.assertTrue(report['godot_project'])
            self.assertFalse(report['execution_enabled'])
            self.assertFalse(report['remote_verified'])
            (root/'.git/HEAD').write_text('ref: refs/heads/../bad')
            with self.assertRaises(ValueError): inspect_workspace(root)
