import json, sqlite3, os, hmac, base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from hub import Hub
from connections import Connections
from devices import Devices
from jobs import Jobs
from memory_store import MemoryStore
from codex_bridge import prepare_codex_task
from github_memory import GitHubMemory
from catalog import save_chat, list_chats, associate_chat, import_links
from providers import capabilities, prepare_dispatch

def handler_for(hub):
    class Handler(BaseHTTPRequestHandler):
        def authorized(self):
            allowed=os.environ.get('HUB_ALLOWED_HOSTS',f'127.0.0.1:{self.server.server_port},localhost:{self.server.server_port}').split(',')
            if self.headers.get('Host') not in allowed:
                self.reply(403,{'error':'Host rejected'})
                return False
            password=os.environ.get('HUB_PASSWORD')
            if password:
                expected='Basic '+base64.b64encode(('hub:'+password).encode()).decode()
                if not hmac.compare_digest(self.headers.get('Authorization','').encode(),expected.encode()):
                    self.send_response(401)
                    self.send_header('WWW-Authenticate','Basic realm="AI Hub"')
                    self.send_header('Cache-Control','no-store')
                    self.send_header('Content-Length','0')
                    self.end_headers()
                    return False
            return True
        def reply(self,status,data):
            body=json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if not self.authorized(): return
            if self.path=='/':
                body=Path(__file__).with_name('index.html').read_bytes()
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(body)))
                self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'")
                self.end_headers()
                return self.wfile.write(body)
            if self.path=='/jobs': return self.reply(200,Jobs(hub.path).list())
            if self.path=='/devices': return self.reply(200,Devices(hub.path).list())
            if self.path=='/connections': return self.reply(200,Connections(hub.path).list())
            if self.path=='/providers': return self.reply(200,capabilities())
            if self.path=='/catalog': return self.reply(200,list_chats(hub.path))
            if self.path=='/health': return self.reply(200,{'status':'ok'})
            queries={'/reservations':'SELECT file_reservations.*,agents.name FROM file_reservations JOIN agents ON agents.id=agent','/messages':'SELECT messages.*,s.name AS sender_name,r.name AS recipient_name FROM messages JOIN agents s ON s.id=sender JOIN agents r ON r.id=recipient ORDER BY messages.id DESC','/projects':'SELECT * FROM projects','/agents':'SELECT id,name,provider,project FROM agents','/sessions':'SELECT sessions.*,agents.name FROM sessions JOIN agents ON agents.id=sessions.agent ORDER BY agent,number DESC','/tasks':'SELECT * FROM tasks'}
            if self.path in queries:
                with sqlite3.connect(hub.path) as db:
                    db.row_factory=sqlite3.Row
                    return self.reply(200,[dict(r) for r in db.execute(queries[self.path])])
            self.reply(404,{'error':'Not found'})
        def do_POST(self):
            if not self.authorized(): return
            origin=self.headers.get('Origin')
            host=self.headers.get('Host')
            if (origin and origin not in ('http://'+str(host),'https://'+str(host))) or self.headers.get_content_type()!='application/json':
                return self.reply(403,{'error':'Origin or content type rejected'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=65536: return self.reply(400,{'error':'Invalid length'})
                d=json.loads(self.rfile.read(length))
                if self.path=='/jobs/propose': return self.reply(201,{'id':Jobs(hub.path).propose(d['task'],d['device'],d['objective'])})
                if self.path=='/jobs/cancel':
                    Jobs(hub.path).cancel(d['id'])
                    return self.reply(200,{'status':'cancelled'})
                if self.path=='/devices/enroll': return self.reply(201,Devices(hub.path).enroll(d['name']))
                if self.path=='/devices/heartbeat': return self.reply(200,Devices(hub.path).heartbeat(d['id'],d['token']))
                if self.path=='/devices/revoke':
                    Devices(hub.path).revoke(d['id'])
                    return self.reply(200,{'status':'revoked'})
                if self.path=='/connections/preferences':
                    Connections(hub.path).set_enabled(d['provider'],d['enabled'])
                    return self.reply(200,{'status':'saved'})
                if self.path=='/catalog/import': return self.reply(200,import_links(hub.path,d['provider'],d['rows']))
                if self.path=='/catalog/associate':
                    associate_chat(hub,d['catalog_id'],d['agent'],d['number'])
                    return self.reply(200,{'status':'linked'})
                if self.path=='/catalog':
                    save_chat(hub.path,d['provider'],d['title'],d['url'])
                    return self.reply(201,{'status':'saved'})
                if self.path=='/reservations': return self.reply(200,hub.reserve_path(d['agent'],d['path']))
                if self.path=='/reservations/release':
                    hub.release_path(d['agent'],d['path'])
                    return self.reply(200,{'status':'released'})
                if self.path=='/queue': return self.reply(200,hub.work_queue(d['project']))
                if self.path=='/projects/edran': return self.reply(200,hub.setup_edran())
                if self.path=='/projects': return self.reply(201,{'id':hub.add_project(d['name'])})
                if self.path=='/agents': return self.reply(201,{'id':hub.add_agent(d['name'],d['provider'],d.get('context',''),d.get('number',1),d.get('project',1))})
                if self.path=='/sessions/renew': return self.reply(200,hub.renew(d['agent'],d.get('reason','context')))
                if self.path=='/sessions/link':
                    hub.link_session(d['agent'],d['number'],d['url'])
                    return self.reply(200,{'status':'linked'})
                if self.path=='/agents/context':
                    hub.update_context(d['agent'],d['context'])
                    return self.reply(200,{'status':'saved'})
                if self.path=='/messages': return self.reply(201,{'id':hub.send_message(d['sender'],d['recipient'],d['body'])})
                if self.path=='/github/sync': return self.reply(200,MemoryStore(hub.path).sync(d['repo'],d['ref']))
                if self.path=='/github/history': return self.reply(200,MemoryStore(hub.path).history(d['repo'],d['ref']))
                if self.path=='/github/load': return self.reply(200,MemoryStore(hub.path).load(d['id']))
                if self.path=='/github/agent': return self.reply(200,GitHubMemory(d['repo'],d.get('ref','coordination/edran')).agent_snapshot(d['role']))
                if self.path=='/github/snapshot': return self.reply(200,GitHubMemory(d['repo'],d.get('ref','coordination/edran')).snapshot())
                if self.path=='/codex/prepare': return self.reply(200,prepare_codex_task(d['repo'],d['ref'],d['objective']))
                if self.path=='/dispatch': return self.reply(200,prepare_dispatch(hub.continuity(d['agent'])))
                if self.path=='/continuity': return self.reply(200,hub.continuity(d['agent']))
                if self.path=='/tasks/dependency':
                    hub.add_dependency(d['task'],d['prerequisite'])
                    return self.reply(200,{'status':'saved'})
                if self.path=='/tasks/status':
                    hub.set_task_status(d['id'],d['status'])
                    return self.reply(200,{'status':'saved'})
                if self.path=='/tasks': return self.reply(201,{'id':hub.add_task(d['agent'],d['description'],d.get('priority',2))})
                self.reply(404,{'error':'Not found'})
            except (ValueError,KeyError,TypeError,AttributeError,sqlite3.IntegrityError):
                self.reply(400,{'error':'Invalid request'})
    return Handler

if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',8000),handler_for(Hub('hub.db'))).serve_forever()
