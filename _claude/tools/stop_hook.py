#!/usr/bin/env python3
"""Stop hook for the vault. Runs check_vault.py when Claude finishes a turn.
If the check fails, exit code 2 sends the report back to Claude, which must fix it before stopping.
It never blocks twice in a row, so a failure Claude cannot fix does not loop."""
import json, os, subprocess, sys
try: d = json.load(sys.stdin)
except Exception: d = {}
if d.get('stop_hook_active'): sys.exit(0)
root = os.environ.get('CLAUDE_PROJECT_DIR') or d.get('cwd') or os.getcwd()
tool = os.path.join(root, '_claude/tools/check_vault.py')
if not os.path.exists(tool): sys.exit(0)
r = subprocess.run([sys.executable, '-I', tool], cwd=root, capture_output=True, text=True)
if r.returncode:
    sys.stderr.write('Vault check failed. Fix these before ending the turn, or say plainly that the run failed.\n' + (r.stdout + r.stderr)[-2500:])
    sys.exit(2)
