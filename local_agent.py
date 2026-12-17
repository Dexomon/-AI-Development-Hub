"""Read-only local inventory. No command execution or credential access."""
import json
import platform
import shutil
from datetime import datetime, timezone

def inventory():
    return {'platform':platform.system(),'architecture':platform.machine(),
            'checked_at':datetime.now(timezone.utc).isoformat(),
            'tools':{name:{'found_on_path':shutil.which(name) is not None}
                     for name in ('git','python','node','codex','claude','gemini','antigravity','godot','blender')},
            'remote_execution':False}

if __name__=='__main__':
    print(json.dumps(inventory(),indent=2))
