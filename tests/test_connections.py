import tempfile, unittest
from pathlib import Path
from connections import Connections
class ConnectionTests(unittest.TestCase):
    def test_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'hub.db')
            c=Connections(path)
            c.set_enabled('Gemini',False)
            p=next(p for p in Connections(path).list() if p['provider']=='Gemini')
            self.assertFalse(p['enabled'])
            self.assertFalse(p['account_connected'])
            with self.assertRaises(ValueError): c.set_enabled('unknown',True)
