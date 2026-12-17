import sqlite3
from contextlib import closing
from urllib.parse import urlsplit

PROVIDERS = {'ChatGPT':'https://chatgpt.com/','Claude':'https://claude.ai/','Gemini':'https://gemini.google.com/','Antigravity':'https://antigravity.google/','Codex':'https://chatgpt.com/codex','Claude Code':'https://claude.ai/'}
class Hub:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript('''CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY, name TEXT NOT NULL, provider TEXT NOT NULL, context TEXT NOT NULL); CREATE TABLE IF NOT EXISTS sessions(agent INTEGER NOT NULL REFERENCES agents(id), number INTEGER NOT NULL, status TEXT NOT NULL, PRIMARY KEY(agent,number)); CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, agent INTEGER REFERENCES agents(id), description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');''')
            db.execute('CREATE TABLE IF NOT EXISTS file_reservations(project INTEGER NOT NULL, path TEXT NOT NULL, agent INTEGER NOT NULL REFERENCES agents(id), PRIMARY KEY(project,path))')
            db.execute('CREATE TABLE IF NOT EXISTS task_dependencies(task INTEGER NOT NULL REFERENCES tasks(id), prerequisite INTEGER NOT NULL REFERENCES tasks(id), PRIMARY KEY(task,prerequisite))')
            db.execute('CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY,name TEXT NOT NULL UNIQUE)')
            db.execute("INSERT OR IGNORE INTO projects(id,name) VALUES(1,'Default')")
            if 'project' not in [row[1] for row in db.execute('PRAGMA table_info(agents)')]:
                db.execute('ALTER TABLE agents ADD COLUMN project INTEGER NOT NULL DEFAULT 1 REFERENCES projects(id)')
            db.execute('CREATE TABLE IF NOT EXISTS context_history(id INTEGER PRIMARY KEY, agent INTEGER NOT NULL REFERENCES agents(id), context TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)')
            db.execute('CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES projects(id), sender INTEGER NOT NULL REFERENCES agents(id), recipient INTEGER NOT NULL REFERENCES agents(id), body TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)')
            if 'priority' not in [row[1] for row in db.execute('PRAGMA table_info(tasks)')]:
                db.execute('ALTER TABLE tasks ADD COLUMN priority INTEGER NOT NULL DEFAULT 2')
            if 'url' not in [row[1] for row in db.execute('PRAGMA table_info(sessions)')]:
                db.execute('ALTER TABLE sessions ADD COLUMN url TEXT')
    def add_agent(self,name,provider,context='',number=1,project=1):
        if provider not in PROVIDERS or not name.strip() or type(number) is not int or not 1<=number<=1000000: raise ValueError('Invalid agent')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            aid=db.execute('INSERT INTO agents(name,provider,context,project) VALUES(?,?,?,?)',(name,provider,context,project)).lastrowid
            db.execute('INSERT INTO sessions(agent,number,status) VALUES(?,?,?)',(aid,number,'draft'))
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
            db.execute('INSERT INTO sessions(agent,number,status) VALUES(?,?,?)',(aid,n+1,'draft'))
            return {'status':'draft','number':n+1,'title':f'{agent[0]} — Chat {n+1}','context':agent[2],'url':PROVIDERS[agent[1]]}
    def add_task(self,aid,description,priority=2):
        if not isinstance(description,str) or not description.strip() or type(priority) is not int or priority not in (1,2,3): raise ValueError('Invalid task')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            return db.execute('INSERT INTO tasks(agent,description,priority) VALUES(?,?,?)',(aid,description,priority)).lastrowid
    def link_session(self,aid,number,url):
        allowed={'ChatGPT':{'chatgpt.com'},'Codex':{'chatgpt.com'},'Claude':{'claude.ai'},'Claude Code':{'claude.ai'},'Gemini':{'gemini.google.com'},'Antigravity':{'antigravity.google'}}
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT provider FROM agents WHERE id=?',(aid,)).fetchone()
            p=urlsplit(url)
            if not row or p.scheme!='https' or p.hostname not in allowed[row[0]] or p.username or p.password or p.port not in (None,443) or not p.path.strip('/'):
                raise ValueError('Invalid provider link')
            cur=db.execute("UPDATE sessions SET url=?,status=CASE WHEN status='draft' THEN 'active' ELSE status END WHERE agent=? AND number=?",(url,aid,number))
            if not cur.rowcount: raise ValueError('Unknown session')
    def update_context(self,aid,context):
        if not isinstance(context,str): raise ValueError('Invalid context')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            old=db.execute('SELECT context FROM agents WHERE id=?',(aid,)).fetchone()
            if not old: raise ValueError('Unknown agent')
            db.execute('INSERT INTO context_history(agent,context) VALUES(?,?)',(aid,old[0]))
            db.execute('UPDATE agents SET context=? WHERE id=?',(context,aid))
    def add_project(self,name):
        if not isinstance(name,str) or not name.strip(): raise ValueError('Invalid project')
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute('INSERT INTO projects(name) VALUES(?)',(name.strip(),)).lastrowid
    def set_task_status(self,tid,status):
        if status not in ('pending','running','blocked','done'): raise ValueError('Invalid status')
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute('UPDATE tasks SET status=? WHERE id=?',(status,tid)).rowcount: raise ValueError('Unknown task')
    def continuity(self,aid):
        with closing(sqlite3.connect(self.path)) as db:
            a=db.execute('SELECT name,provider,context,project FROM agents WHERE id=?',(aid,)).fetchone()
            if not a: raise ValueError('Unknown agent')
            project=db.execute('SELECT name FROM projects WHERE id=?',(a[3],)).fetchone()[0]
            tasks=db.execute("SELECT description,status,priority FROM tasks WHERE agent=? AND status!='done' ORDER BY priority,id",(aid,)).fetchall()
            return {'name':a[0],'provider':a[1],'project':project,'context':a[2],'tasks':[{'description':t[0],'status':t[1],'priority':t[2]} for t in tasks]}
    def send_message(self,sender,recipient,body):
        if not isinstance(body,str) or not body.strip(): raise ValueError('Invalid message')
        with closing(sqlite3.connect(self.path)) as db, db:
            rows=db.execute('SELECT id,project FROM agents WHERE id IN (?,?)',(sender,recipient)).fetchall()
            if sender==recipient or len(rows)!=2 or rows[0][1]!=rows[1][1]: raise ValueError('Agents must share project')
            return db.execute('INSERT INTO messages(project,sender,recipient,body) VALUES(?,?,?,?)',(rows[0][1],sender,recipient,body)).lastrowid

    def setup_edran(self):
        roles={'A':'ChatGPT','B':'ChatGPT','C':'Codex','D':'ChatGPT'}
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute("INSERT OR IGNORE INTO projects(name) VALUES('Edran')")
            project=db.execute("SELECT id FROM projects WHERE name='Edran'").fetchone()[0]
            created=[]
            for role,provider in roles.items():
                name='Programador '+role
                if db.execute('SELECT id FROM agents WHERE project=? AND name=?',(project,name)).fetchone():
                    continue
                aid=db.execute('INSERT INTO agents(name,provider,context,project) VALUES(?,?,?,?)',(name,provider,'Consult current GitHub coordination before work.',project)).lastrowid
                db.execute("INSERT INTO sessions(agent,number,status) VALUES(?,1,'draft')",(aid,))
                created.append(name)
            return {'project':project,'created':created}

    def work_queue(self,project):
        """Read-only recommendations, not a claim or execution of work."""
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            if not db.execute('SELECT 1 FROM projects WHERE id=?',(project,)).fetchone():
                raise ValueError('Unknown project')
            rows=db.execute("""SELECT a.id,a.name,a.provider,
                (SELECT status FROM sessions WHERE agent=a.id ORDER BY number DESC LIMIT 1) AS session_status,
                (SELECT COUNT(*) FROM tasks WHERE agent=a.id AND status='running') AS running,
                (SELECT COUNT(*) FROM tasks WHERE agent=a.id AND status='blocked') AS blocked
                FROM agents a WHERE a.project=? ORDER BY a.id""",(project,)).fetchall()
            result=[]
            for row in rows:
                a=dict(row)
                task=db.execute("SELECT id,description,priority FROM tasks WHERE agent=? AND status='pending' AND NOT EXISTS (SELECT 1 FROM task_dependencies d JOIN tasks p ON p.id=d.prerequisite WHERE d.task=tasks.id AND p.status!='done') ORDER BY priority,id LIMIT 1",(a['id'],)).fetchone()
                a['next_task']=dict(task) if task else None
                a['state']='waiting_quota' if a['session_status']=='waiting' else 'running' if a['running'] else 'review_required' if a['blocked'] else 'ready_for_review' if task else 'idle'
                result.append(a)
            return result

    def add_dependency(self,task,prerequisite):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            rows=db.execute('SELECT t.id,a.project FROM tasks t JOIN agents a ON a.id=t.agent WHERE t.id IN (?,?)',(task,prerequisite)).fetchall()
            if task==prerequisite or len(rows)!=2 or rows[0][1]!=rows[1][1]:
                raise ValueError('Invalid dependency')
            cycle=db.execute("""WITH RECURSIVE chain(id) AS (
                SELECT prerequisite FROM task_dependencies WHERE task=?
                UNION SELECT d.prerequisite FROM task_dependencies d JOIN chain c ON d.task=c.id
                ) SELECT 1 FROM chain WHERE id=?""",(prerequisite,task)).fetchone()
            if cycle: raise ValueError('Dependency cycle')
            db.execute('INSERT OR IGNORE INTO task_dependencies VALUES(?,?)',(task,prerequisite))

    def reserve_path(self,agent,path):
        import re
        if not isinstance(path,str) or len(path)>512 or not re.fullmatch(r'[A-Za-z0-9_. /-]+',path) or any(p in ('','.','..') for p in path.split('/')):
            raise ValueError('Invalid relative path')
        path=path.casefold()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT project FROM agents WHERE id=?',(agent,)).fetchone()
            if not row: raise ValueError('Unknown agent')
            project=row[0]
            for existing,owner in db.execute('SELECT path,agent FROM file_reservations WHERE project=?',(project,)):
                if owner!=agent and (existing==path or existing.startswith(path+'/') or path.startswith(existing+'/')):
                    raise ValueError('Path reserved by another agent')
            db.execute('INSERT OR IGNORE INTO file_reservations VALUES(?,?,?)',(project,path,agent))
            return {'path':path,'agent':agent}
    def release_path(self,agent,path):
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute('DELETE FROM file_reservations WHERE agent=? AND path=?',(agent,path.casefold())).rowcount:
                raise ValueError('Reservation not found')
