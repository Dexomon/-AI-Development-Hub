"""Send a single authenticated heartbeat to the loopback Hub."""
import argparse
import getpass
import json
import urllib.request
import base64

def heartbeat(ident,token,password='',port=8000):
    if type(port) is not int or not 1<=port<=65535: raise ValueError('Invalid port')
    if type(ident) is not int or ident<1: raise ValueError('Invalid device ID')
    if not isinstance(token,str) or not token: raise ValueError('Missing token')
    headers={'Content-Type':'application/json'}
    if password:
        headers['Authorization']='Basic '+base64.b64encode(('hub:'+password).encode()).decode()
    req=urllib.request.Request(f'http://127.0.0.1:{port}/devices/heartbeat',data=json.dumps({'id':ident,'token':token}).encode(),headers=headers)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with opener.open(req,timeout=5) as response:
        return json.loads(response.read(4096))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('id',type=int)
    parser.add_argument('--port',type=int,default=8000)
    args=parser.parse_args()
    print(heartbeat(args.id,getpass.getpass('Device token: '),getpass.getpass('Hub password (blank if unset): '),args.port))
