# Workspace inspection

Run `python local_workspace.py "C:\\path\\to\\project"` from the Hub checkout. The selected directory must be a standard Git checkout. The inspector reads HEAD and detects project.godot without executing Git or modifying the workspace. It reports branch or detached commit, not the current branch commit SHA. Remote identity is not verified yet; worktrees and submodules with a .git file are unsupported. No remote access or execution is enabled.
