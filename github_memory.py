"""Read-only GitHub integration. Optional token from server environment."""
import json
import os
import re
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import base64

DEFAULT_FILES=('docs/team/CHAT.md','docs/team/README.md','docs/team/PROTOCOLO_CONTINUACION_BD.md','docs/team/COLA_PERMANENTE_BD.md')
class GitHubMemory:
    def __init__(self,repo,ref='coordination/edran'):
        if not isinstance(repo,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):
            raise ValueError('Invalid repository')
        if not isinstance(ref,str) or not ref or len(ref)>200: raise ValueError('Invalid ref')
        self.repo=repo
        self.ref=ref
    def get(self,path,params=None):
        url='https://api.github.com/repos/'+self.repo+'/'+path
        if params: url+='?'+urlencode(params)
        headers={'Accept':'application/vnd.github+json','User-Agent':'AI-Development-Hub'}
        token=os.environ.get('HUB_GITHUB_TOKEN')
        if token: headers['Authorization']='Bearer '+token
        try:
            with urlopen(Request(url,headers=headers),timeout=10) as response:
                raw=response.read(2000001)
                if len(raw)>2000000: raise ValueError('Response too large')
                return json.loads(raw)
        except HTTPError as e:
            raise ValueError('GitHub HTTP '+str(e.code)) from None
        except URLError:
            raise ValueError('GitHub unavailable') from None
    def snapshot(self):
        head=self.get('commits/'+quote(self.ref,safe=''))['sha']
        files=[]
        for path in DEFAULT_FILES:
            try:
                data=self.get('contents/'+quote(path,safe='/'),{'ref':head})
                content=base64.b64decode(data['content']).decode('utf-8')
                files.append({'path':path,'sha':data['sha'],'text':content[:24000],'truncated':len(content)>24000})
            except (ValueError,KeyError) as e:
                files.append({'path':path,'error':str(e)})
        commits=self.get('commits',{'sha':head,'per_page':10})
        pulls=self.get('pulls',{'state':'open','per_page':20})
        return {'repo':self.repo,'ref':self.ref,'head':head,'files':files,
                'commits':[{'sha':c['sha'],'message':c['commit']['message'],'url':c['html_url']} for c in commits],
                'pulls':[{'number':p['number'],'title':p['title'],'url':p['html_url']} for p in pulls],
                'limits':{'commits':10,'pulls':20,'file_chars':24000}}

    def agent_snapshot(self,role):
        if role not in ('A','B','C','D'): raise ValueError('Invalid role')
        report=self.snapshot()
        path='docs/team/tasks/PROGRAMADOR_'+role+'.md'
        try:
            data=self.get('contents/'+quote(path,safe='/'),{'ref':report['head']})
            content=base64.b64decode(data['content']).decode('utf-8')
            report['instructions']={'path':path,'text':content[:48000],'truncated':len(content)>48000,'sha':data['sha']}
        except (ValueError,KeyError) as e:
            report['instructions']={'path':path,'error':str(e)}
        report['role']=role
        return report
