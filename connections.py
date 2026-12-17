"""Local provider preferences; never store credentials or claim account access."""
import sqlite3
from contextlib import closing
from hub import PROVIDERS

class Connections:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS provider_preferences(provider TEXT PRIMARY KEY, enabled INTEGER NOT NULL)")
    def set_enabled(self,provider,enabled):
        if provider not in PROVIDERS or type(enabled) is not bool:
            raise ValueError('Invalid provider preference')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO provider_preferences VALUES(?,?) ON CONFLICT(provider) DO UPDATE SET enabled=excluded.enabled",(provider,int(enabled)))
    def list(self):
        with closing(sqlite3.connect(self.path)) as db:
            preferences=dict(db.execute('SELECT provider,enabled FROM provider_preferences'))
        return [{'provider':p,'url':url,'enabled':bool(preferences.get(p,1)),
                 'account_connected':False,'history_sync':False,'automatic_execution':False,
                 'mode':'manual'} for p,url in PROVIDERS.items()]
