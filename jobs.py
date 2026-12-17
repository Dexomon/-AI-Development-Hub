"""Persistent job proposals; no command execution."""
import sqlite3
from contextlib import closing
from devices import Devices

class Jobs:
    def __init__(self,path):
        self.path=path
        Devices(path)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS local_jobs(
                id INTEGER PRIMARY KEY, task INTEGER NOT NULL, device INTEGER NOT NULL,
                objective TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'proposed',
                created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    def propose(self,task,device,objective):
        if not isinstance(objective,str) or not objective.strip() or len(objective)>4000:
            raise ValueError('Invalid objective')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            if not db.execute("SELECT id FROM tasks WHERE id=? AND status='pending'",(task,)).fetchone():
                raise ValueError('Task must be pending')
            if db.execute("SELECT 1 FROM task_dependencies d JOIN tasks p ON p.id=d.prerequisite WHERE d.task=? AND p.status!='done'",(task,)).fetchone():
                raise ValueError('Unfinished prerequisite')
            if not db.execute('SELECT id FROM devices WHERE id=? AND revoked=0',(device,)).fetchone():
                raise ValueError('Unknown or revoked device')
            if db.execute("SELECT id FROM local_jobs WHERE task=? AND status='proposed'",(task,)).fetchone():
                raise ValueError('Task already has a proposal')
            return db.execute('INSERT INTO local_jobs(task,device,objective) VALUES(?,?,?)',(task,device,objective.strip())).lastrowid
    def cancel(self,ident):
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute("UPDATE local_jobs SET status='cancelled' WHERE id=? AND status='proposed'",(ident,)).rowcount:
                raise ValueError('No pending proposal')
    def list(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            return [dict(r) for r in db.execute('SELECT * FROM local_jobs ORDER BY id DESC')]
