import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from device_client import monitor

class MonitorTests(unittest.TestCase):
    @patch('device_client.time.sleep')
    @patch('device_client.heartbeat')
    def test_retry_and_stop(self,beat,sleep):
        beat.side_effect=[OSError('offline'),{'status':'accepted'},HTTPError('http://127.0.0.1',400,'rejected',None,None)]
        monitor(1,'token',interval=10)
        self.assertEqual(beat.call_count,3)
        self.assertEqual(sleep.call_count,2)
    def test_invalid_interval(self):
        with self.assertRaises(ValueError):
            monitor(1,'token',interval=1)
