"""Import titles and IDs only, never message bodies."""
import json
import re
from catalog import save_chat

def import_chatgpt(path,raw):
    if len(raw)>20_000_000: raise ValueError('Export too large')
    rows=json.loads(raw)
    if not isinstance(rows,list): raise ValueError('Expected conversations array')
    imported=skipped=0
    for row in rows:
        if not isinstance(row,dict):
            skipped+=1
            continue
        cid=row.get('conversation_id') or row.get('id')
        title=row.get('title')
        if not isinstance(cid,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,128}',cid) or not isinstance(title,str) or not title.strip() or len(title)>500:
            skipped+=1
            continue
        save_chat(path,'ChatGPT',title,'https://chatgpt.com/c/'+cid)
        imported+=1
    return {'processed':imported,'skipped':skipped}
