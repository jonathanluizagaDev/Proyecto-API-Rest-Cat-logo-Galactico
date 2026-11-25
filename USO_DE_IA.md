# Declaración de uso de IA

Herramienta utilizada: ChatGPT/Codex como apoyo durante el desarrollo y la verificación del proyecto.

## Pedidos principales

- Organizar el trabajo mediante un Kanban.
- Comparar el proyecto Minimal API original con el ejemplo BackofficeApi del docente.
- Adaptar el proyecto a controladores, servicios, DTOs, Entity Framework Core y MySQL.
- Mantener el estilo de escritura y espaciado utilizado en el proyecto de referencia.
- Revisar errores de compilación, migraciones, configuración local y flujo de Git/GitHub.
- Preparar y ejecutar casos de prueba CRUD, simulaciones y protección de datos.

## Cambios revisados y aplicados

- Se reemplazó la estructura de endpoints mínimos por controladores y servicios.
- Se configuraron relaciones entre planetas, eventos, personajes, cartas, participaciones y simulaciones.
- Se cambió la relación Evento-Simulación a un historial 1:N.
- Se corrigió la migración de MySQL que debía retirar temporalmente una clave foránea antes de cambiar su índice.
- Se sincronizó el snapshot de Entity Framework con la metadata `AUTO_INCREMENT` de MySQL.
- Se incorporaron hash de contraseñas, HMAC para búsqueda de correos y cifrado AES-GCM.
- Se actualizaron README, solicitudes HTTP y Kanban con resultados comprobados.
- Se completaron las diferencias finales de la propuesta: estado de evento, detalle con planeta y participantes, criterio de ranking y resultados propios por simulación.
- Se definió una fórmula reproducible donde el peligro del planeta modifica el poder defensor y la cantidad de bajas.
- Se agregó una transacción explícita para guardar de forma atómica la simulación, los fallecidos y el estado del evento.

## Verificaciones realizadas

El 9 de noviembre de 2026 se comprobó localmente:

- .NET SDK 10.0.403 y MySQL 8.4.9;
- compilación con 0 errores;
- seis migraciones aplicadas y modelo sin cambios pendientes;
- creación, consulta, actualización y eliminación mediante la API;
- validación de duplicados y restricciones de relaciones;
- dos batallas consecutivas del mismo evento con historiales de bajas independientes;
- batalla con ganador, desempate definido, bajas dependientes del peligro, resultado y MVP;
- invasión con bono defensivo de 5% por nivel de peligro;
- almacenamiento de correo cifrado, huella HMAC y contraseña hasheada;
- respuesta pública de usuario sin contraseña ni hashes;
- Swagger y OpenAPI disponibles en `http://localhost:5080`.

## Responsabilidad individual

La IA se utilizó como asistente. El estudiante debe comprender el código, revisar los cambios antes de fusionarlos y poder explicar la arquitectura, las relaciones, la simulación, las migraciones y la protección de datos durante la defensa.

## Preparación local del 10 de noviembre de 2026

Se pidió a Codex clonar el repositorio, instalar dependencias y preparar MySQL en este equipo. Se creó una base local aislada, se configuraron la conexión y la clave AES en Secret Manager y se aplicaron las seis migraciones. Durante la instalación, NuGet advirtió sobre `MySqlConnector` 2.4.0; se aceptó actualizarlo a 2.6.1, la versión corregida indicada en el aviso de seguridad. Se verificó la compilación sin advertencias, el acceso a la API y la persistencia del correo cifrado y la contraseña con hash en MySQL.

## Actividad de logs del 24 de noviembre de 2026

Se solicitó adaptar el ejemplo BackofficeApi a la actividad de logs del docente. Codex incorporó Serilog, contexto de petición, correlación, manejo global de excepciones y autenticación JWT usando el correo cifrado existente. Se agregó un script para ejecutar las peticiones reales y generar evidencias sin guardar tokens ni contraseñas. La preparación usa MySQL nativo y MySQL Workbench por indicación del estudiante. Los resultados de ejecución constan en `docs/evidencias-logs/`.

### Evidencias de la práctica galáctica

Se leyó `Practica de logs.pdf` y se preparó un documento específico del Catálogo Galáctico, con diez peticiones HTTP reales verificadas por `scripts/practica_logs.py`. Se crearon evidencias en HTML, JSON y PDF en `docs/practica-logs/`, incluyendo fragmentos de la implementación existente y resultados de las rutas del catálogo. El planeta temporal creado por la prueba fue eliminado mediante la API al finalizar.
