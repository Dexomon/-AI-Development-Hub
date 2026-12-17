"""Inspect an explicitly selected local Git workspace without running commands."""
import argparse
import json
from pathlib import Path
import re

def inspect_workspace(folder):
    root=Path(folder).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Workspace must be a directory')
    git=root/'.git'
    if git.is_symlink() or not git.is_dir():
        raise ValueError('Select a standard Git checkout; worktrees are not yet supported')
    head=git/'HEAD'
    if head.is_symlink() or not head.is_file() or head.stat().st_size>4096:
        raise ValueError('Invalid HEAD')
    value=head.read_text(encoding='utf-8').strip()
    branch=None
    commit=None
    if value.startswith('ref: refs/heads/'):
        branch=value[len('ref: refs/heads/'):]
        if not branch or any(p in ('','.','..') for p in branch.split('/')) or not re.fullmatch(r'[A-Za-z0-9_./-]+',branch):
            raise ValueError('Unsupported branch name')
    elif re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',value):
        commit=value
    else:
        raise ValueError('Invalid HEAD format')
    return {'workspace':root.name,'git_checkout':True,'branch':branch,'detached_commit':commit,
            'godot_project':(root/'project.godot').is_file(),'remote_verified':False,'execution_enabled':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder')
    args=parser.parse_args()
    print(json.dumps(inspect_workspace(args.folder),indent=2))
