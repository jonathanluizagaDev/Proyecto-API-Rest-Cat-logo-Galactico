-- Abrir en la conexión «Catálogo Galáctico local» de MySQL Workbench.
USE catalogo_galactico;
SELECT VERSION() AS version_mysql, DATABASE() AS base_actual;
SHOW TABLES;
SELECT MigrationId, ProductVersion FROM __EFMigrationsHistory ORDER BY MigrationId;
-- Verificar protección sin mostrar los valores de credenciales.
SELECT Id, Nombre,
       (CorreoCifrado <> '') AS correo_cifrado_guardado,
       (CHAR_LENGTH(CorreoBusquedaHash) = 64) AS huella_correo_guardada,
       (PasswordHash <> '') AS hash_password_guardado
FROM Usuarios;
-- Los logs se guardan en logs/catalogo-YYYYMMDD.log, no en una tabla SQL.
