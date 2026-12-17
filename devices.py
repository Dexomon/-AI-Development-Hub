"""Local device registry. No remote execution."""
import sqlite3
import secrets
import hashlib
import hmac
from contextlib import closing

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

class Devices:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS devices(
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT NOT NULL,
                revoked INTEGER NOT NULL DEFAULT 0, last_seen TEXT)""")
    def enroll(self,name):
        if not isinstance(name,str) or not name.strip() or len(name)>100:
            raise ValueError('Invalid device name')
        token=secrets.token_urlsafe(32)
        with closing(sqlite3.connect(self.path)) as db, db:
            ident=db.execute('INSERT INTO devices(name,token_hash) VALUES(?,?)',(name.strip(),digest(token))).lastrowid
        return {'id':ident,'token':token}
    def heartbeat(self,ident,token):
        if not isinstance(token,str) or len(token)>128: raise ValueError('Invalid token')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT token_hash,revoked FROM devices WHERE id=?',(ident,)).fetchone()
            if not row or row[1] or not hmac.compare_digest(row[0],digest(token)):
                raise ValueError('Invalid device credentials')
            db.execute('UPDATE devices SET last_seen=CURRENT_TIMESTAMP WHERE id=?',(ident,))
        return {'status':'accepted'}
    def revoke(self,ident):
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute('UPDATE devices SET revoked=1 WHERE id=?',(ident,)).rowcount:
                raise ValueError('Unknown device')
    def list(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            return [dict(r) for r in db.execute('SELECT id,name,revoked,last_seen FROM devices ORDER BY id')]
