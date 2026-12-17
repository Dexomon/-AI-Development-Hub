# Local monitoring

Start the Hub with `python api.py`, enroll a device in the local interface, then run `python device_client.py 1 --watch` (replace 1 with its ID). Enter credentials at the private prompts. Default heartbeat interval is 30 seconds; `--interval` accepts 10–300. Ctrl+C stops monitoring. Credentials are held in process memory only. This client is loopback-only and does not accept tasks or commands. It is not a Windows service. Revocation or authentication rejection stops monitoring.
