#!/usr/bin/env python3
"""Ejecuta la actividad real y genera evidencia sin guardar tokens ni contraseñas."""
import datetime, hashlib, html, json, os, pathlib, re, time, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = os.environ.get('API_URL', 'http://localhost:5080')
UA = 'ActividadLogs-CatalogoGalactico/1.0'
correo = os.environ['LOGS_CORREO']
clave = os.environ['LOGS_CONTRASENA']

def peticion(metodo, ruta, datos=None, token=None):
    headers = {'User-Agent': UA}
    if datos is not None: headers['Content-Type'] = 'application/json'
    if token: headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(BASE + ruta, data=json.dumps(datos).encode() if datos is not None else None, headers=headers, method=metodo)
    try: response = urllib.request.urlopen(req, timeout=20)
    except urllib.error.HTTPError as error: response = error
    body = response.read().decode()
    try: body = json.loads(body)
    except ValueError: pass
    return {'metodo': metodo, 'ruta': ruta, 'estado': response.status, 'cid': response.headers.get('X-Correlation-Id'), 'respuesta': body}

casos = []
r = peticion('POST', '/api/auth/login', {'correo': correo, 'contrasena': clave})
assert r['estado'] == 200, r
access_token = r['respuesta'].pop('token')
r['respuesta']['token'] = '[OMITIDO]'
casos.append(r)
r = peticion('GET', '/api/auth/yo', token=access_token)
assert r['estado'] == 200, r
usuario = str(r['respuesta']['id'])
casos.append(r)
r = peticion('GET', '/api/auth/yo')
assert r['estado'] == 401, r
casos.append(r)
r = peticion('POST', '/api/auth/login', {'correo': correo, 'contrasena': 'Incorrecta-' + str(time.time_ns())})
assert r['estado'] == 401, r
casos.append(r)

# Esperar únicamente la escritura del sink; las peticiones ya terminaron.
for intento in range(30):
    lines = '\n'.join(p.read_text() for p in (ROOT / 'logs').glob('catalogo-*.log')).splitlines()
    if all(any('cid=' + c['cid'] + ' ' in l and 'respondió' in l for l in lines) for c in casos): break
    time.sleep(.1)
for c in casos:
    assert c['cid'], c
    c['logs'] = [l for l in lines if 'cid=' + c['cid'] + ' ' in l]
    assert c['logs'], c
    for line in c['logs']:
        assert all(field in line for field in ('cid=', 'ip=', 'ua=[', 'huella=')), line
        assert access_token not in line and clave not in line, 'Secreto en log'
        ip = re.search(r' ip=(\S+)', line).group(1)
        huella = hashlib.sha256((ip + '|' + UA).encode()).hexdigest()[:12]
        assert 'huella=' + huella in line, line
    expected_user = usuario if c is casos[1] else 'anonimo'
    assert any(f"respondió {c['estado']} en " in l and f'(usuario {expected_user})' in l for l in c['logs']), c
assert len(casos[0]['logs']) >= 2 and len(casos[3]['logs']) >= 2
out = ROOT / 'docs/evidencias-logs'
out.mkdir(parents=True, exist_ok=True)
report = {'fecha': datetime.datetime.now().astimezone().isoformat(), 'api': BASE, 'casos': casos}
(out / 'resultados.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
esc = lambda x: html.escape(str(x))
sections = ''.join(f'<h2>{i}. {esc(c["metodo"])} {esc(c["ruta"])} — HTTP {c["estado"]}</h2><p>Cabecera de respuesta: <code>X-Correlation-Id: {esc(c["cid"])}</code></p><pre>{esc(json.dumps(c["respuesta"],indent=2,ensure_ascii=False))}</pre><p>Líneas filtradas por ese mismo cid:</p><pre>{esc(chr(10).join(c["logs"]))}</pre>' for i,c in enumerate(casos,1))
(out / 'EVIDENCIAS_LOGS.html').write_text('''<!doctype html><html lang="es"><meta charset="utf-8"><title>Actividad de logs — Catálogo Galáctico</title><style>body{font:16px system-ui;max-width:1100px;margin:40px auto;padding:20px;color:#172033}h1,h2{color:#163c6b}pre{background:#edf2f7;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}h2{margin-top:36px}@media print{body{margin:0}h2{break-after:avoid}pre{break-inside:avoid}}</style><h1>Actividad de clase: Logs</h1><p>Proyecto: Catálogo Galáctico. Adaptación del ejemplo BackofficeApi.</p><p>Fecha: ''' + esc(report['fecha']) + '''</p><p>Entorno: API local y servidor MySQL nativo, administrable desde MySQL Workbench. Peticiones HTTP ejecutadas por Python; no se ejecutó Postman Runner.</p><p>Se comprueban cuatro peticiones: login correcto, consulta con token, consulta sin token y login incorrecto. Las respuestas y los logs son resultados reales. El token se omite del documento.</p>''' + sections + '''<h2>Comprobación de correlación</h2><p>En cada caso el cid de las líneas coincide con X-Correlation-Id de la respuesta. Los login generan dos líneas con el mismo cid: el resultado de autenticación y el resumen HTTP. La consulta autenticada muestra el identificador real del usuario; las peticiones sin identidad muestran anonimo.</p><p>ip identifica la dirección de conexión; ua es el User-Agent; huella son los primeros 12 caracteres de SHA-256(ip|ua). La misma IP y User-Agent conservan la huella aunque cambia el cid. La huella no autentica a una persona.</p><p>El script verifica automáticamente estados, campos, huella, correlación, usuario y ausencia de credenciales en las líneas capturadas.</p></html>''')
print('Actividad verificada: 200, 200, 401, 401. Evidencia: ' + str(out / 'EVIDENCIAS_LOGS.html'))
