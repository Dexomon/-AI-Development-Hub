"""Local snapshot history; explicit refresh, no background polling."""
import json
import sqlite3
from contextlib import closing
from github_memory import GitHubMemory

class MemoryStore:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS github_snapshots(
                id INTEGER PRIMARY KEY, repo TEXT NOT NULL, ref TEXT NOT NULL,
                head TEXT NOT NULL, report TEXT NOT NULL,
                created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    def sync(self,repo,ref):
        report=GitHubMemory(repo,ref).snapshot()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            previous=db.execute('SELECT head FROM github_snapshots WHERE repo=? AND ref=? ORDER BY id DESC LIMIT 1',(repo,ref)).fetchone()
            sid=db.execute('INSERT INTO github_snapshots(repo,ref,head,report) VALUES(?,?,?,?)',(repo,ref,report['head'],json.dumps(report,ensure_ascii=False))).lastrowid
        return {'id':sid,'head':report['head'],'previous_head':previous[0] if previous else None,'changed':not previous or previous[0]!=report['head'],'report':report}
    def history(self,repo,ref):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            return [dict(row) for row in db.execute('SELECT id,head,created FROM github_snapshots WHERE repo=? AND ref=? ORDER BY id DESC LIMIT 50',(repo,ref))]
    def load(self,sid):
        with closing(sqlite3.connect(self.path)) as db:
            row=db.execute('SELECT report FROM github_snapshots WHERE id=?',(sid,)).fetchone()
            if not row: raise ValueError('Unknown snapshot')
            return json.loads(row[0])
