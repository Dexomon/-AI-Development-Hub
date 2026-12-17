import sqlite3
from contextlib import closing

PROVIDERS = {'ChatGPT':'https://chatgpt.com/','Claude':'https://claude.ai/','Gemini':'https://gemini.google.com/','Antigravity':'https://antigravity.google/','Codex':'https://chatgpt.com/codex','Claude Code':'https://claude.ai/'}
class Hub:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript('''CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY, name TEXT NOT NULL, provider TEXT NOT NULL, context TEXT NOT NULL); CREATE TABLE IF NOT EXISTS sessions(agent INTEGER NOT NULL REFERENCES agents(id), number INTEGER NOT NULL, status TEXT NOT NULL, PRIMARY KEY(agent,number)); CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, agent INTEGER REFERENCES agents(id), description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');''')
    def add_agent(self,name,provider,context=''):
        if provider not in PROVIDERS or not name.strip(): raise ValueError('Invalid agent')
        with closing(sqlite3.connect(self.path)) as db, db:
            aid=db.execute('INSERT INTO agents(name,provider,context) VALUES(?,?,?)',(name,provider,context)).lastrowid
            db.execute('INSERT INTO sessions VALUES(?,?,?)',(aid,1,'active'))
            return aid
    def renew(self,aid,reason='context'):
        if reason not in ('context','manual','quota'): raise ValueError('Invalid reason')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            agent=db.execute('SELECT name,provider,context FROM agents WHERE id=?',(aid,)).fetchone()
            if not agent: raise ValueError('Unknown agent')
            n=db.execute('SELECT MAX(number) FROM sessions WHERE agent=?',(aid,)).fetchone()[0]
            if reason=='quota':
                db.execute("UPDATE sessions SET status='waiting' WHERE agent=? AND number=?",(aid,n))
                return {'status':'waiting','number':n}
            db.execute("UPDATE sessions SET status='archived' WHERE agent=?",(aid,))
            db.execute('INSERT INTO sessions VALUES(?,?,?)',(aid,n+1,'draft'))
            return {'status':'draft','number':n+1,'title':f'{agent[0]} — Chat {n+1}','context':agent[2],'url':PROVIDERS[agent[1]]}
    def add_task(self,aid,description):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            return db.execute('INSERT INTO tasks(agent,description) VALUES(?,?)',(aid,description)).lastrowid
