# Local security

The server binds to loopback. Host validation rejects unexpected hosts. Optional HUB_PASSWORD enables HTTP Basic authentication with username hub. Use a unique password, never a provider password. Do not expose plain HTTP remotely. A trusted HTTPS proxy and explicit host configuration are required before remote deployment. HUB_ALLOWED_HOSTS is a comma-separated exact host allowlist. This is not provider OAuth. Never commit credentials or database files.
