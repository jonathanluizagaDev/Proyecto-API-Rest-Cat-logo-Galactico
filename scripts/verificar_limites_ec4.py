import urllib.request,urllib.error,json,pathlib
out=[]
def req(method,path,body=None):
 q=urllib.request.Request('http://127.0.0.1:8080'+path,data=body,headers={'Content-Type':'application/json'},method=method)
 try:r=urllib.request.urlopen(q)
 except urllib.error.HTTPError as e:r=e
 return r.status,r.headers.get('X-Correlation-Id')
for method,path,body in [('PUT','/api/usuarios/1',b'{"nombre":"No autorizado"}'),('GET','/api/usuarios/administracion',None),('POST','/api/planetas',b'{}')]:
 status,cid=req(method,path,body);assert status==401;out.append({'metodo':method,'ruta':path,'estado':status,'cid':cid})
states=[req('GET','/api/auth/yo')[0] for _ in range(65)]
assert 429 in states and req('GET','/health')[0]==200
out.append({'prueba':'Limite general en ráfaga; health exento','estados':states,'health':200})
pathlib.Path('docs/ec4/pruebas-adicionales.json').write_text(json.dumps(out,indent=2))
p=pathlib.Path('informe.md');t=p.read_text().replace('401*','401').replace('*Protección declarada; los 401 de estas rutas concretas se verificarán por separado.','Los 401 de estas rutas también se ejecutaron. Ráfaga general produjo 429 y health 200.\nLa prueba de BD detenida devolvió 500 ProblemDetails sin stack y el mismo cid en\ncabecera/cuerpo; detalle interno quedó en log. No se dejó endpoint de diagnóstico.');p.write_text(t)
print('401 adicionales, límite general y health correctos.')
