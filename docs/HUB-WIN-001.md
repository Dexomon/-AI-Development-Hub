# Local agent — initial inventory

Run `python local_agent.py` on the Windows PC from the repository. This reports OS, architecture and whether supported executable names resolve on PATH. It does not start tools, read credentials, verify accounts, install software or accept remote commands. Applications installed outside PATH may be reported absent. The report is local; no network transfer occurs. Future remote execution requires authenticated pairing, explicit authorization and scoped workspaces.
