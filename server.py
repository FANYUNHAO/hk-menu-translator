"""Run locally: python app/server.py. Opens no browser and stores no images."""
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from core import GLOSSARY, recommend
from ai import extract_image

ROOT=Path(__file__).resolve().parent
TOKEN=secrets.token_urlsafe(24)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass  # Avoid logging images, menu text and preferences.
    def send(self,status,obj,typ='application/json; charset=utf-8'):
        blob=json.dumps(obj,ensure_ascii=False).encode() if typ.startswith('application/json') else obj
        self.send_response(status)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(blob)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers(); self.wfile.write(blob)
    def do_GET(self):
        path=urlsplit(self.path).path
        files={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        if path=='/api/config': return self.send(200,dict(token=TOKEN,live_ai=bool(os.environ.get('OPENAI_API_KEY')),glossary=GLOSSARY))
        if path=='/api/sample': return self.send(200,json.loads((ROOT/'sample_menu.json').read_text(encoding='utf-8')))
        if path in files:
            name,typ=files[path]; return self.send(200,(ROOT/name).read_bytes(),typ)
        self.send(404,dict(error='Not found'))
    def do_POST(self):
        if self.headers.get('X-MenuMate-Token')!=TOKEN: return self.send(403,dict(error='Refresh the page and try again'))
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<8*1024*1024: return self.send(413,dict(error='Request too large or empty'))
            body=json.loads(self.rfile.read(length))
            if not isinstance(body,dict): raise ValueError('Expected a JSON object')
            if self.path=='/api/recommend':
                if body.get('confirmed') is not True: raise ValueError('Confirm the menu first')
                result=recommend(body.get('menu'),body.get('budget'),body.get('avoid'),body.get('allergies'),bool(body.get('include_drink',True)))
            elif self.path=='/api/extract': result=extract_image(body.get('image'))
            else: return self.send(404,dict(error='Not found'))
            self.send(200,result)
        except (ValueError,TypeError,KeyError,json.JSONDecodeError) as e: self.send(400,dict(error=str(e)))
        except Exception: self.send(500,dict(error='The request failed. No result was confirmed.'))

if __name__=='__main__':
    port=int(os.environ.get('MENUMATE_PORT','8765'))
    print(f'MenuMate running at http://127.0.0.1:{port} (Ctrl+C to stop)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
