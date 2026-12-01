"""Pruebas reales en la base aislada de Compose; nunca escribe tokens/contraseñas en evidencias."""
import urllib.request, urllib.error, json, pathlib, uuid, time, base64
base='http://localhost:8080'
root=pathlib.Path(__file__).resolve().parents[1]
env=dict(l.split('=',1) for l in (root/'.env').read_text().splitlines() if '=' in l)
resultados=[]
def call(nombre,metodo,ruta,esperado,datos=None,token=None,origen=None):
 h={}
 if datos is not None:h['Content-Type']='application/json'
 if token:h['Authorization']='Bearer '+token
 if origen:h['Origin']=origen
 if metodo=='OPTIONS':h['Access-Control-Request-Method']='PUT';h['Access-Control-Request-Headers']='authorization,content-type'
 req=urllib.request.Request(base+ruta,data=json.dumps(datos).encode() if datos is not None else None,headers=h,method=metodo)
 try:r=urllib.request.urlopen(req)
 except urllib.error.HTTPError as e:r=e
 body=r.read().decode(); payload=json.loads(body) if body.startswith('{') else body
 resultados.append({'caso':nombre,'estado':r.status,'esperado':esperado,'cid':r.headers.get('X-Correlation-Id'),'cors':r.headers.get('Access-Control-Allow-Origin')})
 assert r.status==esperado,(nombre,r.status,body)
 return payload,r.headers
for _ in range(120):
 try:
  if urllib.request.urlopen(base+'/health',timeout=2).status==200:break
 except Exception:time.sleep(2)
else:raise RuntimeError('API no disponible')
admin,_=call('Login administrador','POST','/api/auth/login',200,{'correo':env['ADMIN_CORREO'],'contrasena':env['ADMIN_PASSWORD']})
a=admin['token']
suffix=uuid.uuid4().hex[:8]; password=uuid.uuid4().hex
usuarios=[]
for n in range(2):
 correo=f'ec4-{suffix}-{n}@example.test'
 u,_=call('Registro seguro ignora rol/id','POST','/api/usuarios',201,{'nombre':f'EC4 {n}','correo':correo,'contrasena':password,'rol':'Administrador','id':99999})
 login,_=call('Login usuario','POST','/api/auth/login',200,{'correo':correo,'contrasena':password})
 claims=json.loads(base64.urlsafe_b64decode(login['token'].split('.')[1]+'=='))
 assert claims['role']=='Usuario' and u['id']!=99999
 usuarios.append((u['id'],login['token']))
uid,t=usuarios[0]; otro,ot=usuarios[1]
call('Sin token','GET',f'/api/usuarios/{uid}',401)
call('Token inválido','GET',f'/api/usuarios/{uid}',401,token='invalido')
call('Dueño consulta','GET',f'/api/usuarios/{uid}',200,token=t)
call('Ajeno consulta','GET',f'/api/usuarios/{uid}',403,token=ot)
call('Ajeno modifica','PUT',f'/api/usuarios/{uid}',403,{'nombre':'Intruso'},ot)
call('Dueño modifica','PUT',f'/api/usuarios/{uid}',204,{'nombre':'Nombre actualizado'},t)
u,_=call('Persistencia perfil','GET',f'/api/usuarios/{uid}',200,token=t);assert u['nombre']=='Nombre actualizado'
call('Administrador consulta otro perfil','GET',f'/api/usuarios/{uid}',200,token=a)
call('Administrador modifica otro perfil','PUT',f'/api/usuarios/{uid}',204,{'nombre':'Revisado por admin'},a)
call('Usuario ruta admin','GET','/api/usuarios/administracion',403,token=t)
call('Administrador ruta admin','GET','/api/usuarios/administracion',200,token=a)
call('Usuario escritura catálogo','POST','/api/planetas',403,{'nombre':'Bloqueado','sector':'X','clima':'X','nivelPeligro':1},t)
planeta,_=call('Admin escritura catálogo','POST','/api/planetas',201,{'nombre':'EC4-'+suffix,'sector':'X','clima':'X','nivelPeligro':1},a)
call('Admin elimina planeta temporal','DELETE',f"/api/planetas/{planeta['id']}",204,token=a)
_,h=call('Preflight permitido','OPTIONS',f'/api/usuarios/{uid}',204,origen=env['CORS_ORIGEN']);assert h.get('Access-Control-Allow-Origin')==env['CORS_ORIGEN']
_,h=call('Preflight rechazado','OPTIONS',f'/api/usuarios/{uid}',204,origen='https://intruso.invalid');assert not h.get('Access-Control-Allow-Origin')
for n in range(2):call('Login incorrecto','POST','/api/auth/login',401,{'correo':'inexistente@example.test','contrasena':'incorrecta'})
call('Límite login','POST','/api/auth/login',429,{'correo':'inexistente@example.test','contrasena':'incorrecta'})
call('Health independiente','GET','/health',200)
out=root/'docs/ec4';out.mkdir(parents=True,exist_ok=True)
(out/'resultados.json').write_text(json.dumps(resultados,indent=2,ensure_ascii=False))
print(f'{len(resultados)} casos correctos. Evidencias sin secretos en docs/ec4/resultados.json')
