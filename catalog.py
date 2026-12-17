import sqlite3
from contextlib import closing
from urllib.parse import urlsplit

PREFIXES={'ChatGPT':'CGPT','Gemini':'GMNI','Claude':'CLDE','Antigravity':'AGRV','Codex':'CDX','Claude Code':'CLDC'}
HOSTS={'ChatGPT':'chatgpt.com','Gemini':'gemini.google.com','Claude':'claude.ai','Antigravity':'antigravity.google','Codex':'chatgpt.com','Claude Code':'claude.ai'}
def save_chat(path,provider,title,url):
    if provider not in PREFIXES or not isinstance(title,str) or not title.strip() or len(title)>500:
        raise ValueError('Invalid conversation')
    p=urlsplit(url)
    if p.scheme!='https' or p.hostname!=HOSTS[provider] or p.username or p.password or p.port not in (None,443) or not p.path.strip('/'):
        raise ValueError('Invalid URL')
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS catalog(id INTEGER PRIMARY KEY,provider TEXT NOT NULL,title TEXT NOT NULL,url TEXT NOT NULL,UNIQUE(provider,url))')
        db.execute('INSERT INTO catalog(provider,title,url) VALUES(?,?,?) ON CONFLICT(provider,url) DO UPDATE SET title=excluded.title',(provider,title.strip(),url))
def list_chats(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS catalog(id INTEGER PRIMARY KEY,provider TEXT NOT NULL,title TEXT NOT NULL,url TEXT NOT NULL,UNIQUE(provider,url))')
        db.row_factory=sqlite3.Row
        return [dict(row,display_title=PREFIXES[row['provider']]+' - '+row['title']) for row in db.execute('SELECT * FROM catalog ORDER BY provider,title COLLATE NOCASE')]

def associate_chat(hub,catalog_id,agent,number):
    with closing(sqlite3.connect(hub.path)) as db:
        row=db.execute('SELECT provider,url FROM catalog WHERE id=?',(catalog_id,)).fetchone()
        owner=db.execute('SELECT provider FROM agents WHERE id=?',(agent,)).fetchone()
    if not row or not owner or row[0]!=owner[0]:
        raise ValueError('Provider mismatch or unknown conversation')
    hub.link_session(agent,number,row[1])

def import_links(path,provider,rows):
    if provider not in PREFIXES or not isinstance(rows,list) or len(rows)>100:
        raise ValueError('Invalid batch')
    processed=skipped=0
    for row in rows:
        try:
            save_chat(path,provider,row['title'],row['url'])
            processed+=1
        except (ValueError,KeyError,TypeError,AttributeError):
            skipped+=1
    return {'processed':processed,'skipped':skipped}
