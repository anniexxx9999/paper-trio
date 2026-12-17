import os,json,re,webbrowser,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
os.chdir(Path(__file__).parent)
os.umask(0o077)
Path('记录').mkdir(exist_ok=True)
host='127.0.0.1:18438'
class Handler(BaseHTTPRequestHandler):
 def send(self,data,typ='application/json'):
  self.send_response(200)
  self.send_header('Content-Type',typ+'; charset=utf-8')
  self.send_header('Cache-Control','no-store')
  self.send_header('Content-Security-Policy',"default-src 'self'; font-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'")
  self.end_headers()
  self.wfile.write(data)
 def do_GET(self):
  if self.headers.get('Host')!=host:return self.send_error(403)
  if self.path=='/ink.ttf':self.path='/笔迹.ttf'
  if self.path in ('/wenkai.ttf','/qingsong.ttf','/笔迹.ttf'):
   font=Path(self.path[1:])
   if not font.is_file():return self.send_error(404)
   return self.send(font.read_bytes(),'font/ttf')
  if self.path=='/':return self.send(Path('index.html').read_bytes(),'text/html')
  if self.path!='/notes':return self.send_error(404)
  notes={}
  for f in Path('记录').glob('????-??-??.md'):
   for part in f.read_text().split('\n## ')[1:]:
    k,_,v=part.partition('\n')
    notes[f.stem+k]=v.strip()
  self.send(json.dumps(notes).encode())
 def do_POST(self):
  if self.path!='/notes' or self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host:return self.send_error(403)
  day,key,old,val=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  if not re.fullmatch(r'\d{4}-\d\d-\d\d',day) or not re.fullmatch('[一-龥]+',key) or '\n## ' in val:return self.send_error(400)
  f=Path('记录',day+'.md')
  parts=(f.read_text() if f.exists() else '# '+day).split('\n## ')
  i=next((i for i,p in enumerate(parts) if p.startswith(key+'\n')),len(parts))
  if i==len(parts):parts.append(key+'\n')
  if parts[i].partition('\n')[2].strip()!=old.strip():return self.send_error(409)
  parts[i]=key+'\n'+val.strip()+'\n'
  tmp=f.with_suffix('.tmp')
  tmp.write_text('\n## '.join(parts))
  tmp.replace(f)
  self.send(b'{}')
server=HTTPServer(('127.0.0.1',18438),Handler)
if os.getenv('SHOW'):threading.Timer(.4,lambda:webbrowser.open('http://'+host)).start()
server.serve_forever()
