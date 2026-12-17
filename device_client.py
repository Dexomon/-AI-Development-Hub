"""Send a single authenticated heartbeat to the loopback Hub."""
import argparse
import getpass
import json
import urllib.request
import base64
import time
import urllib.error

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

def monitor(ident,token,password='',port=8000,interval=30):
    if not 10<=interval<=300: raise ValueError('Interval must be 10–300 seconds')
    while True:
        try:
            heartbeat(ident,token,password,port)
            print('Heartbeat accepted',flush=True)
        except urllib.error.HTTPError as exc:
            if exc.code in (400,401,403):
                print('Credentials rejected; monitoring stopped',flush=True)
                return
            print('Hub temporarily unavailable',flush=True)
        except (OSError,ValueError):
            print('Hub temporarily unavailable',flush=True)
        time.sleep(interval)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('id',type=int)
    parser.add_argument('--port',type=int,default=8000)
    parser.add_argument('--watch',action='store_true')
    parser.add_argument('--interval',type=int,default=30)
    args=parser.parse_args()
    token=getpass.getpass('Device token: ')
    password=getpass.getpass('Hub password (blank if unset): ')
    try:
        if args.watch: monitor(args.id,token,password,args.port,args.interval)
        else: print(heartbeat(args.id,token,password,args.port))
    except KeyboardInterrupt:
        print('Stopped')
