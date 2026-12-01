import pathlib,json,urllib.request,urllib.error,subprocess
p=pathlib.Path.cwd();e=dict(l.split('=',1) for l in (p/'.env').read_text().splitlines() if '=' in l)
url='http://127.0.0.1:8080'
r=urllib.request.urlopen(urllib.request.Request(url+'/api/auth/login',data=json.dumps({'correo':e['ADMIN_CORREO'],'contrasena':e['ADMIN_PASSWORD']}).encode(),headers={'Content-Type':'application/json'}));t=json.load(r)['token']
subprocess.run(['docker','compose','stop','db'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 try:r=urllib.request.urlopen(urllib.request.Request(url+'/api/usuarios/1',headers={'Authorization':'Bearer '+t}),timeout=60)
 except urllib.error.HTTPError as ex:r=ex
 body=json.load(r);cid=r.headers['X-Correlation-Id'];assert r.status==500 and body['correlationId']==cid and 'stack' not in json.dumps(body).lower()
 (p/'docs/ec4/error-controlado.json').write_text(json.dumps({'prueba':'Base aislada detenida temporalmente','estado':r.status,'cabeceraCid':cid,'respuesta':body},indent=2,ensure_ascii=False))
 print('500 ProblemDetails sin stack; misma correlación en cabecera y cuerpo.')
finally:subprocess.run(['docker','compose','start','db'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
