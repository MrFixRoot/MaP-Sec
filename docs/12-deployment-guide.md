# 12 — MaP-Sec: Deployment Guide & Operations Manual

| Atributo | Valor |
|---|---|
| Identificador | MAP-SEC-DGM-001 |
| Versión documental | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta de despliegue; no ejecutada |
| Producto objetivo | MaP-Sec 1.0.0 |
| Ruta | `docs/12-deployment-guide.md` |
| Anexo | `docs/operations/deployment-checklist.md` |
| Dependencias | Documentos 04, 05, 08, 09, 10, 11 y 03.1 |

## 1. Alcance y responsabilidades

Instalación self-hosted sobre Linux con Docker Compose, monolito modular FastAPI/BFF, React estático, Keycloak, PostgreSQL/RLS, worker durable, ClamAV y archivos privados. Un servidor inicialmente, no alta disponibilidad. El operador conserva control de datos, claves, DNS y respaldo. Esta guía describe el contrato operativo previsto y ejemplos de configuración, no un instalador ejecutable. Todavía no existen imágenes de MaP-Sec, CLI, migraciones o un contrato de configuración aprobado; no ejecutar los ejemplos como si fueran una instalación completa. Revisar versión soportada y digest de cada imagen al construir release; ninguna etiqueta latest. Evitar copiar credenciales entre entornos.

Perfiles: desarrollo local y CI con datos sintéticos; staging aislado de producción y con mismo digest candidato; piloto autorizado con controles completos e instrumento revisado; producción solo tras gates 09 y 10, validación metodológica y autorización operativa. Air-gap requiere proceso de importación y verificación de imágenes, firmas ClamAV, CA y correo/identidad local; no se considera soportado sin pruebas. No usar datos reales en GitHub, CI o desarrollo.

## 2. Arquitectura física

```mermaid
flowchart TD
    U[Usuarios] -->|HTTPS 443| G[Gateway Nginx + React]
    O[Operador VPN/SSH] --> H[Host Linux]
    G -->|API| A[FastAPI BFF]
    G -->|OIDC| I[Keycloak]
    A --> D[(PostgreSQL: mapsec)]
    I --> K[(PostgreSQL: keycloak)]
    A --> Q[(Quarantine)]
    A -->|lectura autorizada| S[(Private files)]
    W[Worker] --> D
    W --> Q
    W --> S
    W --> C[ClamAV]
    D --> B[Coordinated backup]
    K --> B
    Q --> B
    S --> B
    B --> E[Encrypted external backup]
```

D y K pueden ser bases separadas de un mismo proceso PostgreSQL inicialmente. Roles y credenciales separados; revocar CONNECT de PUBLIC y privilegios por defecto según matriz. RLS en tablas tenant de MaP-Sec, no en tablas internas Keycloak. Servicio `migrate` puntual, con rol separado. No montar Docker socket en contenedores. Render PDF aislado sin red arbitraria y sin acceso a secretos o archivos no autorizados, aunque el worker orqueste el job. Los permisos en almacenamiento y el aislamiento de contenedores no sustituyen autorización por recurso.

## 3. Dimensionamiento inicial

| Perfil | vCPU | RAM | SSD local |
|---|---:|---:|---:|
| Desarrollo sintético | 4 | 8 GB | 50 GB |
| Piloto (referencia SAD) | 4 | 16 GB | 100 GB inicial, ampliar según cuota |
| Producción inicial propuesta | 8 | 32 GB | 250 GB o superior según datos |

Linux Ubuntu Server LTS o Debian estable con soporte vigente y arquitectura x86-64 inicialmente; no se impone proveedor. Verificar soporte de versiones y disponibilidad de imágenes en matriz release. En 16 GB: ClamAV 4 GB, Keycloak 3 GB, PostgreSQL 2 GB, API+worker 2 GB, Nginx 0.5 GB, host/cache/reserva 4.5 GB como presupuesto, no límites probados. ClamAV necesita memoria adicional durante actualización. Ajustar JVM, pool SQLAlchemy y conexiones de Keycloak de acuerdo con memoria y límites DB; comenzar con 1–2 procesos API y concurrencia baja del worker, validar antes de ampliar. Evitar sobreasignación y OOM; medir tiempos y saturación.

Evidencias estimadas GiB = organizaciones × evaluaciones conservadas × 106 × archivos promedio × MiB promedio / 1024. Ejemplo 10×10×106×2×2/1024 = 41.40625 GiB. Con 30 GiB base ilustrativa y 10 GiB de informes, /0.8 = 101.76 GiB para dejar 20% libre. Recomendar 150 GB SSD o más para ese perfil; dimensionar aparte retención de backup, WAL, temporales y picos. Con cuotas máximas de 10 organizaciones: 50 GiB evidencia + 10 GiB informes, más base y margen. Mantener alerta al 75% y crítica al 85%; bloquear nuevas cargas de forma controlada antes de agotar espacio. Un SSD cifrado no reemplaza backup.

## 4. Redes, DNS, firewall y TLS

| Red Compose propuesta | Servicios | Política |
|---|---|---|
| edge | gateway | Solo puertos publicados necesarios |
| app | gateway, api | Interna |
| identity | gateway, identity | Interna |
| app_data | api, worker, migrate, postgres | Interna |
| identity_data | identity, postgres | Interna |
| scan | worker, scanner | Interna |

Red de gestión VPN o ACL del perímetro para SSH y administración Keycloak. Egress separado/controlado para actualización de firmas, SMTP, DNS, NTP y backup; `internal: true` no debe impedir esas funciones y una red con salida por sí sola no es una allowlist. Control mediante firewall/proxy de egreso y pruebas. El gateway no pertenece a redes de datos. El scanner no tiene montaje de almacenamiento: worker transmite bytes con límite INSTREAM. PostgreSQL y ClamAV no publican puertos. Docker puede desviar paquetes antes de UFW; validar reglas del backend de firewall utilizado (por ejemplo DOCKER-USER en iptables cuando corresponda), firewall perimetral y escaneo autorizado externo IPv4/IPv6. No deshabilitar la gestión de reglas Docker sin reemplazo seguro. Mantener acceso de recuperación antes de cambios SSH/firewall.

| Puerto TCP | Uso | Acceso |
|---|---|---|
| 22 | SSH | VPN/ACL administrativa |
| 80 | HTTP a HTTPS o ACME | Opcional, gateway |
| 443 | HTTPS | Usuarios autorizados, gateway |
| 8000 | API | Solo red app |
| 8080 | Keycloak tras terminación TLS | Solo red identity |
| 9000 | Keycloak health/metrics | Operación privada, nunca proxy público |
| 5432 | DB | Redes de datos |
| 3310 | ClamAV | Red scan |

Dominios de ejemplo: `map-sec.example.org` (SPA/API), `identity.example.org` (OIDC), `identity-admin.example.org` (consola/REST administrativa mediante VPN/ACL). Crear registros DNS y certs válidos de CA pública o interna confiable por navegadores y contenedores. El issuer permanece `https://identity.example.org/realms/mapsec`; para llamadas BFF server-to-server, configurar DNS interno o resolución por alias del gateway y acceso TLS al mismo hostname. Nunca desactivar verificación TLS ni cambiar issuer por URL HTTP interna. Asegurar que el gateway pueda resolver destinos tras recrear contenedores (reload o resolución dinámica soportada). Administración: hostname-admin no bloquea por sí solo la API admin; limitar rutas públicas a recursos/realms/mapsec y discovery requerido, denegar /admin y realm master en host público, permitir consola/REST en host administrativo y controlar también acceso al hostname administrativo. Probar login, MFA, logout, recuperación, acciones por correo y WebAuthn. Si existe LB anterior, confiar headers solo desde IPs verificadas y sobrescribir headers externos en el límite de confianza.

TLS >=1.2, preferir 1.3. Renovación automática ACME o proceso CA interna; alertar 30/14/7 días antes del vencimiento; recargar Nginx tras validar `nginx -t`. HSTS solo tras comprobar HTTPS y política de dominio; no habilitar includeSubDomains/preload sin validar todos los subdominios. TLS interno adicional cuando el riesgo o red entre hosts lo requiera. Host desconocido se rechaza, no se sirve aplicación por defecto. CSP validada con frontend y flujos OIDC; no aplicar ciegamente la CSP de la SPA a Keycloak.

## 5. Preparación del servidor

1. Instalar Linux soportado desde medios verificados; aplicar parches y habilitar NTP/UTC; crear cuenta nominal con sudo según función; SSH por claves y acceso de recuperación.
2. Cifrar disco/volumen persistente y proteger claves; reservar espacio para DB, storage y temporales; revisar permisos y montaje persistente al reiniciar.
3. Instalar Docker Engine y plugin Compose desde repositorio oficial según distro; fijar versiones aprobadas. Docker group equivale a acceso altamente privilegiado; no conceder a usuarios ordinarios.
4. Verificar herramientas con `docker version`, `docker compose version`, `df -h`, `timedatectl status`. Preparar DNS, TLS, SMTP autorizado y backup externo con credenciales propias.
5. Separar cuentas de despliegue, migración y respaldo. No usar contraseñas predeterminadas. No instalar software mediante scripts remotos sin revisión.

## 6. Layout de archivos

```text
/opt/mapsec/                       # configuración y release, acceso operador
  compose.yaml
  .env                             # no secretos; permisos restrictivos
  infrastructure/nginx/
  infrastructure/keycloak/
  infrastructure/postgresql/
  infrastructure/backup/
/etc/mapsec/secrets/               # secretos por servicio, fuera del repo
/etc/mapsec/tls/                   # certificados y claves privadas
/srv/mapsec/data/                  # volumen cifrado
  postgres/
  quarantine/
  evidence/
  reports/
  clamav/
  tmp/
```

El directorio Nginx público contiene solo React compilado. No crear alias hacia `/srv/mapsec/data/`. Usar volúmenes nombrados o bind mounts dedicados y verificar UID/GID del proceso real, permisos, SELinux/AppArmor y que el host cifrado esté montado. Para PG y ClamAV, validar ruta de datos exacta según major/image elegida. Los secretos de archivo Compose se montan bajo `/run/secrets/`; no están cifrados automáticamente en host y los atributos uid/gid/mode no se aplican a todos los casos de bind mount. Asegurar lectura por UID específico sin hacerlos legibles globalmente.

## 7. Contrato de configuración propuesto

Ejemplo `.env` sin valores secretos. Los nombres `APP_*`, `OIDC_*` y `*_FILE` del backend son contrato candidato por implementar, no opciones nativas universales. No publicar una instancia si faltan variables obligatorias.

```dotenv
APP_ENV=production
APP_PUBLIC_URL=https://map-sec.example.org
API_BASE_PATH=/api/v1
DATABASE_HOST=postgres
DATABASE_PORT=5432
DATABASE_NAME=mapsec
DATABASE_USER=mapsec_api
DATABASE_PASSWORD_FILE=/run/secrets/db_api_password
OIDC_ISSUER=https://identity.example.org/realms/mapsec
OIDC_CLIENT_ID=mapsec-bff
OIDC_CLIENT_SECRET_FILE=/run/secrets/oidc_client_secret
ENCRYPTION_KEY_FILE=/run/secrets/app_encryption_key
STORAGE_ROOT=/data
SCANNER_HOST=scanner
SCANNER_PORT=3310
EVIDENCE_MAX_BYTES=26214400
SCAN_TIMEOUT_SECONDS=120
```

Secretos independientes: bootstrap DB, rol migración, API, worker, Keycloak DB, cliente OIDC, claves AEAD con versión, TLS, SMTP, backup. Generación con CSPRNG y procedimiento documentado (codificación/longitud de claves según implementación); no imprimir ni enviar a logs. Mantener claves antiguas necesarias para descifrar datos y backups hasta finalizar rotación/retención; revocar y rotar en incidente. Compose no convierte automáticamente secretos en variables de entorno: PostgreSQL soporta convenciones de su imagen como POSTGRES_PASSWORD_FILE; Keycloak requiere mecanismo soportado por versión, por ejemplo keystore de configuración o wrapper revisado que lea archivo y no registre valor. No asumir `KC_DB_PASSWORD_FILE` existe. Backup de claves en custodia separada, acceso limitado y ensayo de recuperación. Configurar credenciales de operadores y usuarios mediante Keycloak, no passwords locales de MaP-Sec.

## 8. Contrato Docker Compose

| Servicio | Imagen/entrada | Persistencia | Requisitos |
|---|---|---|---|
| gateway | Imagen MaP-Sec de Nginx + React build | TLS/config RO | Publica 443 y opcional 80 |
| api | Imagen backend, proceso Uvicorn | storage según permiso | No root, roles DB runtime, secrets |
| worker | Misma imagen backend, entrada worker | quarantine/evidence/reports | Permisos distintos, lease/idempotencia |
| postgres | PostgreSQL soportado | PGDATA según imagen | healthcheck, roles separados |
| identity | Keycloak optimizado para producción | DB propia, config | No start-dev; bootstrap temporal |
| scanner | ClamAV oficial | firmas persistentes | No puertos publicados, límites scan |
| migrate | backend, entrada Alembic | sin archivos de evidencia | perfil puntual, rol migración |

Ejemplo parcial de red y publicación (no es un compose autónomo; faltan imágenes, montajes, secretos, comandos, healthchecks y recursos):

```yaml
services:
  gateway:
    ports:
      - "443:443"
    networks: [edge, app, identity]
  api:
    networks: [app, app_data]
  worker:
    networks: [app_data, scan]
  identity:
    networks: [identity, identity_data]
  postgres:
    networks: [app_data, identity_data]
  scanner:
    networks: [scan]
  migrate:
    profiles: [ops]
    networks: [app_data]
networks:
  edge: {}
  app: {internal: true}
  identity: {internal: true}
  app_data: {internal: true}
  identity_data: {internal: true}
  scan: {internal: true}
```

Añadir red de egress con controles para scanner/identity según necesidad; API debe resolver issuer TLS vía gateway de forma segura. Los servicios permanentes pueden usar restart unless-stopped; migrate no reinicia automáticamente. Configurar no-new-privileges y drop capabilities compatibles con cada imagen; filesystem RO y tmpfs donde probado; nunca privileged, host network ni socket Docker. Fijar digest y versión; verificar SBOM y firma/procedencia; healthchecks de verdad, no solo puerto abierto. `depends_on: condition: service_healthy` ayuda al orden inicial, no recupera fallos de runtime; la app debe reintentar con backoff acotado. Límites CPU/memoria, pids y logs ajustados con pruebas. No copiar límites iguales a todos los contenedores.

## 9. PostgreSQL y migraciones

Crear bases `mapsec` y `keycloak` por procedimiento administrativo aprobado; roles: administrador/bootstrapping, propietario NOLOGIN de MaP-Sec, `mapsec_migrate` con privilegios DDL explícitos, `mapsec_api` y `mapsec_worker` con privilegios mínimos, `keycloak_db` propietario únicamente de su DB/esquema, cuenta de backup protegida con permisos de lectura completa autorizada. Evitar que API/worker sean propietarios, superusuarios o BYPASSRLS; otorgar solo acciones necesarias y controlar grants de nuevas tablas/funciones. RLS ENABLE y FORCE en tablas tenant; contexto local a transacción tras autorización. Conexiones separadas, SCRAM cuando soportado, sin trust para conexiones de red, `pg_hba.conf` restrictivo; TLS DB cuando política exige. Verificar FK tenant y que pool no retenga contexto. Migraciones Alembic con revisión, backup previo y prueba desde release anterior; no ejecutar migraciones en cada réplica API. PostgreSQL major upgrade es procedimiento separado (pg_upgrade o dump/restore compatible), nunca apuntar una imagen major nueva al volumen existente a ciegas.

## 10. Keycloak y OIDC

Realm `mapsec`, cliente confidencial `mapsec-bff`, Standard Flow habilitado, PKCE S256 requerido, Direct Access Grants e Implicit Flow desactivados, service accounts deshabilitadas para este cliente salvo necesidad aprobada. Redirect URI exacta `https://map-sec.example.org/api/v1/auth/callback`; logout redirect exacto definido al implementar. Sin wildcard. Validar issuer, audience/client, nonce/state, code replay, certificados y MFA. Cookies BFF `__Host-mapsec_session`, Secure, HttpOnly, SameSite=Lax, Path=/ y sin Domain. Tokens solo servidor; CSRF y origen en mutaciones. Inactividad 15 min privilegiados/30 min otros, absoluta 8 h, revocación en servidor; MFA obligatorio SA/OA/EV, política extensible. Administrar realm mediante cuenta nominal MFA; bootstrap temporal se elimina tras crear y verificar cuenta permanente. Configurar recuperación por SMTP y protección contra fuerza bruta, no bloquear accidentalmente a administradores. Keycloak no reemplaza RBAC contextual de MaP-Sec.

Ejemplo de opciones de Keycloak (validar con versión seleccionada):

```dotenv
KC_DB=postgres
KC_DB_URL=jdbc:postgresql://postgres:5432/keycloak
KC_DB_USERNAME=keycloak_db
KC_HOSTNAME=https://identity.example.org
KC_HOSTNAME_ADMIN=https://identity-admin.example.org
KC_HTTP_ENABLED=true
KC_PROXY_HEADERS=xforwarded
KC_HEALTH_ENABLED=true
```

Inyectar contraseña por mecanismo soportado. Limitar proxy-trusted-addresses si disponible y aislar red identity. HTTP interno solo tras terminación TLS y dentro de frontera aprobada. No exponer gestión 9000; health de Keycloak puede requerir habilitación durante build optimizado. Usar `start` o `start --optimized` según imagen construida; no `start-dev` en producción. Export de realm es complemento, no backup completo de usuarios/config/estado; respaldar DB y claves. Probar sincronización de reloj y descubrimiento OIDC desde API y navegador.

## 11. Nginx y frontend

Compilar React con lockfile reproducible, `npm ci` y `npm run build` cuando existan fuentes y scripts; copiar dist a imagen gateway. Usar API same-origin relativa `/api/v1`; no incluir secretos en variables VITE_* ni bundle. SPA fallback solo para rutas frontend; API desconocida responde JSON de backend, no index.html. Desactivar caché en sesión, datos sensibles, informes y evidencias; assets con hash pueden tener cache immutable. Logs de acceso sin query string, cookies, Authorization ni códigos OIDC; sanitizar IDs sensibles según política. No guardar cuerpo de peticiones. Configuración parcial dentro del vhost HTTPS ya validado:

```nginx
location = /api/v1/health/ready { return 404; }
location = /api/v1/health/live { return 404; }
location /api/v1/ {
    client_max_body_size 30m;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto https;
    proxy_set_header X-Forwarded-For $remote_addr;
    proxy_set_header X-Forwarded-Host $host;
    proxy_set_header X-Forwarded-Port 443;
    proxy_set_header Forwarded "";
    proxy_pass http://api:8000;
}
location / {
    root /usr/share/nginx/html;
    try_files $uri $uri/ /index.html;
}
```

No URI al final de proxy_pass: conservar `/api/v1/...` si FastAPI monta ese prefijo. Las rutas de salud del contrato 08 se interpretan aquí como `/api/v1/health/...`; verificar si implementación ofrece alias sin prefijo y bloquearlos también. Operación privada consulta directamente API desde red autorizada, no proxy público. Uvicorn confía proxy headers solo desde gateway/red de proxy designada, no `*` sin aislamiento verificado. Límite 30 MiB del cuerpo para overhead multipart; app impone 25 MiB por archivo y límites de cantidad/cuotas. Fijar límites menores para otras operaciones, evitar buffering de archivos sensibles en disco no cifrado, timeouts acotados y límites de IP complementarios a los límites de usuario/tenant de la app. `X-Content-Type-Options`, Referrer-Policy, Permissions-Policy, CSP y frame-ancestors para SPA; no romper Keycloak aplicando misma política. Vhosts identity/admin deben tener headers proxy saneados, restricciones de ruta/ACL y certs propios; no se entrega configuración completa hasta probar flujos. Nginx -t y reload posterior a renovación/recreación.

## 12. Worker, ClamAV y almacenamiento

Persistir firma en directorio soportado; FreshClam actualiza por ruta de salida aprobada, monitorizar antigüedad (alerta propuesta >24 h, bloquear promoción si fuera de política aprobada), readiness real de clamd, timeout 120s inicial. Ajustar StreamMaxLength, MaxFileSize, MaxScanSize y límites de recursión/tiempo para 25 MiB; si escaneo truncado, límite, error o formato no admitido, no marcar CLEAN. Verificar con fixture EICAR estándar solo en entorno autorizado y simular caída de scanner. Carga → cuarentena privada → hash → job durable → inspección → verificar hash/identidad → promoción atómica → revisión humana. Si scanner indisponible, fail closed; nunca servir bytes en cuarentena. API/worker tienen montajes y roles mínimos; descarga por endpoint autorizado, sin URLs públicas permanentes. Aislar render de PDF, impedir fetch de URLs arbitrarias y fórmulas Excel no autorizadas. Jobs: heartbeat, lease/fencing, reintento acotado, idempotencia, recuperación y reconciliación DB/bytes; workers vencidos no publican. No detener un job durante cierre o escritura sin procedimiento de drain.

## 13. Instalación y puesta en marcha (cuando exista una release)

Prerequisitos: release aprobada, imágenes y compose reales, esquema de configuración/secretos validado, DNS/TLS, redes y storage listos. Ejemplos de comandos Docker; no se ejecutaron y no funcionan con el fragmento parcial de esta guía.

```bash
cd /opt/mapsec
docker compose config --quiet
docker compose pull
docker compose up -d postgres scanner
# Aprovisionar DB/roles con procedimiento de release y verificar health.
docker compose up -d identity
# Configurar realm, cliente y bootstrap permanente; validar OIDC.
docker compose --profile ops run --rm migrate
# Importar catálogo/instrumento revisado por procedimiento de release.
docker compose up -d api worker gateway
docker compose ps
docker compose exec gateway nginx -t
```

Mantener acceso solo de red de pruebas durante instalación. Verificar DB y scanner ready antes de depender de ellos; esperar readiness con timeout, revisar logs sanitizados y corregir fallos antes de continuar. Crear roles y usuarios iniciales de MaP-Sec mediante mecanismo de bootstrap autorizado, no INSERT manual sin reglas de auditoría. Importar catálogo 6/22/106 y versión de instrumento completa revisada; si no existe 03.1, usar solo fixtures sintéticas en entorno experimental. Validar smoke: HTTPS, OIDC/MFA, dos tenants con accesos positivos y negativos, cálculo de referencia, evidencia limpia/error, generación y descarga autorizada, logs, backup inicial y restore aislado. Autorizar usuarios reales solo después de gates. Nunca ejecutar `docker compose down -v` ni `docker volume prune` sobre persistencia de producción.

## 14. Políticas operativas de partida (heredadas de 09)

| Parámetro | Valor inicial |
|---|---|
| Evidencia por archivo | 25 MiB |
| Cuota evidencia / informes por tenant | 5 GiB / 1 GiB |
| Cargas simultáneas usuario / tenant | 2 / 5 |
| Solicitudes API por usuario | 120/min |
| Solicitudes de informes por usuario | 5/min |
| Informes simultáneos por tenant | 2 |
| Intentos fallidos | 5 en 15 min, limitación progresiva |
| Timeout de inspección | 120 s |
| Retención idempotencia | 24 h |
| Evidencias | 365 días desde cierre/retiro |
| Informes | 90 días |
| Auditoría | 365 días |
| Logs operativos | 30 días |
| Cuarentena bloqueada | 7 días |
| Backups | 30 días iniciales |

Aplicar legal_hold, obligaciones locales y eliminación autorizada. Retención lógica y física diferenciada; backups cifrados pueden conservar versiones anteriores hasta expiración. Conservar registro mínimo de purgas/holds fuera del punto de restauración para reaplicar al recuperar; no conservar evidencia retirada sin autorización indefinidamente. No confundir revocación con borrado físico. Límites y retención requieren aprobación y pruebas.

## 15. Backups coordinados

RPO ≤24 h y RTO ≤4 h, objetivos no medidos; disponibilidad mensual 99.5% (30 días: 216 min presupuesto, menor que RTO de 4 h). Proponer backup cada 12 h inicialmente para margen ante fallos, alertar si último punto consistente externo supera 18 h y crítico a 24 h. El intervalo no garantiza RPO. Mantener 30 días y ajustar capacidad/obligaciones; aplicar 3-2-1 con copia externa cifrada y otra inmutable/aislada, credenciales de borrado separadas. Herramienta candidata restic con destino independiente. `restic check` y restore ensayado; prueba trimestral y antes de release estable. No guardar claves de repositorio solo junto a copia.

Procedimiento inicial de consistencia, con ventana de mantenimiento planificada: (1) bloquear nuevas escrituras y accesos a través de gateway, pausar/drain API y worker, detener identidad para impedir escrituras y asegurar que no queden otros escritores ni trabajos activos; (2) registrar tiempo de punto consistente y versión/digests; (3) con postgres operativo, exportar ambas DB y roles globales; (4) copiar storage persistente, cuarentena autorizada, config y manifiesto con tamaños/hashes, claves separadas; (5) cifrar y enviar conjunto completo a repositorio externo, verificar resultado y registrar snapshot remoto; (6) reabrir servicios tras validar integridad local; para minimizar indisponibilidad, se puede crear copia consistente local cifrada y subir después de reanudar, siempre alertando si copia externa falla. Si una etapa falla, no declarar backup válido. Si ventana de pausa incumple disponibilidad, implementar snapshot coordinado/PITR y probar antes de operar. No copiar PGDATA en caliente con tar como backup lógico válido. Un dump de una DB por sí solo no sincroniza dos DB y archivos.

Ejemplo de exportación, solo dentro de ventana coordinada, con shell de operador y staging cifrado ya montado. Cuenta `mapsec_backup` ilustrativa con acceso completo a ambas DB incluyendo todas las filas RLS por procedimiento autorizado (no usar API); rol global exportado mediante cuenta administrativa local separada. Proteger autenticación sin contraseña en argumentos; adaptar .pgpass/secret y método. No sobrescribir conjuntos anteriores.

```bash
umask 077
set -euo pipefail
# BACKUP_DIR debe ser un directorio NUEVO, cifrado, verificado y protegido.
: "${BACKUP_DIR:?Definir directorio de backup cifrado}"
docker compose exec -T postgres pg_dump -U mapsec_backup -Fc mapsec > "$BACKUP_DIR/mapsec.dump"
docker compose exec -T postgres pg_dump -U mapsec_backup -Fc keycloak > "$BACKUP_DIR/keycloak.dump"
docker compose exec -T postgres pg_dumpall -U postgres --globals-only > "$BACKUP_DIR/globals.sql"
# Completar copia de storage, configuración y manifiesto antes del envío.
# RESTIC_REPOSITORY y RESTIC_PASSWORD_FILE deben estar configurados y protegidos.
restic backup "$BACKUP_DIR" --tag mapsec
restic snapshots --tag mapsec
```

`globals.sql` puede contener hashes de credenciales y privilegios sensibles; custodiar como restringido. Verificar dump/manifest y snapshot exacto; restic check según calendario y restaurar muestras, no considerar `snapshots` prueba suficiente. Automatizar con systemd timer (cada 12 h, bloqueo de concurrencia flock, timeout, alertas de éxito/fracaso, job con privilegios acotados); no se entrega script ejecutable sin contrato de drain/backup probado. Política de prune solo con cuenta separada autorizada, nunca desde el runtime de aplicación. Registrar RPO sobre último punto consistente y externo, no hora del último inicio de job.

## 16. Recuperación ante desastre

1. Declarar incidente, bloquear acceso y preservar evidencias si es compromiso; identificar snapshot confiable anterior y versión de software.
2. Crear host aislado con red cerrada y disco cifrado; instalar mismo release/digests compatibles, obtener claves de recuperación bajo control dual cuando posible.
3. Restaurar backup externo a staging cifrado, verificar autenticidad e integridad; revisar SQL y manifiesto, comprobar datos y roles. Restaurar roles/globales seleccionados de forma controlada (evitar conflicto con bootstrap del cluster nuevo), crear bases vacías con propietarios previstos, restaurar ambos dumps con `pg_restore --exit-on-error` y validar grants/RLS. No restaurar sobre DB activa ni usar `--clean` a ciegas.
4. Restaurar archivos y configuración consistente; revisar hashes, ausencia de archivos huérfanos y snapshots; restaurar versiones de claves necesarias. Aplicar registros de purga/hold posteriores a backup, revocar sesiones antiguas en BFF e IdP, reconciliar jobs/leases y reescanear cuarentena; rotar secretos si incidente. Evitar reapertura hasta confirmar revocaciones y retención.
5. Ejecutar smoke y pruebas negativas de tenant, verificar identidad, MMAM y descargas; medir RPO/RTO; aprobar y cambiar DNS/routing si procede. Comunicar recuperación, guardar informe y revisar controles.

RPO medido = instante de interrupción menos último punto consistente recuperado. RTO = desde interrupción hasta servicio validado disponible. Si restauración técnica arranca pero falla aislamiento o integridad, resultado FAIL. No prometer alta disponibilidad con un host.

## 17. Actualización y rollback

Construir una vez en CI, generar SBOM, analizar dependencias y firma, promover mismo digest de staging a producción; verificar compatibilidad de esquema, Keycloak y PostgreSQL, cambios en reglas MMAM/versiones de catálogo y rollback. Revisar changelog, ventana, backup restaurable, disco y permisos. Poner mantenimiento, drain trabajos, capturar backup coordinado y registrar digests previos. Pull de imágenes aprobadas, ejecutar migración puntual, reiniciar servicios en orden y probar readiness/smoke; reabrir tras aprobación. Si falla, mantener cerrado; rollback de imagen solo si esquema compatible y sin escrituras incompatibles. Si migración irreversible, recuperar conjunto completo previo (DB, archivos, claves y config) con aprobación explícita de pérdida potencial de datos, o roll-forward probado. No hacer downgrade de schema automático. No actualizar catálogo/metodología de snapshots existentes; nuevas versiones inmutables. No usar watchtower/actualización ciega de imágenes de producción. Probar upgrades del motor DB, Keycloak y ClamAV en staging por separado según guías de versión.

## 18. Monitoreo y operación

| Señal | Umbral o criterio propuesto |
|---|---|
| API liveness | Proceso vivo; no consulta dependencias pesadas |
| API readiness | DB y esquema compatibles; dependencias esenciales según contrato |
| Scanner | Respuesta y firmas vigentes; fail closed para promoción |
| Worker | Heartbeat/lease y edad del job; alerta según SLA |
| API p95 | <3 s bajo perfil nominal; investigar incumplimiento sostenido |
| PDF p95 | <30 s incluyendo cola; interpretación pendiente de aprobación |
| CPU/RAM | alerta sostenida, sin OOM; umbral calibrado |
| Disco | alerta 75%, crítico 85%, umbral preventivo de escritura |
| Backup externo | advertencia >18h, crítico ≥24h desde punto consistente |
| TLS | expiración 30/14/7 días |
| Seguridad | accesos cruzados denegados repetidos, privilegios, auditoría fallida |

Endpoint interno `/api/v1/health/live` y `/api/v1/health/ready` (resolver prefijo contra API real); respuesta mínima, sin stack traces ni secretos. Una caída de scanner puede degradar cargas sin impedir consultas seguras, si readiness y estado de componente lo distinguen. No exponer métricas/management al público. Logs estructurados UTC y correlation ID, rotación por tamaño/edad; auditoría separada protegida (no logs Docker como sustituto), enviar alertas a operador autorizado. No almacenar token, cookie, query OIDC ni contenido de evidencias. Estado operativo no equivale a seguridad verificada. Prometheus/Grafana opcionales si necesidad; monitor externo de uptime no debe obtener información confidencial. Medir disponibilidad de flujos esenciales, no solo respuesta de home. Procedimientos por falla: DB no ready → bloquear mutaciones, revisar disco/conexiones/schema; OIDC falla → no crear sesiones nuevas, validar TLS/issuer/reloj, política de revocación; scanner falla → cuarentena inaccesible, revisar firma/memoria; worker falla → revisar lease y reconciliar; disco lleno → bloquear nuevas cargas, no borrar evidencia arbitrariamente; backup falla → alertar y ejecutar recuperación del proceso, no ocultar fallo. Escalar incidentes según 09.

## 19. Rutina de mantenimiento

| Cadencia inicial | Actividades |
|---|---|
| Diaria | Health, logs/alertas, backup externo, firmas ClamAV, disco |
| Semanal | Jobs fallidos, vulnerabilidades/dependencias, cuotas, verificación de repositorio backup según plan |
| Mensual | Parches probados, certificados, permisos/membresías, disponibilidad, capacidad, restauración de muestra |
| Trimestral | Restore completo aislado, revisión de privilegios, ejercicio de incidente y recuperación |
| Cada release | Gates 09/10, actualización ensayada, digests/SBOM, backup y smoke |

Asignar operador primario y sustituto; responsable seguridad autoriza incidentes/riesgos; dueño de datos aprueba retención/acceso; producto y revisor metodológico autorizan uso profesional. Registrar cambios, incidentes y evidencias sanitizadas. Decommission: exportar datos autorizados, revocar sesiones/secretos, aplicar holds, retirar acceso/DNS, destruir copias según política y documentar autorización; no eliminar indiscriminadamente volúmenes.

## 20. Aceptación de despliegue

Usar `docs/operations/deployment-checklist.md`, registrar responsable, fecha, versión/digest, ambiente y evidencia por control. Gates: SEC-T01–06 (IAM/RLS), SEC-T09–12 (TLS/secretos/archivos), SEC-T14/17/19–24 (integridad, auditoría, contenedores, CI, incidentes, recuperación, catálogo, ASVS), QA-T12–17 (migración, rendimiento, accesibilidad), QA-T18–20 (metodología). No se puede autorizar uso profesional solo porque los contenedores están healthy. Los 122 escenarios candidatos del STP deben desglosarse según AC aplicables, no ejecutados aún. Piloto, ASVS y objetivos de capacidad son condiciones de release, no garantías.

## 21. Decisiones y limitaciones

Se conserva la arquitectura self-hosted y objetivos 99.5%, 20 usuarios concurrentes, 10 organizaciones, 100 evaluaciones, p95 <3s, PDF <30s, RPO 24h/RTO 4h. Se propone hardware producción 8 vCPU/32 GB/250 GB, layout de datos, redes separadas, host administrativo Keycloak, restic y backup cada 12h; validar rendimiento, egresos, permisos y necesidades reales. Backups coordinados con pausa pueden consumir presupuesto de disponibilidad: medir y migrar a método coherente con objetivos si es necesario. Faltan repositorio ejecutable, imágenes/digests, compose definitivo, contrato de variables, comandos bootstrap y drain, migraciones, configuración completa de proxy/realm, instrumento 03.1 y evidencias de pruebas. No se instaló Docker ni MaP-Sec en un servidor, no se ejecutaron comandos ni se publicaron archivos en GitHub. Siguiente documento pendiente: 03.1 — MMAM Assessment Instrument, 106 rúbricas específicas revisables.

## 22. Referencias técnicas oficiales

- Docker Engine Ubuntu: https://docs.docker.com/engine/install/ubuntu/
- Docker firewall: https://docs.docker.com/engine/network/packet-filtering-firewalls/
- Docker Compose secrets: https://docs.docker.com/compose/how-tos/use-secrets/
- Keycloak production: https://www.keycloak.org/server/configuration-production
- Keycloak hostname: https://www.keycloak.org/server/hostname
- Keycloak reverse proxy: https://www.keycloak.org/server/reverseproxy
- PostgreSQL backup: https://www.postgresql.org/docs/current/backup.html
- Nginx proxy: https://nginx.org/en/docs/http/ngx_http_proxy_module.html
- ClamAV Docker: https://docs.clamav.net/manual/Installing/Docker.html
- restic: https://restic.readthedocs.io/
