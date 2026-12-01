# Catálogo Galáctico — EC4 de Tecnologías Web I

API ASP.NET Core .NET 10 con controladores, EF Core y MySQL 8.4. Incluye personajes,
cartas, planetas, eventos y simulaciones; autenticación JWT con roles; perfil propio
o administrador; límites de peticiones, CORS, logs y manejo global de errores.

Este documento describe la versión EC4 actual. El camino principal ejecuta **API y
MySQL dentro de Docker**: no necesitas instalar MySQL Server ni .NET en el sistema
anfitrión. MySQL Workbench, VS Code y Git son opcionales para ese arranque.
Para editar/compilar sin contenedor se incluye una sección de desarrollo con SDK.

## Contenido

1. [Obtener el proyecto en otra computadora](#1-obtener-el-proyecto-en-otra-computadora)
2. [macOS: instalar y arrancar](#2-macos-instalar-y-arrancar)
3. [Windows: instalar y arrancar](#3-windows-instalar-y-arrancar)
4. [MySQL Workbench](#4-mysql-workbench)
5. [Probar login, roles y logs](#5-probar-login-roles-y-logs)
6. [Desarrollo con .NET fuera del contenedor](#6-desarrollo-con-net-fuera-del-contenedor)
7. [Detener, volver a iniciar y resolver errores](#7-detener-volver-a-iniciar-y-resolver-errores)
8. [Endpoints y reglas del dominio](#8-endpoints-y-reglas-del-dominio)
9. [Docker Hub y Render](#9-docker-hub-y-render)


## 1. Obtener el proyecto en otra computadora

Con Git instalado, clona este repositorio. macOS (Terminal):

```bash
git clone https://github.com/jonathanluizagaDev/Proyecto-API-Rest-Cat-logo-Galactico.git "$HOME/Downloads/catalogo-ec4"
cd "$HOME/Downloads/catalogo-ec4"
```

Windows (PowerShell):

```powershell
git clone https://github.com/jonathanluizagaDev/Proyecto-API-Rest-Cat-logo-Galactico.git "$HOME\Downloads\catalogo-ec4"
Set-Location "$HOME\Downloads\catalogo-ec4"
```

Si prefieres descargar, GitHub → Code → Download ZIP. Extrae su contenido en
`catalogo-ec4`, dentro de Downloads. Comprueba que estás en la carpeta que contiene
`CatalogoGalacticoWebApi.csproj`, `Program.cs`, `docker-compose.yml` y `scripts`.
No ejecutes los comandos desde dentro del ZIP ni desde una carpeta superior.
Los commits se conservan al clonar con Git; Download ZIP contiene solo archivos.

**Instalación nueva:** no se incluye `.env` ni datos de MySQL; generarás claves,
base y administrador nuevos. Los registros del equipo original no están incluidos en el
repositorio. Si trasladas una base con datos cifrados, necesitas un respaldo de esa base
Y su clave AES original; no regeneres sus claves con estos pasos.

## 2. macOS: instalar y arrancar

### 2.1. Instalar Docker Desktop

Descarga [Docker Desktop para Mac](https://docs.docker.com/desktop/setup/install/mac-install/).
En Apple Silicon (M1/M2/M3 y posteriores), elige Apple chip; en Mac Intel, Intel chip.
Puedes comprobar la arquitectura con:

```bash
uname -m
```

`arm64` corresponde a Apple Silicon; `x86_64`, a Intel. Abre el instalador `.dmg`,
copia Docker a Aplicaciones e inícialo. Acepta los permisos de instalación que
solicite y espera a que el motor indique que está funcionando.

```bash
open -a Docker
docker --version
docker compose version
docker info
```

`docker info` debe mostrar información del servidor, sin error de conexión.
Docker Desktop debe permanecer abierto mientras uses la API.

### 2.2. Entrar en la carpeta

Terminal de macOS o terminal integrada de VS Code, usando zsh o bash:

```bash
cd "$HOME/Downloads/catalogo-ec4"
ls CatalogoGalacticoWebApi.csproj docker-compose.yml
```

Si extrajiste el ZIP en otro lugar, cambia únicamente la ruta del `cd`.
Si tienes el comando `code` instalado, puedes abrir el proyecto con `code .`.

### 2.3. Crear secretos de una instalación nueva

```bash
bash scripts/crear_env_macos.sh
```

El script usa OpenSSL para crear contraseñas y claves aleatorias en `.env`, con
permisos 600. Crea el correo inicial `admin@ec4.local`. **Si `.env` ya existe,
lo conserva**: puedes volver a ejecutar el script sin reemplazarlo.
Para consultar la contraseña inicial en privado:

```bash
open -a TextEdit .env
```

El valor de `ADMIN_PASSWORD` es la contraseña del administrador de la API.
`MYSQL_PASSWORD` es otra contraseña: corresponde a MySQL/Workbench. No son iguales.
Cierra el archivo antes de tomar capturas o compartir pantalla. No edites claves
después de haber creado datos cifrados. `.env.example` solo es una plantilla vacía;
el script genera los valores necesarios para no pegarlos manualmente.

### 2.4. Construir e iniciar API y MySQL

```bash
docker compose up -d --build
docker compose ps
docker compose logs --tail 40 api
curl -i http://localhost:8080/health
open http://localhost:8080/health
```

La primera construcción descarga imágenes y paquetes; puede tardar varios minutos.
Repite `docker compose ps` hasta ver `healthy` en `db` y `api`. La consulta debe
responder **HTTP 200** y **Healthy**. No es necesario ejecutar migraciones a mano:
Compose configura `Database__AplicarMigraciones=true` y espera a que MySQL responda.
Solo si Usuarios está vacía crea el administrador con las variables de `.env`.

La API escucha en `http://localhost:8080`. En esta modalidad usa Production:
**Swagger no está habilitado**. La ruta `/` puede responder 404; usa `/health`.

### 2.5. Pruebas automatizadas opcionales

Instala [Python 3](https://www.python.org/downloads/macos/) si no está disponible.
El script usa únicamente la biblioteca estándar; no necesitas paquetes pip.

```bash
python3 --version
python3 scripts/verificar_ec4.py
```

El resultado esperado es `25 casos correctos`. El script usa las credenciales de
`.env`, crea dos usuarios de prueba y verifica roles, propiedad, 401, 403, CORS,
429 y persistencia. No guarda contraseñas ni JWT en las evidencias. Espera **al
menos un minuto sin hacer login** antes de ejecutarlo, y otro minuto entre
repeticiones: usa por completo la ventana de cinco intentos de login por IP.

## 3. Windows: instalar y arrancar

### 3.1. Preparar WSL 2 y Docker Desktop

Usa Windows compatible con los [requisitos actuales de Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/).
Abre PowerShell **como administrador** solo para preparar WSL si aún no está instalado:

```powershell
wsl --install
```

Reinicia cuando Windows lo solicite y termina la configuración inicial de WSL.
Después comprueba:

```powershell
wsl --update
wsl --status
wsl --list --verbose
```

Instala [Docker Desktop para Windows](https://docs.docker.com/desktop/setup/install/windows-install/),
activa el backend WSL 2 y usa contenedores **Linux**, no Windows containers.
Abre Docker Desktop y espera a que el motor arranque. Para el resto de los pasos
puedes usar PowerShell normal, sin permisos de administrador.

```powershell
docker --version
docker compose version
docker info
```

Si `docker` no se reconoce después de instalar, cierra y vuelve a abrir PowerShell.

### 3.2. Entrar en la carpeta

Usa **PowerShell**, no CMD ni Git Bash, para los bloques de esta sección:

```powershell
Set-Location "$HOME\Downloads\catalogo-ec4"
Get-Item .\CatalogoGalacticoWebApi.csproj, .\docker-compose.yml
```

Si elegiste otra ubicación al extraer, cambia la ruta de `Set-Location`.

### 3.3. Crear secretos de una instalación nueva

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\crear_env_windows.ps1
notepad.exe .env
```

La excepción de ejecución aplica solo a ese proceso y al script local revisable;
no cambia permanentemente la política del equipo. Si tu organización bloquea
scripts mediante una política administrada, respeta esa política y consulta a su
administrador. El script funciona con Windows PowerShell 5.1 y PowerShell 7,
genera las claves con el generador criptográfico de .NET y escribe UTF-8 sin BOM.
Si `.env` existe, sale sin cambiarlo.

En Bloc de notas puedes consultar `ADMIN_PASSWORD` para el login de la API y
`MYSQL_PASSWORD` para Workbench. No copies esos valores al informe ni al repositorio.
El administrador de una base nueva será `admin@ec4.local`.

### 3.4. Construir e iniciar API y MySQL

```powershell
docker compose up -d --build
docker compose ps
docker compose logs --tail 40 api
curl.exe -i http://localhost:8080/health
Start-Process "http://localhost:8080/health"
```

Se usa `curl.exe` porque Windows PowerShell puede interpretar `curl` como alias
de otro comando. Espera `healthy` en ambos servicios y **200 Healthy**. Compose
aplica las migraciones y crea el administrador solo en la base nueva vacía.
No necesitas instalar MySQL Server ni el SDK .NET para este camino.
Swagger está deshabilitado en Production; `/` puede dar 404.

### 3.5. Pruebas automatizadas opcionales

Instala [Python 3 para Windows](https://www.python.org/downloads/windows/).
Comprueba el lanzador e inicia las pruebas:

```powershell
py -3 --version
py -3 scripts/verificar_ec4.py
```

Si tu instalación no incluye `py` pero sí `python`, usa `python --version` y
`python scripts/verificar_ec4.py`. Se esperan `25 casos correctos`.
Espera al menos un minuto sin login antes de ejecutar y entre repeticiones.
Las mismas consideraciones sobre usuarios de prueba y evidencias de macOS aplican.

## 4. MySQL Workbench

Opcional en ambos sistemas. Instálalo desde [MySQL Workbench](https://dev.mysql.com/downloads/workbench/)
y crea una conexión **Standard TCP/IP** con:

| Campo | Valor |
|---|---|
| Connection name | Catálogo EC4 Docker |
| Hostname | 127.0.0.1 |
| Port | 3308 |
| Username | catalogo |
| Password | Valor de MYSQL_PASSWORD en el .env de ESTE equipo |
| Default Schema | catalogo_ec4 |

Pulsa Test Connection y luego abre la conexión. En Schemas, actualiza y selecciona
`catalogo_ec4`. La contraseña no es la del administrador de la API ni la de otro equipo.
Nunca debe apuntar al puerto 3306 de un servidor nativo por confusión.

```sql
USE catalogo_ec4;
SHOW TABLES;
SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId;
SELECT Id, Nombre, Rol FROM Usuarios;
SELECT Id, CorreoBusquedaHash, CorreoCifrado, PasswordHash FROM Usuarios;
```

La última consulta permite comprobar la protección de los datos; no incluyas
campos cifrados ni hashes completos en capturas públicas. La versión actual incluye
**siete migraciones**, incluida `RolesEC4`. Las migraciones se ejecutan dentro de la API.
Workbench es solo el cliente; los datos están en el volumen MySQL de Docker.

También puedes entrar al cliente MySQL del contenedor, en ambos sistemas:

```sh
docker compose exec db mysql -u catalogo -p catalogo_ec4
```

Introduce `MYSQL_PASSWORD` cuando aparezca el prompt. Escribe `exit;` para salir.

## 5. Probar login, roles y logs

Para una demostración completa sin preparar peticiones a mano, usa
`scripts/verificar_ec4.py` como se indicó para cada sistema. Para pruebas manuales
con Postman, usa este orden (la URL local es `http://localhost:8080`):

1. `POST /api/auth/login`, Body → raw → JSON. Correo y contraseña: `ADMIN_CORREO`
   y `ADMIN_PASSWORD` de `.env`. Cuerpo con claves `correo` y `contrasena`.
2. Copia el `token` recibido únicamente a Authorization → Bearer Token de Postman.
   No publiques ni guardes ese token en el repositorio.
3. `GET /api/usuarios/administracion` con ese token devuelve 200.
4. `POST /api/usuarios` sin token permite registrar un Usuario; cuerpo con
   `nombre`, `correo` y `contrasena` (mínimo 8 caracteres). Conserva su ID.
5. Inicia sesión con esa cuenta y usa su token. La misma ruta administrativa
   devuelve 403. `GET /api/usuarios/{id}` solo permite dueño o administrador.
6. Sin token, una ruta protegida responde 401. Token inválido o expirado: 401.
7. En la respuesta 403, copia `X-Correlation-Id` y busca ese valor en el log.

Comandos de log en macOS:

```bash
docker compose logs --tail 100 api
docker compose logs api | rg 'respondió 403'
```

`rg` es opcional; si no lo tienes:

```bash
docker compose logs api | grep 'respondió 403'
```

Comandos de log en Windows PowerShell:

```powershell
docker compose logs --tail 100 api
docker compose logs api | Select-String 'respondió 403'
```

Para seguir nuevas peticiones en cualquiera de los dos sistemas:

```sh
docker compose logs -f api
```

Ctrl+C deja de mostrar logs; no detiene los contenedores. Cada 403 debe tener WRN,
ruta, usuario y cid. El origen CORS inicial es `http://localhost:5173` y puede
cambiarse con `CORS_ORIGEN` en `.env`, seguido de `docker compose up -d api`.
CORS no reemplaza la autorización y Postman no aplica sus restricciones.
Límites: login 5/min/IP, general 60/min/IP; `/health` está exento.

Pruebas adicionales, solo en esta base local de demostración:

```bash
# macOS: esperar al menos un minuto entre scripts
python3 scripts/verificar_limites_ec4.py
python3 scripts/verificar_error_ec4.py
```

```powershell
# Windows: esperar al menos un minuto entre scripts
py -3 scripts/verificar_limites_ec4.py
py -3 scripts/verificar_error_ec4.py
```

El script de errores detiene y reinicia el servicio db de este Compose para provocar
un 500 sin stack y validar la correlación. No ejecutarlo en una base compartida o de
producción. Ejecútalo desde la raíz del proyecto. Las evidencias se generan en `docs/ec4/` al ejecutar las pruebas.
Los scripts antiguos `verificar_logs.py` y `practica_logs.py` documentan actividades
anteriores: no sustituyen las pruebas EC4 ni garantizan que sus supuestos de rol
coincidan con la versión actual.

## 6. Desarrollo con .NET fuera del contenedor

Opcional: permite usar Swagger y modificar código con el SDK local, mientras MySQL
sigue en Docker. Instala **SDK .NET 10**, no solo el runtime:
[macOS](https://learn.microsoft.com/en-us/dotnet/core/install/macos) o
[Windows](https://learn.microsoft.com/en-us/dotnet/core/install/windows).
Conserva el mismo `.env` generado anteriormente. No necesitas MySQL nativo ni
`dotnet-ef` para arrancar: el inicio opt-in aplica las migraciones existentes.

### 6.1. macOS — Terminal

Desde la raíz del proyecto:

```bash
dotnet --list-sdks
docker compose stop api
docker compose up -d db
dotnet restore
dotnet build
EC4_DB_PASSWORD=$(sed -n 's/^MYSQL_PASSWORD=//p' .env)
EC4_JWT=$(sed -n 's/^JWT_CLAVE=//p' .env)
EC4_AES=$(sed -n 's/^CIFRADO_CLAVE=//p' .env)
EC4_ADMIN_CORREO=$(sed -n 's/^ADMIN_CORREO=//p' .env)
EC4_ADMIN_PASSWORD=$(sed -n 's/^ADMIN_PASSWORD=//p' .env)
env ASPNETCORE_ENVIRONMENT=Development \
  ConnectionStrings__DefaultConnection="Server=127.0.0.1;Port=3308;Database=catalogo_ec4;User=catalogo;Password=$EC4_DB_PASSWORD" \
  Jwt__Clave="$EC4_JWT" Cifrado__Clave="$EC4_AES" \
  Admin__Correo="$EC4_ADMIN_CORREO" Admin__Password="$EC4_ADMIN_PASSWORD" \
  Database__AplicarMigraciones=true \
  dotnet run --no-launch-profile --urls http://localhost:5080
```

En otra terminal o navegador, abre `http://localhost:5080/swagger` y
`http://localhost:5080/health`. Espera que db esté healthy antes de iniciar .NET.
No ejecutes pruebas con host 8080 contra esta ejecución: los scripts EC4 están
preparados para Compose en 8080. Para volver a Compose, Ctrl+C y:

```bash
docker compose up -d api
unset EC4_DB_PASSWORD EC4_JWT EC4_AES EC4_ADMIN_CORREO EC4_ADMIN_PASSWORD
```

### 6.2. Windows — PowerShell

Desde la raíz del proyecto y en una terminal dedicada a esta ejecución:

```powershell
dotnet --list-sdks
docker compose stop api
docker compose up -d db
dotnet restore
dotnet build
$ec4Config = @{}
Get-Content .env | ForEach-Object {
    if ($_ -match '^[A-Z_]+=') {
        $pair = $_ -split '=', 2
        $ec4Config[$pair[0]] = $pair[1]
    }
}
$env:ASPNETCORE_ENVIRONMENT = 'Development'
$env:ConnectionStrings__DefaultConnection = "Server=127.0.0.1;Port=3308;Database=catalogo_ec4;User=catalogo;Password=$($ec4Config['MYSQL_PASSWORD'])"
$env:Jwt__Clave = $ec4Config['JWT_CLAVE']
$env:Cifrado__Clave = $ec4Config['CIFRADO_CLAVE']
$env:Admin__Correo = $ec4Config['ADMIN_CORREO']
$env:Admin__Password = $ec4Config['ADMIN_PASSWORD']
$env:Database__AplicarMigraciones = 'true'
dotnet run --no-launch-profile --urls http://localhost:5080
```

Abre `http://localhost:5080/swagger`. Espera que db esté healthy antes de iniciar.
Al terminar, Ctrl+C, cierra esa terminal para descartar sus variables privadas y
en una terminal nueva vuelve a ejecutar `docker compose up -d api`.

Para crear migraciones futuras, instala la herramienta correspondiente a EF Core 9:

```sh
dotnet tool install --global dotnet-ef --version 9.0.0
```

Si ya existe, usa `dotnet tool update --global dotnet-ef --version 9.0.0`.
No agregues ni borres migraciones solo para iniciar el proyecto.

## 7. Detener, volver a iniciar y resolver errores

Comandos válidos en macOS y PowerShell:

```sh
# Detener sin borrar contenedores ni volúmenes
docker compose stop
# Volver a iniciar
docker compose up -d
# Reconstruir después de cambiar código
docker compose up -d --build
# Recrear y conservar los volúmenes
docker compose up -d --force-recreate
```

`docker compose down` elimina contenedores/red, conserva los volúmenes nombrados.
**No uses `docker compose down -v`**: elimina la base y los logs persistidos.
Cambiar `MYSQL_PASSWORD` en `.env` no cambia una contraseña ya inicializada en MySQL.
Cambiar `ADMIN_PASSWORD` tampoco modifica el hash de un administrador ya existente.
Restituye la configuración original o realiza un procedimiento controlado de cambio;
no borres volúmenes ni regeneres AES para resolver un error de acceso.

| Síntoma | Revisión |
|---|---|
| Cannot connect to Docker daemon | Abrir Docker Desktop y esperar a que el motor arranque. |
| Configura .env / variable vacía | Ejecutar el generador de tu sistema desde esta copia del proyecto. |
| Puerto 8080 ocupado | Revisar qué aplicación lo usa. Puedes cambiar solo el lado izquierdo de `8080:8080` en Compose y adaptar las URLs; los scripts EC4 usan 8080 fijo. |
| Puerto 3308 ocupado | Cambiar solo `127.0.0.1:3308:3306`, por ejemplo a `127.0.0.1:3309:3306`, y adaptar Workbench/ejecución nativa. |
| API se reinicia | Consultar `docker compose logs --tail 80 api` y `docker compose logs --tail 80 db`. |
| Login 429 | Esperar un minuto completo sin nuevos intentos; no reiniciar ni desactivar los controles. |
| Login 401 | Usar credenciales de API, no las de MySQL; verificar que pertenecen a esa base. |
| Admin no se crea | Solo se crea si Usuarios está vacía; no eleva usuarios existentes. |
| Error AES-GCM al leer un correo | Comprobar que CIFRADO_CLAVE corresponda a los datos existentes. |
| Swagger 404 en 8080 | Es Production; usar la ejecución de desarrollo en 5080. |
| / devuelve 404 | No hay página de inicio; comprobar /health. |
| Workbench no conecta | db debe estar healthy, host 127.0.0.1, puerto 3308, usuario catalogo y MYSQL_PASSWORD de este equipo. |

## 8. Endpoints y reglas del dominio

Todos los controladores heredan `[Authorize]`. Registro y login son anónimos de
forma explícita. Las escrituras del catálogo requieren Administrador.

| Recurso | Rutas principales | Permiso |
|---|---|---|
| Autenticación | POST /api/auth/login; GET /api/auth/yo | Login anónimo; yo autenticado |
| Usuarios | POST /api/usuarios | Registro anónimo, rol básico fijo |
| Perfil | GET, PUT /api/usuarios/{id} | Dueño o Administrador |
| Administración | GET /api/usuarios/administracion | Administrador |
| Personajes | GET/POST /api/personajes; GET/PUT/DELETE /api/personajes/{id}; ranking; {id}/eventos | Lectura autenticada, escritura administrativa |
| Cartas | GET/POST /api/cartas; GET/PUT/DELETE /api/cartas/{id} | Lectura autenticada, escritura administrativa |
| Planetas | GET/POST /api/planetas; GET/PUT/DELETE /api/planetas/{id}; actividad; {id}/eventos; {id}/estadisticas; POST {id}/simular-invasion | Lectura autenticada, escritura/simulación administrativa |
| Eventos | GET/POST /api/eventos; GET/PUT /api/eventos/{id}; {id}/mvp; POST {id}/simular; {id}/resultado; {id}/historial | Lectura autenticada, escritura/simulación administrativa |

El perfil de usuario es el recurso con dueño. Los eventos son compartidos entre
usuarios autenticados; no tienen un propietario privado en esta entrega.
Planeta 1:N Evento; Personaje 1:0..1 Carta; Personaje N:M Evento mediante Participación;
Evento 1:N Simulación. Las simulaciones usan dos facciones, participantes vivos con
carta, bono defensor de 5% por nivel de peligro, desempate determinista e historial
independiente. Una transacción guarda resultados, bajas y estado del evento.
## 9. Docker Hub, Render y MySQL en Railway

Imagen pública: `docker.io/luizagajonathan/catalogo-galactico:ec4`.
API: https://catalogo-galactico-jonathan.onrender.com
Salud: https://catalogo-galactico-jonathan.onrender.com/health
MySQL 8.4.13: Railway, base `catalogo_ec4`, volumen persistente.
Render continúa en Free. Railway usa el crédito Trial; no se activó un plan pagado.
El Trial tiene duración/crédito limitados: comprobar Usage antes de la defensa.

Se copió la estructura y los datos locales mediante un respaldo privado: siete
usuarios y siete migraciones; conteos de todas las tablas iguales al origen al
momento de copiar. El respaldo y las credenciales están fuera del repositorio.
La copia local de Docker no se borró y no se sincroniza automáticamente con Railway.

Render se conecta al endpoint TCP público de Railway con `SslMode=Required`.
Se creó `catalogo_api` con SELECT, INSERT, UPDATE y DELETE sobre esa base y
REQUIRE SSL; la API no usa root. Se verificó cifrado TLS de la conexión.
Se conservó en Render la clave AES/HMAC correspondiente a los datos copiados;
una clave diferente impediría el login por huella y la lectura de correos.

Pruebas reales desde Render: /health 200, login Usuario/Admin, consulta de perfil
con correo descifrado, perfil ajeno 403, ruta administrativa 403/200, creación de
planeta 201, consulta 200, comprobación directa de persistencia en MySQL remoto
y eliminación del planeta temporal 204. Evidencias privadas de entrega:
`docs/ec4/render-railway-integracion.json` y `docs/ec4/railway-migracion.json`.
No contienen contraseñas ni tokens. No se publica el respaldo SQL.

La raíz / puede dar 404: no es una página web; usar /health o los endpoints.
Swagger sigue disponible en Development local (5080), no en Production de Render.
Para llamar desde un navegador en otro origen debe configurarse CORS para ese
origen. Tokens locales y de Render pueden tener firmas distintas: iniciar sesión
contra el mismo servidor que se va a probar.

Para publicar una versión nueva desde una cuenta autorizada de Docker Hub:

```sh
docker login
docker build --platform linux/amd64 -t luizagajonathan/catalogo-galactico:ec4 .
docker push luizagajonathan/catalogo-galactico:ec4
```

Esos comandos publican en la cuenta del autor: otra persona debe usar su propia
cuenta para sus publicaciones. No se necesitan para ejecutar localmente este repositorio.
En Render, Existing Image debe apuntar a esa imagen pública; configurar Free y
Health Check Path `/health`. Cambiar la etiqueta en Docker Hub no sustituye la
verificación de un nuevo despliegue desde el panel de Render.

| Variable Render | Configuración usada |
|---|---|
| PORT | 8080 |
| ASPNETCORE_HTTP_PORTS | 8080 |
| ASPNETCORE_ENVIRONMENT | Production |
| Jwt__Emisor | CatalogoGalacticoWebApi |
| Jwt__Audiencia | CatalogoGalacticoClientes |
| Jwt__Clave | Secreto privado distinto del local, mínimo 32 bytes UTF-8 |
| Cifrado__Clave | Clave original de los datos copiados, 32 bytes en Base64 |
| Cors__Origenes__0 | http://localhost:5173 |
| Database__AplicarMigraciones | false |
| ConnectionStrings__DefaultConnection | Server=HOST_PUBLICO_RAILWAY;Port=PUERTO_TCP;Database=catalogo_ec4;User=catalogo_api;Password=SECRETO_PRIVADO;SslMode=Required |

La cadena de la tabla es una plantilla sin secretos; Render tiene los valores reales.
`Database__AplicarMigraciones=false` porque el respaldo ya incluye el esquema y
las migraciones. La cuenta de aplicación no tiene permisos para alterar tablas.
Para futuras migraciones utilizar una cuenta administrativa controlada.
`.env.render` conserva la configuración privada y está ignorado en Git.

En otra computadora, los pasos de Docker anteriores siguen creando una base local
independiente. No copiar secretos de Railway al código para ejecutar localmente.
Los archivos locales del contenedor Render Free no son persistentes; consultar
sus logs de consola en el panel. MySQL Railway sí usa un volumen persistente.
El crédito de Railway es limitado y no equivale a alojamiento gratuito permanente.

No se dejaron endpoints de diagnóstico o de errores de prueba en producción.

## Alcance de verificación de estas instrucciones

El arranque con Docker, las pruebas HTTP y la persistencia se verificaron en macOS.
El generador de .env para macOS se comprobó además en una carpeta temporal nueva:
claves válidas, permisos 600 y conservación de un .env preexistente; Compose aceptó
esa configuración. Los comandos de Windows y el generador PowerShell se prepararon
para Windows PowerShell 5.1/PowerShell 7, pero no se ejecutaron en un equipo Windows
durante esta sesión. No se afirma una prueba nativa de Windows que no se realizó.
