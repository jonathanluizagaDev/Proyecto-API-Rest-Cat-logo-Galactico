#!/usr/bin/env python3
"""Genera evidencia real de logs en rutas del Catálogo Galáctico."""
import datetime, hashlib, html, json, os, pathlib, re, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = os.environ.get('API_URL', 'http://localhost:5080')
UA = 'PracticaLogs-Galactico/1.0'
OUT = ROOT / 'docs/practica-logs'
creds = json.loads((pathlib.Path.home() / '.local/var/catalogo-mysql/actividad-logs.json').read_text())
casos = []
token = None

def pedir(titulo, metodo, ruta, esperado, datos=None, autenticar=True):
    headers = {'User-Agent': UA}
    if datos is not None: headers['Content-Type'] = 'application/json'
    if autenticar and token: headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(BASE + ruta, data=json.dumps(datos).encode() if datos is not None else None, headers=headers, method=metodo)
    try: res = urllib.request.urlopen(req, timeout=20)
    except urllib.error.HTTPError as e: res = e
    raw = res.read().decode()
    body = json.loads(raw) if raw else None
    assert res.status == esperado, (titulo, res.status, body)
    safe_body = dict(body) if isinstance(body, dict) else body
    if isinstance(safe_body, dict) and 'token' in safe_body: safe_body['token'] = '[OMITIDO]'
    caso = {'titulo': titulo, 'metodo': metodo, 'ruta': ruta, 'estado': res.status,
            'cid': res.headers.get('X-Correlation-Id'), 'respuesta': safe_body, 'autenticada': bool(autenticar and token)}
    if datos is not None: caso['solicitud'] = '[Credenciales omitidas]' if ruta.endswith('/login') else datos
    casos.append(caso)
    return body

login = pedir('Autenticación para operar el catálogo', 'POST', '/api/auth/login', 200, creds, False)
token = login['token']
planeta = {'nombre': 'Planeta evidencia ' + str(time.time_ns()), 'sector': 'Práctica de logs', 'clima': 'Templado', 'nivelPeligro': 3}
creado = pedir('Creación de un planeta', 'POST', '/api/planetas', 201, planeta)
id_planeta = creado['id']
try:
    pedir('Consulta del planeta creado', 'GET', f'/api/planetas/{id_planeta}', 200)
    pedir('Rechazo de planeta duplicado', 'POST', '/api/planetas', 409, planeta)
    pedir('Validación del nivel de peligro', 'POST', '/api/planetas', 400, dict(planeta, nivelPeligro=99))
    pedir('Protección de una ruta del catálogo', 'GET', '/api/planetas', 401, autenticar=False)
    pedir('Consulta de personajes', 'GET', '/api/personajes', 200)
    pedir('Ranking de poder', 'GET', '/api/personajes/ranking?por=poder', 200)
    pedir('Estadísticas del planeta', 'GET', f'/api/planetas/{id_planeta}/estadisticas', 200)
finally:
    pedir('Eliminación del planeta temporal de prueba', 'DELETE', f'/api/planetas/{id_planeta}', 204)

for intento in range(30):
    lines = '\n'.join(p.read_text() for p in (ROOT / 'logs').glob('catalogo-*.log')).splitlines()
    if all(any('cid=' + c['cid'] + ' ' in l and 'respondió' in l for l in lines) for c in casos): break
    time.sleep(.1)
for c in casos:
    assert c['cid']
    c['logs'] = [l for l in lines if 'cid=' + c['cid'] + ' ' in l]
    assert c['logs']
    for line in c['logs']:
        assert all(x in line for x in ('cid=', 'ip=', 'ua=[', 'huella=')), line
        assert token not in line and creds['contrasena'] not in line
        ip = re.search(r' ip=(\S+)', line).group(1)
        assert 'huella=' + hashlib.sha256((ip+'|'+UA).encode()).hexdigest()[:12] in line
    assert any('respondió '+str(c['estado'])+' en ' in l for l in c['logs'])
    if c['autenticada']: assert any('(usuario anonimo)' not in l and 'respondió' in l for l in c['logs'])
OUT.mkdir(parents=True, exist_ok=True)
fecha = datetime.datetime.now().astimezone().isoformat()
(OUT / 'resultados.json').write_text(json.dumps({'fecha':fecha,'casos':casos},indent=2,ensure_ascii=False)+'\n')
esc = lambda x: html.escape(str(x))
rows = ''.join(f'<tr><td>{i}</td><td>{esc(c["titulo"])}</td><td>{esc(c["metodo"]+" "+c["ruta"])}</td><td>{c["estado"]}</td><td>{esc(c["cid"])}</td></tr>' for i,c in enumerate(casos,1))
sections = ''
for i,c in enumerate(casos,1):
    sections += f'<section><h2>{i}. {esc(c["titulo"])}</h2><p><code>{esc(c["metodo"]+" "+c["ruta"])}</code> — HTTP <b>{c["estado"]}</b></p>'
    if 'solicitud' in c: sections += '<h3>Solicitud</h3><pre>'+esc(json.dumps(c['solicitud'],indent=2,ensure_ascii=False))+'</pre>'
    sections += '<h3>Respuesta real</h3><pre>'+esc(json.dumps(c['respuesta'],indent=2,ensure_ascii=False))+'</pre><p>Cabecera <code>X-Correlation-Id: '+esc(c['cid'])+'</code></p><h3>Log filtrado por ese cid</h3><pre>'+esc('\n'.join(c['logs']))+'</pre></section>'
# Evidencia directa de configuración y código del proyecto, sin secretos.
config=json.loads((ROOT/'appsettings.json').read_text())
fragmentos = [('Configuración Serilog (appsettings.json)',json.dumps(config['Serilog'],indent=2,ensure_ascii=False)),
 ('Orden del pipeline (Program.cs)', (ROOT/'Program.cs').read_text().split('var app = builder.Build();')[1]),
 ('Contexto y resumen de petición (Middleware/ContextoPeticionMiddleware.cs)',(ROOT/'Middleware/ContextoPeticionMiddleware.cs').read_text())]
codigo=''.join('<h3>'+esc(title)+'</h3><pre>'+esc(code)+'</pre>' for title,code in fragmentos)
text='''<!doctype html><html lang="es"><meta charset="utf-8"><title>Práctica de logs — Catálogo Galáctico</title><style>@page{size:A4;margin:16mm}body{font:14px system-ui;color:#18253a;margin:30px auto;max-width:1050px}h1,h2,h3{color:#174b79}h1{font-size:30px}h2{margin-top:28px}h3{font-size:14px}pre{font:11px ui-monospace,monospace;background:#edf2f7;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;font-size:11px}td,th{border:1px solid #ccd5e0;padding:7px;text-align:left}th{background:#e4eef8}.cover{padding:30px 0}.note{background:#eaf4ed;padding:14px}@media print{body{margin:0}section{break-before:page}h2,h3{break-after:avoid}pre{break-inside:avoid}table{font-size:9px}}</style>
<div class="cover"><h1>Práctica de logs</h1><h2>Catálogo Galáctico — Tecnologías Web I</h2><p>Estudiante: Jonathan Luizaga</p><p>Fecha de ejecución: '''+esc(fecha)+'''</p><h2>Consigna</h2><p>Implementar logs en el propio proyecto galáctico y elaborar un documento con evidencias de su funcionamiento, según Practica de logs.pdf.</p><h2>Implementación</h2><p>El proyecto utiliza ASP.NET Core .NET 10, Entity Framework Core y MySQL nativo 8.4.11. Serilog registra las peticiones en consola y en archivos diarios. MySQL Workbench se utiliza como cliente gráfico de la base. Se adaptó el contexto de petición del ejemplo BackofficeApi al Catálogo Galáctico.</p><p>El middleware cubre las rutas del proyecto: planetas, personajes, cartas, eventos y usuarios. JWT permite identificar al usuario autenticado. Las evidencias siguientes comprueban rutas de planetas, personajes y autenticación mediante peticiones HTTP reales ejecutadas por Python.</p><p>Cada resumen contiene cid, ip, ua, huella, método, ruta, estado HTTP, duración en milisegundos e identificador de usuario. El cid se devuelve además en la cabecera X-Correlation-Id. La huella es SHA-256 de ip|ua truncado a 12 caracteres y no constituye una autenticación.</p><p class="note">Las diez peticiones y sus verificaciones pasaron. Se creó un planeta temporal y se eliminó al finalizar. No se eliminaron registros ajenos a esta prueba. No se muestran contraseñas ni tokens.</p></div><h2>Resultados</h2><table><thead><tr><th>N.º</th><th>Caso</th><th>Ruta</th><th>HTTP</th><th>cid</th></tr></thead><tbody>'''+rows+'''</tbody></table>'''+sections+'''<section><h2>Evidencia de implementación</h2><p>Fragmentos tomados del código y configuración locales usados en esta ejecución.</p>'''+codigo+'''</section><section><h2>Cómo revisar y repetir</h2><p>1. Iniciar MySQL local y ejecutar dotnet run --launch-profile http desde el proyecto.</p><p>2. Abrir http://localhost:5080/swagger. Crear un usuario si fuera necesario, hacer login y pegar el token en Authorize.</p><p>3. Ejecutar las rutas del cuadro y comparar la cabecera X-Correlation-Id con el campo cid del archivo logs/catalogo-YYYYMMDD.log. En VS Code puede buscarse el cid con Cmd+F.</p><p>4. Para repetir las mismas verificaciones automáticas en este equipo, ejecutar python3 scripts/practica_logs.py. Utiliza las credenciales privadas del usuario de actividad guardadas fuera del repositorio.</p><p>5. Revisar docs/practica-logs/resultados.json y PRACTICA_LOGS.html. El PDF corresponde a la ejecución indicada en la portada; si se repite la prueba, volver a imprimir el HTML.</p><h2>Interpretación</h2><p>201 confirma que el planeta se guardó; 200 confirma consultas correctas; 409 identifica el duplicado; 400 evidencia una entrada fuera de rango; 401 corresponde al acceso sin token; 204 confirma la limpieza del planeta de prueba. Todas estas respuestas tienen un resumen correlacionado en el log. Los login añaden una línea sobre el resultado de autenticación.</p><p>El registro de peticiones se guarda en archivos, no en una tabla MySQL. Los errores de negocio conservan su estado HTTP en el resumen. No se provocaron fallos internos 500 ni se verificó rotación durante varios días.</p><p>Archivos relevantes: Program.cs, appsettings.json, Middleware/ContextoPeticionMiddleware.cs, Middleware/ManejadorGlobalExcepciones.cs y Services/AuthService.cs.</p></section></html>'''
(OUT/'PRACTICA_LOGS.html').write_text(text)
print('10 peticiones verificadas. Documento: '+str(OUT/'PRACTICA_LOGS.html'))
