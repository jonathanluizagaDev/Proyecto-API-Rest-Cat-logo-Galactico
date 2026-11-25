# Catálogo Galáctico — Trabajo final de Tecnologías Web I

Adaptación del proyecto Minimal API original a **ASP.NET Core Web API .NET 10 con controladores**, MySQL y EF Core, siguiendo la arquitectura del ejemplo BackofficeApi del docente. El código original se conserva como referencia conceptual; esta implementación no es idéntica a él.

Documentación detallada del código: [DOCUMENTACION_TECNICA.md](DOCUMENTACION_TECNICA.md).

Guía didáctica archivo por archivo: [GUIA_DE_ESTUDIO_DEL_CODIGO.md](GUIA_DE_ESTUDIO_DEL_CODIGO.md).

## Requisitos

- SDK .NET 10, VS Code con C# Dev Kit (opcional)
- Servidor MySQL en ejecución y una base `catalogo_galactico` creada
- `dotnet-ef` instalado (`dotnet tool install --global dotnet-ef --version 9.0.0`, o `dotnet tool update --global dotnet-ef --version 9.0.0`)

## Configuración segura (NO subir secretos al repositorio)

```bash
# Ejecutar en la carpeta donde está el .csproj
dotnet restore
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "server=localhost;port=3306;database=catalogo_galactico;user=USUARIO_FICTICIO;password=CLAVE_FICTICIA;SslMode=None"
```

Sustituye los datos ficticios por tu usuario y contraseña reales, **solo en tu equipo**.

Para generar y guardar una clave AES de 256 bits desde PowerShell:

```powershell
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
dotnet user-secrets set "Cifrado:Clave" ([Convert]::ToBase64String($bytes))
$rng.Dispose()
Remove-Variable bytes,rng
```

## Ejecutar

```bash
dotnet ef migrations list
dotnet ef database update
dotnet run --launch-profile http
```

Si recibes un problema de conexión, verifica que MySQL esté iniciado y la base exista. No borres migraciones aplicadas ni compartas claves en capturas.

Swagger: `http://localhost:5080/swagger` al ejecutar con `dotnet run --launch-profile http`.

## Endpoints

- `GET, POST /api/personajes`; `GET, PUT, DELETE /api/personajes/{id}`; `GET /api/personajes/ranking?por=poder`; `GET /api/personajes/{id}/eventos`
- `GET, POST /api/cartas`; `GET, PUT, DELETE /api/cartas/{id}`
- `GET, POST /api/planetas`; `GET, PUT, DELETE /api/planetas/{id}`; `GET /api/planetas/actividad`; `GET /api/planetas/{id}/eventos`
- `POST /api/planetas/{id}/simular-invasion`; `GET /api/planetas/{id}/estadisticas`
- `GET, POST /api/eventos`; `GET, PUT /api/eventos/{id}`; `GET /api/eventos/{id}/mvp`; `POST /api/eventos/{id}/simular`; `GET /api/eventos/{id}/resultado`; `GET /api/eventos/{id}/historial`
- `POST /api/usuarios`; `GET /api/usuarios/{id}` (registro público; consulta autenticada)

## Relaciones y simulación

Planeta 1:N Evento; Personaje 1:0..1 Carta; Personaje N:M Evento mediante Participacion; Evento 1:N Simulacion.

Solo se permite simular eventos con exactamente dos facciones disponibles y participantes vivos con carta. En una batalla normal se considera defensora la facción del participante vivo con ID menor; en una invasión se usa la facción defensora indicada en el cuerpo. El defensor recibe **5% de poder por nivel de peligro** del planeta.

Gana el mayor poder final. Un empate se resuelve primero por poder base y, si continúa, por el nombre de facción en orden alfabético. La cantidad de bajas usa una fórmula determinista que combina poder relativo y peligro: `techo(perdedores × [25% + 50% del poder relativo ganador + 2.5% por nivel de peligro])`. Fallecen primero los perdedores de menor poder. Cada simulación guarda sus propios totales, bajas, sobrevivientes y fecha; una nueva ejecución no sobrescribe el historial anterior y excluye a los personajes ya fallecidos. Evento, participaciones y simulación se guardan dentro de una transacción.

## Migraciones

El proyecto incluye seis migraciones (`Inicial`, `AgregarSimulaciones`, `ConvertirSimulacionEnHistorial`, `SincronizarModelo`, `CompletarPropuesta` y `ResultadoDeParticipacion`) y un snapshot sincronizado. En caso de modificar entidades, usa `dotnet ef migrations add NombreDeCambio` para generar una migración adicional. Verifica en MySQL el estado de `__EFMigrationsHistory`.

## Demostración de protección

1. Crear un usuario mediante `POST /api/usuarios`.
2. Consultar en MySQL: `SELECT Id, CorreoBusquedaHash, CorreoCifrado, PasswordHash FROM Usuarios;`. Ninguno de esos campos debe mostrar correo o contraseña en texto plano.
3. Consultar `GET /api/usuarios/{id}` y comprobar que entrega el correo legible y **nunca** la contraseña ni el hash.
4. `CorreoBusquedaHash` es una huella HMAC para prevenir duplicados sin guardar correo claro; `CorreoCifrado` usa AES-GCM.

## Git y entrega

Realiza commits pequeños verificables, agrega `USO_DE_IA.md` con tus cambios reales y al entregar usa `git tag entrega-final` y `git push origin entrega-final`. Comprueba que no haya secretos en commits pasados.

## Estado verificado localmente

Comprobado el 9 de noviembre de 2026 con .NET SDK 10.0.403 y MySQL 8.4.9:

- compilación con 0 errores;
- seis migraciones aplicadas y modelo sin cambios pendientes;
- CRUD de planetas, personajes, cartas y eventos;
- respuestas 409 para planeta/carta duplicados y para intentar revivir un personaje fallecido;
- dos simulaciones consecutivas de un evento con bajas históricas independientes, estado del evento, detalle de planeta y participantes;
- simulación de batalla, bajas reproducibles, MVP e invasión con bono defensivo;
- alta y consulta segura de usuarios, detección de correo duplicado y ausencia de correo/contraseña en texto plano;
- OpenAPI, Swagger y endpoints principales con respuesta HTTP 200.

La advertencia `NU1900` puede aparecer cuando NuGet no logra consultar temporalmente su servicio de vulnerabilidades; no impide compilar ni ejecutar la API. Los datos creados durante las pruebas permanecen únicamente en la base MySQL local.

## Actividad de clase: logs (24 de noviembre)

Se adaptaron el contexto de petición y Serilog del ejemplo BackofficeApi. Cada petición genera `X-Correlation-Id` y un resumen con `cid`, `ip`, `ua`, `huella`, estado HTTP, duración y usuario. Los logs se escriben en consola y en `logs/catalogo-YYYYMMDD.log` con retención de 14 archivos diarios. La carpeta está excluida de Git. La huella es SHA-256 de `ip|ua`, truncada a 12 caracteres; no representa una identidad autenticada.

El login `POST /api/auth/login` recibe `correo` y `contrasena`, verifica el hash y devuelve un JWT con caducidad. `GET /api/auth/yo` devuelve la identidad autenticada. Los controladores del catálogo ahora requieren token. El registro `POST /api/usuarios` continúa siendo público. No se agregaron roles; la actividad comprueba autenticación. El login admite cinco intentos por minuto por IP.

Además de conexión y clave AES, configurar `Jwt:Clave` en Secret Manager con una clave aleatoria de al menos 32 bytes. No reutilizar la clave AES. Swagger permite autorizar con el token recibido del login.

La actividad se puede repetir con `python3 scripts/verificar_logs.py`, definiendo `LOGS_CORREO` y `LOGS_CONTRASENA` en el entorno con un usuario registrado. El script verifica cuatro respuestas (200, 200, 401, 401), correlación, huella y usuario; genera `docs/evidencias-logs/EVIDENCIAS_LOGS.html` y `resultados.json`. No guarda el token ni la contraseña. Abrir el HTML en el navegador para revisar o imprimir a PDF.

Para revisar la base desde MySQL Workbench, abrir `docs/CONSULTAS_WORKBENCH.sql`. Workbench es el cliente gráfico; el servidor MySQL nativo mantiene los datos. Los registros de peticiones se revisan en los archivos de logs.

En este equipo se instaló MySQL 8.4.11 en `~/.local/opt/mysql-8.4.11-macos15-x86_64` y los datos están en `~/.local/var/catalogo-mysql`. El agente `~/Library/LaunchAgents/local.catalogo.mysql.plist` inicia el servidor al ingresar a macOS. La conexión de Workbench se llama **Catálogo Galáctico local**, usa `catalogo_app` y el puerto 3306; su contraseña se guardó en el llavero de macOS. La API usa esa misma conexión mediante Secret Manager. Esta base nativa es nueva; no se trasladaron datos del entorno anterior.

La cuenta de prueba y su contraseña aleatoria se guardaron solamente en `~/.local/var/catalogo-mysql/actividad-logs.json` (archivo privado, fuera del repositorio). Para repetir la evidencia sin escribir credenciales en la terminal:

```bash
python3 - <<'PYTHON'
import json, os, pathlib, subprocess
cred = json.loads((pathlib.Path.home() / '.local/var/catalogo-mysql/actividad-logs.json').read_text())
env = dict(os.environ, LOGS_CORREO=cred['correo'], LOGS_CONTRASENA=cred['contrasena'])
subprocess.run(['python3', 'scripts/verificar_logs.py'], env=env, check=True)
PYTHON
```

La evidencia entregable también está en `docs/evidencias-logs/EVIDENCIAS_LOGS.pdf`. Si se repite la actividad, el script actualiza HTML y JSON; volver a imprimir el HTML para actualizar el PDF.

## Práctica de logs en el proyecto galáctico

La consigna de `Practica de logs.pdf` se demuestra en `docs/practica-logs/PRACTICA_LOGS.pdf`, con diez peticiones reales sobre autenticación, planetas y personajes. Incluye creación y consulta de un planeta, duplicado 409, validación 400, acceso sin token 401, ranking, estadísticas y eliminación del planeta temporal. Cada respuesta se acompaña del log correlacionado. El script `python3 scripts/practica_logs.py` permite repetir la ejecución en este equipo; genera HTML y JSON. La implementación existente ya cubre estas rutas, por lo que esta práctica no requiere nuevos cambios al código de la API.
