"""Portable local launcher. Python 3.10 or newer, no external packages required."""
import os
import runpy
import sys
import threading
import webbrowser
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'app'))
port=int(os.environ.get('MENUMATE_PORT','8765'))
threading.Timer(1.0,lambda:webbrowser.open(f'http://127.0.0.1:{port}')).start()
runpy.run_path(str(root/'app/server.py'),run_name='__main__')
