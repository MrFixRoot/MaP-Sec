# 09 — MaP-Sec: Security Design Document (SDD)

| Atributo | Valor |
|---|---|
| ID | MAP-SEC-SEC-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto | MaP-Sec v1.0.0 |
| Archivo | `docs/09-security-design.md` |
| Referencias internas | SRS, MMAM, SAD, DBD, UCS, USBS, APISD (01–08) |
| Objetivo | OWASP ASVS 5.0.0 L2; requisitos L3 seleccionados por riesgo |

## 1. Alcance y objetivos

Proteger confidencialidad, integridad, disponibilidad, autenticidad, trazabilidad y privacidad de una plataforma GRC multi-tenant self-hosted. El MVP usa React/Vite, Nginx, FastAPI BFF, Keycloak/OIDC, PostgreSQL/RLS, almacenamiento privado, worker durable y ClamAV. No se incorporan IA, conectores empresariales, APIs de terceros ni módulo de gestión de riesgos de clientes en v1. El registro de amenazas de este documento es para el producto, no una metodología MMAM ni una funcionalidad del módulo v2.0.

El software y los datos de cada instalación son responsabilidades compartidas: mantenedor (diseño, código, actualizaciones), operador (infraestructura, claves, backups y alertas), administrador organizacional (membresías y política), evaluador (calidad de datos) y responsable de seguridad (aceptación de riesgos e incidentes). En instalaciones de una persona se requiere revisión externa de cambios sensibles antes de uso profesional. Ningún control descrito se considera implementado por estar documentado. ASVS L2 es objetivo, no certificación.

## 2. Activos y clasificación

| ID | Activo | Clasificación inicial | Consecuencia de compromiso |
|---|---|---|---|
| A-01 | Catálogo NIST público | Público | Manipulación del contenido de referencia |
| A-02 | Código y documentación pública | Público | Alteración de la distribución |
| A-03 | Configuración y topología | Interno | Exposición de arquitectura |
| A-04 | Identidad, membresías y asignaciones | Confidencial | Suplantación y escalada |
| A-05 | Sesiones, tokens y secretos | Restringido | Compromiso de identidades o instancia |
| A-06 | Respuestas, observaciones, metas y brechas | Restringido | Exposición de debilidades o falsificación del diagnóstico |
| A-07 | Evidencias y archivos | Restringido | Exposición técnica o personal; ejecución de contenido |
| A-08 | Snapshots y resultados | Restringido | Falsificación histórica o divulgación |
| A-09 | Informes y exportaciones | Restringido | Divulgación fuera de la plataforma |
| A-10 | Auditoría y telemetría | Confidencial | Pérdida de trazabilidad o fuga de datos |
| A-11 | Respaldos y claves de recuperación | Restringido | Compromiso de toda la instalación |
| A-12 | Imágenes, dependencias y pipeline | Interno o restringido según contenido | Compromiso de cadena de suministro |

Los derivados heredan la clasificación máxima de sus datos de origen. La organización puede endurecerla. Nunca adjuntar credenciales vigentes, llaves privadas, códigos de recuperación ni volcados completos innecesarios; minimizar/anonimizar material antes de subirlo. Las evidencias no son públicas por ser open source el código.

## 3. Fronteras de confianza y DFD

```mermaid
flowchart TD
 subgraph Z0[TB-01: Clientes no confiables]
  U[Usuario y navegador]
 end
 subgraph Z1[TB-02: Perímetro]
  N[Nginx y SPA]
  K[Keycloak endpoint público OIDC]
 end
 subgraph Z2[TB-03: Aplicación privada]
  B[FastAPI BFF y módulos]
  W[Worker y renderer aislado]
  C[ClamAV aislado]
 end
 subgraph Z3[TB-04: Persistencia privada]
  D[(PostgreSQL MaP-Sec)]
  I[(Base de identidad separada)]
  Q[(Cuarentena)]
  F[(Archivos disponibles)]
 end
 subgraph Z4[TB-05: Operación y recuperación]
  O[Administración por VPN o red privada]
  L[(Logs protegidos)]
  BK[(Backups externos cifrados)]
 end
 U -->|F01 HTTPS cookie CSRF| N
 U <-->|F02 HTTPS OIDC| K
 N -->|F03 API| B
 B <-->|F04 OIDC TLS| K
 K -->|F05 identidad| I
 B <-->|F06 transacciones| D
 B -->|F07 carga privada| Q
 W <-->|F08 jobs y lease| D
 W -->|F09 bytes| C
 W <-->|F10 inspección y promoción| Q
 W -->|F11 archivos e informes| F
 B -->|F12 lectura autorizada| F
 O -->|F13 administración restringida| K
 O -->|F14 operación| B
 B --> L
 W --> L
 D --> BK
 I --> BK
 F --> BK
```

TB-06: frontera lógica entre tenants, incluso dentro de DB, almacenamiento, jobs, caches y auditoría. TB-07: frontera entre CI/distribución y runtime; artefactos firmados y revisados antes de desplegar. TB-08: frontera de análisis de contenido hostil (scanner y renderer), sin credenciales de administración ni acceso general a datos. La red privada no sustituye autenticación. IdP público solo para rutas de autenticación requeridas; administración separada. Backup externo también incluye cuarentena si la política permite recuperación segura; nunca restaurar un archivo a disponible sin verificar estado.

| Flujo | Control de frontera |
|---|---|
| F01–F04 | TLS, validación de host/origen, OIDC seguro, cookies BFF, CSRF, redirecciones fijas |
| F05–F06 | Roles separados, conexión autenticada, TLS verificado entre hosts, RLS en datos tenant |
| F07–F12 | Autorización por vínculo, cuotas, cuarentena, identidad de servicio y jobs con lease |
| F13–F14 | VPN/red administrativa, MFA, acceso nominal, cambios auditados |
| Logs y backup | Cifrado, cuenta independiente, retención, restauración y acceso restringido |

## 4. Controles de seguridad verificables

| ID | Control obligatorio de diseño | Responsable propuesto | Evidencia de aceptación |
|---|---|---|---|
| SEC-01 | OIDC Authorization Code + PKCE S256, state/nonce de un uso, issuer/audience/firma/expiración/ACR verificados | IAM | Callback inválido no crea sesión |
| SEC-02 | MFA obligatorio SA/OA/EV; recomendado restantes, exigible por política; autenticación reforzada en operaciones críticas | IAM | Rol privilegiado no accede con MFA insuficiente |
| SEC-03 | Sesión opaca BFF, cookies seguras, rotación, expiración, revocación local y federada | IAM | Cookie anterior y sesión expirada rechazadas |
| SEC-04 | CSRF token y Origin same-origin; CORS restrictivo; sin token OIDC en navegador | API | Mutación cross-origin rechazada |
| SEC-05 | RBAC + permiso + recurso + asignación + estado; denegar por defecto; DTO específicos | API | Matriz positiva/negativa, incluidos SA sin membresía y CO sin score |
| SEC-06 | RLS, FK tenant compuestas, rol runtime no propietario/NOBYPASSRLS, contexto local por transacción | DB | Cero filas ajenas, pruebas pool y rol real |
| SEC-07 | Segregación de roles y aprobación independiente según política; auditoría de privilegios | IAM/seguridad | Delegación no autorizada y autoescalada rechazadas |
| SEC-08 | DTO estrictos, SQL parametrizado, allowlist de campos y límites; sin asignación masiva | API | Entradas inesperadas rechazadas sin efecto |
| SEC-09 | Escape contextual, CSP, no HTML de usuario sin sanitización; sin cache persistente de datos sensibles | Frontend | Texto hostil no se ejecuta |
| SEC-10 | TLS 1.2 mínimo, 1.3 preferido; HSTS tras validar HTTPS; headers y confianza de proxy | Infra | Configuración revisada y TLS comprobado |
| SEC-11 | Cifrado de volúmenes/objetos y backups, AEAD para tokens/secretos almacenados, claves separadas | Infra | Restore autorizado y fallo ante alteración |
| SEC-12 | Secretos fuera de Git, imágenes y logs; gestión de ciclo de vida y rotación | Infra | Escaneo y rotación ensayada |
| SEC-13 | Carga streaming, allowlist y límites, cuarentena, hash SHA-256, ClamAV fail closed | Evidence | Archivo de prueba bloqueado y scanner caído no habilita descarga |
| SEC-14 | Almacenamiento privado, descarga por vínculo autorizado, sin URL pública o ruta física | Evidence | Acceso ajeno/retirado negado |
| SEC-15 | Minimización, retención, legal hold, purga verificable y tombstone histórico | Evidence/operador | Purga bloqueada si hold; restauración no resucita purgas |
| SEC-16 | Versionado, bloqueo común, revisión de suficiencia, snapshot y auditoría atómicos | Assessments | Cierre concurrente único e historial inalterado |
| SEC-17 | Idempotencia por actor/tenant/operación y hash; jobs durables con fencing/lease | API/worker | Reintento sin duplicar y worker vencido sin publicar |
| SEC-18 | PDF/XLSX seguros, renderer sin red, plantillas controladas, revalidar permisos en worker y descarga | Reporting | Sin fetch remoto ni fórmulas de texto; revocación efectiva |
| SEC-19 | Auditoría append-only para runtime, separación global/tenant, copia externa protegida | Audit | Runtime no puede modificar registros |
| SEC-20 | Límites por IP/actor/tenant, cuotas de recursos y límites de ejecución | Infra/API | Carga abusiva controlada sin fuga |
| SEC-21 | Contenedores no root cuando soportado, redes privadas, capabilities mínimas, filesystem RO | Infra | Inspección de configuración y aislamiento |
| SEC-22 | CI seguro, dependencias fijadas, SBOM, revisión y firma/verificación de release | DevSecOps | Artefacto no verificado bloqueado |
| SEC-23 | Telemetría minimizada y alertas, procedimiento de incidentes | Operador | Ejercicio de alerta y respuesta |
| SEC-24 | Backups coordinados cifrados fuera del host y restauración ensayada | Operador | RPO 24 h / RTO 4 h medidos |
| SEC-25 | Importación de catálogo con esquema, hashes, origen y revisión; publicado inmutable | Catalog | Paquete incompleto o alterado rechazado |
| SEC-26 | Gestión de vulnerabilidades, pruebas ASVS y release gate | Seguridad | Evidencia de requisitos aplicables y tratamiento de hallazgos |

## 5. Identidad y autorización

El BFF conserva tokens OIDC exclusivamente en servidor, cifrados si persisten; identidad estable por issuer+subject, no correo. Usar cliente confidencial, PKCE S256, state y nonce vinculados a navegador y transacción con expiración de 5 min propuesta; canjear código una vez; validar issuer, audience, azp cuando proceda, firma por claves confiables, tiempos y nonce, sin algoritmos arbitrarios. Verificar ACR/AMR o política de autenticación Keycloak realmente configurada, no asumir que cualquier sesión OIDC cumple MFA. Usar WebAuthn/passkeys preferentemente, TOTP como alternativa aprobada; recuperación por IdP sin bypass de MFA ni correo como único factor privilegiado. No almacenar contraseñas locales en MaP-Sec. Keycloak administra credenciales; restringir auto-registro, reset y aprovisionamiento. Bootstrap inicial controlado, sin contraseña predeterminada ni cuentas compartidas.

Cookie `__Host-mapsec_session`: token aleatorio opaco de 256 bits, Secure, HttpOnly, SameSite=Lax, Path=/, sin Domain. Guardar digest de identificador en DB (tokens OIDC recuperables cifrados por separado). Rotar al autenticar y elevar privilegios. Revocar localmente aunque IdP falle; logout federado con post-logout URI registrada y, si se habilita, back-channel logout validado. Evitar registrar query de callback; `Referrer-Policy: no-referrer` en flujo de identidad. Revalidar identidad activa y membresías por operación; revocación IdP debe propagarse por mecanismo probado, con refresh/verificación acotados y fail closed para privilegios si no se puede verificar. Logout borra cache UI de datos y notifica otras pestañas, no promete retirar archivos ya descargados. Step-up mediante nueva autenticación MFA comprobada para elevación global, publicación, purga, exportación de evidencias masiva (si futura), cambios de retención y cierre de alto impacto. CSRF ligado a sesión y comparación segura; permitir solo origen exacto configurado para mutaciones; Origin ausente se rechaza para cliente web salvo excepción explícita y comprobada. No aplicar ese requisito al callback OIDC: usar controles del protocolo.

| Operación | SA | OA | EV | CO | AU | EX |
|---|---|---|---|---|---|---|
| Instancia y catálogo | Sí | — | — | — | — | — |
| Membresías/roles delegables | — | Sí | — | — | — | — |
| Crear evaluación | — | Sí | Sí | — | — | — |
| Asignar participantes | — | Sí | — | — | — | — |
| Aportar evidencias y observaciones | — | — | Sí | Sí | — | — |
| Calificar/aprobar N/A/objetivos | — | — | Sí | — | — | — |
| Validar evidencia/cerrar | — | — | Sí | — | — | — |
| Consultar detalle de evidencia | — | — | Sí | Sí | Sí | — |
| Consultar resultados | — | Sí | Sí | Unidad | Sí | Resumen |
| Exportar informe autorizado | — | Sí | Sí | — | Sí | Ejecutivo |
| Auditoría tenant | — | Sí | — | — | Sí | — |
| Auditoría global | Sí | — | — | — | — | — |
| Purga autorizada | — | Permiso separado | — | — | — | — |

Cada Sí es capacidad candidata, sujeta a asignación, estado, permisos y tenant. SA no tiene acceso implícito al contenido de una organización y no puede autoasignarse membresías para eludirlo. OA no obtiene detalle de archivos por administrar miembros. No puede delegar permisos que no posee/delegación no aprobada. Revisar concesión de roles que permiten acceder a evidencia: aprobación por otra autoridad organizacional para cambios de alto impacto; definir bootstrap y sustitución de autoridad, sin cuenta oculta. Auditor no edita salvo rol EV explícito; roles múltiples no eluden separación de funciones. Para v1 proponer cierre por EV autorizado con revisión independiente obligatoria en evaluaciones de alto impacto (configuración y asignación de revisor pendientes); si no hay revisor, no habilitar modo de alto impacto. Todo acceso consulta jerarquía org/assessment/revision/unit/link; filtrar antes de paginar. 401 sesión inválida; 404 objeto no visible; 403 acción prohibida sobre visible. Revalidar en worker y al descargar.

## 6. Aislamiento PostgreSQL y storage

Las tablas tenant llevan organization_id NOT NULL y FK compuestas por tenant. RLS USING y WITH CHECK en todas las tablas tenant, incluidas auditoría, jobs, reportes, links y snapshots. El contexto se fija con set_config(..., true) tras autenticar y verificar membresía, dentro de transacción. No confiar en UUID de ruta ni permitir que usuario elija contexto por SQL. Rol runtime no superuser, no owner, NOBYPASSRLS, sin TRUNCATE/DDL/SET ROLE a privilegiados; FORCE RLS. Migraciones por cuenta separada, no utilizada por API. Cuenta de Keycloak separada, sin acceso a DB MaP-Sec. Roles de job, backup y auditoría restringidos; reclamar job mediante función/rol limitado que retorna solo referencia y tenant; procesar en contexto tenant validado y lease vigente. Bootstrap IAM, catálogo global y auditoría plataforma requieren políticas distintas, no tenant ficticio ni bypass general. Cuidado con FK/unique que pueden revelar existencia y SECURITY DEFINER/search_path; minimizar errores y privilegios. RLS no contiene una toma de control del backend ni DBA/host root.

Ejemplo ilustrativo (adaptar a migraciones reales; no ejecutar como esquema completo):

```sql
ALTER TABLE assessment.responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment.responses FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON assessment.responses
  FOR ALL TO mapsec_api
  USING (organization_id = NULLIF(current_setting('app.organization_id', true), '')::uuid)
  WITH CHECK (organization_id = NULLIF(current_setting('app.organization_id', true), '')::uuid);
```

La política de ejemplo no verifica asignación ni rol funcional: la capa aplicación debe hacerlo. Contexto ausente no retorna filas; contexto inválido falla cerrado. Revisar políticas permisivas para evitar OR accidental; no reutilizar contexto al devolver conexión al pool. Probar con rol runtime real, tenant A/B, contextos ausentes, rollback, escritura cruzada, consultas agregadas, joins y FK. Cada archivo se vincula a tenant y unidad por metadatos, clave opaca del servidor (sin deduplicación cross-tenant), rutas bajo almacenamiento privado, sin alias directo Nginx ni symlinks. Caches de UI y backend incluyen actor/tenant/revision/permiso; no persistir datos en localStorage, service worker ni cache HTTP compartida.

## 7. Protección de datos y archivos

TLS 1.2 mínimo/1.3 preferido, certificados válidos; HTTPS y HSTS una vez verificado; TLS verificado entre hosts, también DB/IdP remotos. En single-host se permiten sockets/redes privadas aisladas para conexiones internas solo con riesgo documentado; no publicar puertos internos. Cifrar volúmenes del host o almacenamiento de objetos y backups; cifrar tokens recuperables y secretos de aplicación con AEAD (AES-256-GCM u opción aprobada de librería mantenida), nonce único por clave y AAD de contexto; no diseñar criptografía propia. Claves independientes para sesiones/digests, cifrado de campos, backup y firmas; versionar key_id, rotar con periodo de coexistencia, reenvolver/re-cifrar y probar restore. No guardar clave maestra junto al backup; acceso a claves con permisos mínimos y registros; inventario, recuperación y revocación. Cifrado en reposo protege soportes perdidos, no el host comprometido. SHA-256 acredita coincidencia de bytes, no autenticidad de origen ni no repudio.

### 7.1. Carga y validación

```mermaid
flowchart TD
 A[Autorizar unidad y cuota] --> B[Streaming y validar tamaño/formato]
 B --> C[Hash y cuarentena privada]
 C --> D[Metadata y job durable]
 D --> E[ClamAV aislado]
 E --> F{Escaneo completo y aceptado}
 F -->|Sí| G[Verificar hash y promover AVAILABLE]
 F -->|Malicioso| H[BLOCKED]
 F -->|Error o límite| I[SCAN_ERROR]
 G --> J[Descarga autorizada y revisión humana]
```

Allowlist inicial PDF, PNG, JPEG, TXT UTF-8 y CSV; DOCX/XLSX se posponen como evidencia hasta evaluar contenedores ZIP y contenido activo. No ejecutables, HTML, SVG, scripts, archivos con macros, comprimidos ni cifrados/password-protected. Comprobar extensión, MIME detectado y estructura con límites; rechazar discordancias y formatos que no se pueden inspeccionar. Nombre original solo metadato saneado, storage key opaca, sin concatenar ruta. Streaming con límites tanto en proxy como backend y scanner, cuotas atómicas, timeouts y limpieza de temporales. Scanner aislado, firmas actualizadas; error, timeout, exceso de límites o firmas demasiado antiguas bloquean disponibilidad; no interpretar omisión de escaneo como CLEAN. Escaneo no garantiza ausencia de malware. Descargas attachment/octet-stream, nosniff, no-store y autorización vigente; evitar vista previa inline en MVP. No enviar archivos a servicios externos de escaneo sin consentimiento/política explícita. Reconciliar storage/DB, transición segura por hash y lease; un archivo modificado no conserva aprobación técnica. Validación metodológica independiente de escaneo; cambio de score, checks o evidencia pertinente invalida suficiencia abierta.

### 7.2. Retención

Los valores de la sección 8 son propuestas, no obligación legal. Configuración por tenant dentro de límites globales aprobados. Definir fecha de inicio del plazo (cierre o retiro para evidencia, creación para informe); revisión abierta impide purga de evidencia necesaria salvo procedimiento correctivo; legal_hold suspende eliminación. Retirar vínculo no borra archivos compartidos por otros vínculos legítimos del tenant. Purga requiere razón, permiso separado, revisión de retención/referencias y job idempotente. Conservar tombstone mínimo (id, hash si permitido, fecha, actor/motivo, estado de purga); nunca modificar snapshot para aparentar que evidencia sigue disponible. Separar integridad histórica y contenido personal sujeto a eliminación; si snapshot contiene datos sujetos a borrado, diseñar procedimiento autorizado de minimización/redacción con manifestación histórica, no prometer inmutabilidad absoluta frente a obligaciones legales. Backups expiran según ciclo; tras restore reaplicar registro de purgas y holds antes de servir datos. Documentar exportaciones externas: no se pueden revocar copias ya descargadas.

## 8. Política inicial configurable (valores propuestos)

| Parámetro | Valor inicial | Condición |
|---|---|---|
| Inactividad de sesión | 15 min SA/OA/EV; 30 min restantes | Expiración server-side; no contar polling pasivo |
| Duración absoluta | 8 h | Reautenticar al vencer |
| Step-up | MFA reciente, hasta 5 min | Operaciones críticas |
| Transacción OIDC | 5 min | Un uso |
| Límite de archivo | 25 MiB (26 214 400 bytes) | Límite multipart de proxy superior por metadatos, backend limita bytes del archivo |
| Cuota de evidencia | 5 GiB por tenant | Reserva atómica y límite de disco global; incluir cuarentena |
| Cuota de informe | 1 GiB por tenant | Separada; reservar antes de renderizar |
| Carga simultánea | 2 por usuario, 5 por tenant | Ajustar tras prueba de capacidad |
| API general | 120 solicitudes/min por usuario | Burst acotado, también límite global/IP confiable |
| Generación de informes | 5 solicitudes/min por usuario; 2 trabajos activos por tenant | Encolar con límites y backoff |
| Login fallido | 5 intentos / 15 min por cuenta e IP, con backoff | Configurar IdP sin bloqueo permanente explotable |
| Escaneo | 120 s inicial; firmas con antigüedad máxima 48 h | Calibrar por hardware, fail closed |
| Idempotencia | 24 h | No sustituye unicidad de negocio |
| Evidencia | 365 días desde cierre/retiro según política | Legal hold y obligaciones prevalecen |
| Informes generados | 90 días desde creación | Regenerar con permiso desde snapshot/entrada retenida |
| Auditoría | 365 días | Minimizar, acceso controlado |
| Logs operativos | 30 días | Sin payload ni secretos |
| Archivos bloqueados | 7 días en cuarentena | Salvo investigación/hold, sin descarga normal |
| Backups | 30 días; al menos diario y copia externa | RPO y restore probados |
| Alertas de almacenamiento | 70% advertencia / 85% crítico | Rechazar nuevas cargas antes de agotar espacio |

No se garantizan estos límites ni disponibilidad hasta ensayos. La retención de snapshots, información identificable, requisitos jurisdiccionales y contratos se acuerda con el responsable de datos antes de producción. Evitar bloqueo masivo de cuentas por rate limiting; configurar límites sobre fuente confiable de IP y actor. Cambios de política auditados, no desactivar mínimos críticos sin nueva evaluación.

## 9. Seguridad de aplicación, API y procesamiento

En Nginx permitir hosts conocidos, sobrescribir forwarded headers, confiar únicamente en proxies definidos, limitar cuerpo, tiempo y conexiones; redirigir HTTP a HTTPS. CSP inicial `default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'` adaptada a OIDC y dependencias de UI; `connect-src 'self'`, `img-src` y `style-src` mínimos comprobados en staging; no habilitar unsafe-eval. HSTS, nosniff, no-referrer o strict-origin-when-cross-origin según ruta, Permissions-Policy restrictiva. React renderiza texto escapado; sin dangerouslySetInnerHTML para datos de usuarios. Pydantic DTO extra forbid, tipos estrictos, límites y listas de campos editables. SQL parametrizado, sin interpolar filtros/orden. Códigos RFC 9457 sin payload, credenciales ni rutas internas. Docs OpenAPI restringidas en producción, inventario de endpoints y versiones, pruebas de contrato. No aceptar fetch de URL de usuarios; catálogo importado localmente con esquema y origen verificado. Renderer WeasyPrint con plantillas controladas, escape, recursos locales preaprobados mediante fetcher restrictivo, sin acceso a red ni archivos arbitrarios; aislamiento OS con límite CPU/memoria/tiempo. XLSX texto no confiable como tipo string, no fórmula; no permitir enlaces activos ni macros generados a partir de texto. Revalidar permiso y formato de informe en cola, antes de publicar y al descargar; eliminar resultado si actor ya no puede acceder (según política de propiedad). Usar leases y fencing para impedir que worker vencido sobrescriba estado/archivo; archivo temporal por ejecución, publicar mediante compare-and-set y limpieza.

| OWASP API Security 2023 | Aplicación en MaP-Sec | SEC |
|---|---|---|
| API1 BOLA | Autorización por objeto y jerarquía tenant | 05,06,14 |
| API2 Broken Authentication | OIDC, MFA, sesión y revocación | 01–04 |
| API3 BOPLA | DTO de entrada/salida por permiso | 05,08 |
| API4 Unrestricted Resource Consumption | Cuotas, streaming, límites de worker | 13,20 |
| API5 Broken Function Level Authorization | Permiso específico y delegación | 05,07 |
| API6 Unrestricted Access to Sensitive Business Flows | Límites, step-up, condiciones de cierre, idempotencia | 02,16,17,20 |
| API7 SSRF | No fetch arbitrario; egress limitado | 18,21,25 |
| API8 Security Misconfiguration | Hardening, TLS, no debug | 10,21,26 |
| API9 Improper Inventory Management | OpenAPI versionado y revisión de rutas | 26 |
| API10 Unsafe Consumption of APIs | Validación IdP, catálogo y futuras integraciones | 01,25 |

## 10. Integridad metodológica e histórica

El motor MMAM calcula en servidor con versiones fijadas, pesos y denominadores exactos. No recibir puntuaciones agregadas del frontend. CO no puede calificar; score 0 no es pendiente; N/A aprobado requiere razón y evaluador autorizado; exclusión de alcance no puede usarse para ocultar brecha aplicable. Cambios de objetivos invalidan aprobación, cambios pertinentes de respuesta/evidencia invalidan suficiencia. Usar X-Revision-Version y bloqueo común, clave idempotente vinculada a actor/tenant/operación/objeto/hash. Revalidar estado, pertenencia, permiso y condiciones de cierre dentro de la misma transacción. Snapshot único, resultados y auditoría atómicos; rectificaciones generan nueva revisión DRAFT sin sobrescribir la anterior. Revisión cerrada no se recalcula con metodología nueva. Hash canónico del snapshot (esquema versionado y serialización determinista) detecta corrupción accidental; anclaje o firma con clave separada y copia externa es mejora para detectar manipulación privilegiada. No afirmar inmutabilidad contra DBA/host; respaldos protegidos y acceso de mantenimiento auditado. Todo N/A y SELF_DECLARED no cierran formalmente hasta política aprobada. No confundir GPI con criticidad de riesgo.

## 11. Registro de amenazas STRIDE

S = suplantación; T = manipulación; R = repudio; I = divulgación; D = denegación de servicio; E = escalada. Método de priorización interno: probabilidad P (1 rara, 2 improbable, 3 posible, 4 probable, 5 frecuente); impacto I (1 menor, 2 limitado, 3 significativo, 4 grave, 5 severo, incluido cross-tenant, credenciales o integridad histórica). Riesgo = P×I; 1–4 bajo, 5–9 medio, 10–16 alto, 17–25 crítico. No es CVSS ni GPI. Valor inherente hipotético antes de controles; objetivo residual estimado si se verifican controles, no riesgo residual medido. Impacto se conserva para exposición/compromiso; solo se reduce con evidencia de limitación real. Toda amenaza está ABIERTA hasta verificación. Las amenazas de alto impacto requieren revisión aunque su probabilidad residual sea baja. Riesgos críticos/altos no aceptados por defecto; no liberar con ellos sin tratamiento y revisión formal, y nunca exceptuar aislamiento, autenticación, integridad del cierre o protección de archivos.

| ID | STRIDE | Frontera | Amenaza | Activo | P×I inicial | Objetivo residual | SEC | Responsable | Verificación |
|---|---|---|---|---|---|---|---|---|---|
| TH-01 | S | TB-01/02 | Suplantación por credenciales comprometidas | A-04/05 | 4×5=20 | 1×5=5 | 01,02,03 | IAM | Callback y MFA negativo |
| TH-02 | S | TB-02/03 | Confusión de issuer o sesión OIDC | A-05 | 3×5=15 | 1×5=5 | 01,03 | IAM | Issuer/nonce/estado inválido |
| TH-03 | S | TB-03 | Identidad de worker o job no auténtico | A-07/09 | 3×5=15 | 1×5=5 | 05,17,21 | Worker | Lease y contexto inválidos |
| TH-04 | T | TB-06 | Modificar calificación sin autoridad | A-06 | 4×5=20 | 1×5=5 | 05,08,16 | Assessments | CO no califica |
| TH-05 | T | TB-06 | Alterar snapshot cerrado | A-08 | 3×5=15 | 1×5=5 | 16,19,24 | DB | Runtime no modifica snapshot |
| TH-06 | T | TB-08 | Sustituir archivo tras escaneo | A-07 | 3×5=15 | 1×5=5 | 13,14,17 | Evidence | Hash no coincide |
| TH-07 | T | TB-03 | Cierre concurrente o reintento duplicado | A-08 | 4×4=16 | 1×4=4 | 16,17 | Assessments | Un snapshot único |
| TH-08 | T | TB-03 | Importar instrumento manipulado | A-01/08 | 3×5=15 | 1×5=5 | 25 | Catalog | Paquete inválido rechazado |
| TH-09 | T | TB-07 | Artefacto de release adulterado | A-12 | 3×5=15 | 1×5=5 | 22,26 | DevSecOps | Firma/digest no aprobado |
| TH-10 | R | TB-06 | Negar modificación de respuesta | A-06/10 | 3×4=12 | 1×4=4 | 16,19 | Audit | Actor y versión registrados |
| TH-11 | R | TB-05 | Eliminar o alterar auditoría | A-10 | 3×5=15 | 1×5=5 | 19,24 | Audit | UPDATE/DELETE denegados |
| TH-12 | I | TB-06 | Acceso a objeto de otro tenant | A-06/07/08 | 4×5=20 | 1×5=5 | 05,06,14 | API/DB | A no accede a B |
| TH-13 | I | TB-06 | Contexto de tenant filtrado por pool | A-06/07 | 3×5=15 | 1×5=5 | 06 | DB | Rollback y reuse sin fuga |
| TH-14 | I | TB-06 | Campos sensibles en dashboard/exportación | A-06/09 | 4×5=20 | 1×5=5 | 05,08,18 | API | EX sin evidencia detallada |
| TH-15 | I | TB-03 | Sesiones o secretos en logs | A-05/10 | 3×5=15 | 1×5=5 | 03,12,19,23 | Infra | Logs sin tokens/payload |
| TH-16 | I | TB-04 | Acceso directo a storage o backup | A-07/11 | 4×5=20 | 1×5=5 | 11,14,21,24 | Infra | Sin ruta pública/restore controlado |
| TH-17 | I | TB-06 | Descarga tras revocación de membresía | A-07/09 | 4×5=20 | 1×5=5 | 03,05,14,18 | API | Revocar antes de descarga |
| TH-18 | I | TB-08 | Fetch no autorizado durante renderizado | A-03/05/09 | 3×5=15 | 1×5=5 | 18,21 | Reporting | Renderer sin acceso a red/archivos arbitrarios |
| TH-19 | I | TB-05 | Restauración resucita archivos purgados | A-07/11 | 3×4=12 | 1×4=4 | 15,24 | Operador | Reaplicar tombstones antes de servir |
| TH-20 | D | TB-01/03 | Abuso de cargas o generación de informes | A-07/09 | 4×4=16 | 2×4=8 | 13,17,20 | Infra | Cuotas y backpressure |
| TH-21 | D | TB-08 | Archivo hostil agota scanner/renderer | A-07/09 | 4×4=16 | 2×4=8 | 13,18,20,21 | Worker | Timeout fail closed |
| TH-22 | D | TB-05 | Pérdida o indisponibilidad de host único | A-06/07/08 | 3×5=15 | 2×5=10 | 23,24 | Operador | RPO/RTO probado; riesgo de host único permanece |
| TH-23 | D | TB-03 | IdP o scanner indisponible | A-04/07 | 3×4=12 | 2×4=8 | 01,03,13,23 | Operador | No bypass; recuperación controlada |
| TH-24 | E | TB-06 | Escalada de rol o autodelegación | A-04/06 | 4×5=20 | 1×5=5 | 05,07 | IAM | OA no otorga rol global |
| TH-25 | E | TB-03 | Inyección o asignación masiva | A-06/08 | 4×5=20 | 1×5=5 | 06,08 | API | DTO y SQL seguros |
| TH-26 | E | TB-01 | XSS en texto de evidencia | A-05/06 | 4×5=20 | 1×5=5 | 04,09 | Frontend | Texto escapado/CSP |
| TH-27 | E | TB-01 | Mutación CSRF con sesión víctima | A-06/08 | 3×5=15 | 1×5=5 | 03,04 | API | Origen/token inválidos |
| TH-28 | E | TB-08 | Ejecución no autorizada por archivo | A-03/07 | 3×5=15 | 1×5=5 | 13,18,21 | Worker | Aislamiento y archivo de prueba |
| TH-29 | E | TB-07 | Dependencia o pipeline comprometido | A-12/05 | 4×5=20 | 2×5=10 | 12,22,26 | DevSecOps | Revisión, SBOM, CI sin secretos |
| TH-30 | E | TB-05 | Privilegio excesivo de operador/DBA | A-05/11 | 3×5=15 | 2×5=10 | 07,11,12,19,21,24 | Operador | Acceso nominal y separación; riesgo privilegiado permanece |

Cada revisión registra escenario, controles, evidencia, propietario, fecha de verificación, riesgo residual observado y aprobación con vencimiento. El riesgo de host único, compromiso de operador y supply chain sigue alto como objetivo: tratar mediante segregación, recuperación, revisión independiente y/o infraestructura redundante según criticidad. No es aceptado automáticamente. Revaluar con cada cambio de frontera, dependencia, endpoint, rol o tratamiento de datos.

## 12. Infraestructura y cadena de suministro

Docker Compose inicial, redes edge/app/data/ops y worker aislado; publicar solo 443 y 80 para redirección/ACME si necesario. Admin IdP, SSH y métricas por red de gestión/VPN. Firewall inbound deny por defecto; egress allowlist (IdP, actualización de scanner y destinos explícitos; renderer sin red); Docker Compose por sí solo no implementa todas estas políticas, verificar firewall y reglas de host. No socket Docker ni privileged en contenedores, ejecutar no root si soportado, drop capabilities, no-new-privileges, seccomp/AppArmor, root filesystem read-only con volúmenes temporales/privados mínimos, límites CPU/memoria/PIDs. Separar cuentas DB/servicio y volúmenes; backups fuera del host. Imágenes de fuentes conocidas fijadas por digest, versiones mantenidas. SSH con claves y acceso nominal; parches, permisos y hardening Linux. No exponer ClamAV, DB o Uvicorn a Internet. Separar dev/staging/prod, datos sintéticos en dev y CI, no copiar evidencia real. Configuración IaC/Compose revisada, secretos montados con permisos mínimos desde gestor o archivos fuera del repo; `.env.example` sin secretos. No asumir cifrado de secretos por Docker Compose. Nunca pasar secretos en argumentos build, env de frontend o logs. Rotación tras sospecha de exposición y según inventario; claves de backup fuera del host.

Pipeline: PR → revisión → lint/types/tests → SAST/secret scan/SCA → build reproducible o trazable → SBOM (CycloneDX/SPDX) → escaneo de imagen → pruebas integración PostgreSQL y DAST en staging autorizado → aprobación → firma/atestación → despliegue por digest verificado. Herramientas candidatas Ruff/mypy/Pytest, Bandit o Semgrep, Gitleaks, pip-audit y auditoría npm, Trivy, OWASP ZAP, Cosign. Elegir versiones y licencias compatibles, sin afirmar instalación actual. GitHub Actions permisos mínimos, acciones fijadas por commit confiable, no ejecutar PR no confiables con secretos, proteger ramas y entorno, tokens de corta vida, revisar dependencias transitivas y provenance. Bloquear secreto activo, fallos de pruebas y hallazgos explotables críticos/altos; otros hallazgos con justificación, dueño y fecha. No ignorar un fallo del scanner. Plan de vulnerabilidades propuesto: triage de crítica en 24 h, contención o corrección prioritaria; alta en 7 días, media en 30, baja en 90, ajustadas por explotación, impacto y disponibilidad de parche. No garantía de SLA sin equipo responsable. SECURITY.md con canal privado (GitHub private vulnerability reporting si habilitado), alcance, versiones soportadas, expectativa de respuesta y coordinación; no incluir evidencia de clientes en issues públicos.

## 13. Auditoría, detección e incidentes

Registrar UTC, event_id, correlation_id, actor/membresía, tenant o ámbito plataforma, acción, objeto, resultado, motivo de negocio minimizado y versión anterior/nueva cuando pertinente; identidad de servicio para jobs. Auditar login/logout, cambios roles, accesos denegados sensibles, cambios scope/score/NA/objetivo, evidencia/descargas/validación/purga, cierres/rectificaciones, publicación catálogo, exportaciones, cambios políticas, backup/restore y acciones administrativas. No registrar tokens, cookies, password, cuerpo de evidencia, claves, callback query, secretos ni texto libre sensible; IP minimizada y retención aprobada. Eventos de mutación crítica en transacción con datos; si auditoría obligatoria falla, rollback. Eventos de denegación en transacción separada/telemetría protegida; no perderlos por rollback. Runtime append-only (sin UPDATE/DELETE), proceso de retención limitado y auditado; exportación remota protegida para detectar tampering privilegiado; integridad no equivale a no repudio legal. Sincronizar relojes. No publicar métricas de tenants ni etiquetas de alta cardinalidad con PII.

| Alerta inicial (propuesta) | Acción |
|---|---|
| Acceso cross-tenant denegado reiterado (5 en 5 min por actor) | Investigar patrón y sesiones; no bloquear tenant completo automáticamente |
| Cambio de rol global, purga o nueva política | Avisar a responsable y revisar autorización |
| Archivo malicioso o escaneo fallido repetido | Mantener cuarentena, revisar scanner y firmas |
| Cola acumulada, p95 >3 s sostenido o disco >85% | Reducir carga y revisar capacidad |
| Backup vencido >24 h o restore fallido | Escalar, no declarar recuperación garantizada |
| Integridad de snapshot/archivo incorrecta | Bloquear acceso afectado, preservar evidencia e investigar |
| Error crítico de auditoría | Detener mutación afectada, notificar |

Respuesta basada en NIST SP 800-61 Rev.3: preparación (dueños, contactos, inventario y ejercicios), detección/análisis (clasificar, delimitar tenants y preservar logs), contención (revocar sesiones, restringir accesos, aislar componente), erradicación (corregir raíz y rotar secretos), recuperación (restore seguro y validación), comunicación a responsables afectados conforme política/obligaciones, lecciones aprendidas. No publicar datos reales en repositorio. Declarar severidad y contacto de incidentes antes de producción. Ejercicio tabletop de fuga multi-tenant y pérdida de host previo a estable. Sin capacidades de respuesta 24/7 garantizadas en un proyecto individual.

## 14. Continuidad y recuperación

Conservar RPO 24 h y RTO 4 h del SAD como objetivos, no resultados. Backups diarios coordinados de DB MaP-Sec, DB/config IdP, objetos y manifiesto de hashes, políticas, configuración y claves bajo custodia separada. Capturar punto consistente: congelar escrituras temporalmente o usar procedimiento de snapshot/manifiesto y reconciliación que garantice correspondencia DB-archivos; incluir jobs/leases sin reanudar procesos obsoletos. Cifrar, mantener copia fuera del host con retención protegida y cuenta diferente; verificar integridad. Prueba trimestral propuesta en entorno aislado: recuperar claves/DB/IdP/storage, verificar tenant y hashes, invalidar sesiones previas, revalidar scanner, reconciliar jobs, reaplicar purgas y holds, medir tiempo y pérdida máxima, abrir tráfico solo tras aceptación. Disponibilidad 99.5% mensual es objetivo del SRS, un host no garantiza continuidad ante fallo; RTO 4 h por sí solo puede exceder el presupuesto de indisponibilidad mensual. Para despliegue que exige alta disponibilidad definir redundancia en 12 y revisar capacidad.

## 15. Pruebas de seguridad y trazabilidad

| ID | Escenario de verificación | Controles | Referencia previa |
|---|---|---|---|
| SEC-T01 | OIDC state/nonce/issuer incorrecto y replay, MFA insuficiente | 01,02 | API-T01, US-001 |
| SEC-T02 | Cookie rotada, expirada, revocada y logout con IdP caído | 03 | US-002,041 |
| SEC-T03 | Mutación con CSRF/origen inválido | 04 | API-T02 |
| SEC-T04 | Dos tenants, todos los endpoints de objetos y relaciones | 05,06,14 | API-T03, US-003 |
| SEC-T05 | CO no califica, OA no escala, SA sin membresía, EX sin detalle | 05,07,08 | API-T04,20, US-007,013 |
| SEC-T06 | RLS con rol real, pool, rollback, contexto ausente, FK cruzada | 06 | DB-T, EN-002 |
| SEC-T07 | DTO extra, tipo inválido, filtro no admitido | 08 | API-T05,19 |
| SEC-T08 | Texto hostil en React y reportes, CSP | 09,18 | US-042,031 |
| SEC-T09 | Headers, TLS, host y forwarded headers | 10 | EN-008 |
| SEC-T10 | Secretos ausentes de repo/logs; rotación y AEAD alterado | 11,12 | EN-008 |
| SEC-T11 | Archivo de prueba EICAR autorizado en entorno aislado; MIME discordante, límite y scanner no disponible | 13 | API-T09, US-016 |
| SEC-T12 | Descarga no autorizada, vínculo retirado o hash no coincide | 14 | US-036, API-T09,15 |
| SEC-T13 | Purga legal hold, vínculo compartido, restore con purga | 15,24 | API-T18, US-044 |
| SEC-T14 | Cierre sin evidencia vigente/objetivo, N/A pendiente y concurrencia | 16 | API-T10,12, US-026 |
| SEC-T15 | Replay clave idempotente y worker vencido | 17 | API-T08,24 |
| SEC-T16 | PDF sin acceso remoto/local arbitrario; XLSX texto no fórmula; revocación durante job | 18 | API-T15,23, US-031,043 |
| SEC-T17 | Auditoría no mutable por runtime y rollback de evento obligatorio | 19 | US-034, EN-002 |
| SEC-T18 | Rate limits, cuota atómica, saturación y equidad tenant | 20 | EN-009 |
| SEC-T19 | Puertos privados, no root/privileged, egress y secretos | 21 | EN-008 |
| SEC-T20 | CI bloquea hallazgo y release no verificado | 22,26 | EN-003,008 |
| SEC-T21 | Alerta y ejercicio de incidente | 23 | EN-007 |
| SEC-T22 | Restauración coordinada y tiempos medidos | 24 | EN-007 |
| SEC-T23 | Catálogo alterado/incompleto, versión publicada inmutable | 25 | API-T21, US-008 |
| SEC-T24 | Matriz ASVS aplicable con evidencia y revisión independiente | 26 | EN-008 |

Estrategia de ASVS: importar catálogo oficial 5.0.0 con identificadores `v5.0.0-x.y.z`, clasificar aplicabilidad L1+L2 y requisitos L3 seleccionados; vincular requisito a SEC, endpoint/componente, prueba, resultado, evidencia, revisor y motivo de N/A. El mapeo aquí es temático, no inventa IDs ASVS ni equivale a verificación exhaustiva. Preparar matriz completa al concretar documento 10 y arquitectura implementada. Pruebas automáticas no reemplazan revisión de lógica, RBAC, amenazas y configuración real. RNF del SRS deben reconciliarse a nivel de subrequisitos (el archivo SRS completo no está disponible como tal en el material consultado; se usaron referencias del backlog y arquitectura). 

## 16. Release gates y planificación

| Milestone | Controles a incorporar | Gate |
|---|---|---|
| 0.1.0 | SEC-01–12,19,21,22,25 (base y catálogo) | Aislamiento, sesiones, CI, roles y catálogo de prueba seguros |
| 0.2.0 | SEC-13–17,20 (evidencia/respuesta/motor) | Cuarentena, RLS en tablas nuevas, concurrencia y acceso a evidencias |
| 0.3.0 | SEC-05,08,09,16 (analítica/recomendaciones) | Resultados y agregados autorizados, sin XSS ni fugas |
| 0.9.0 | SEC-15–19,23,24 (cierre, informes, retención, operación) | Cierre inmutable para runtime, exportación segura, restore e incidentes ensayados |
| 1.0.0 | SEC-26 y revalidación integral de todos los controles | ASVS aplicable revisado, sin bloqueantes, riesgos residuales aprobados, piloto metodológico |

No usar estos hitos para posponer controles transversales: cada ruta o tabla nueva nace protegida y probada. EN-002/003/005/006/007/008/009 son bases del backlog; estimar alcance adicional tras refinamiento. La revisión independiente, el instrumento 03.1 (106 rúbricas) y la validación MMAM siguen siendo gates de uso profesional. Un piloto con datos sintéticos no acredita producción segura.

## 17. Decisiones pendientes y límites

Propuestas nuevas: ASVS L2, STRIDE con P×I, tiempos de sesión y step-up, cuotas/allowlist y retención, perfiles de cifrado y claves, controles de release, alertas y escalamiento. Revisar con dueño de producto y operador. Resolver delegación y bootstrap de roles, autoridad de aprobación/cierre independiente, retención histórica y obligaciones de datos, revocación IdP, política de acceso de auditor, criterios de cierre todo N/A, formato de importación y disponibilidad real. Actualizar DBD/API para grants de DB, roles de job, eventos de auditoría, versiones de configuración, holds/tombstones, claves idempotentes globales, huellas de suficiencia, revocación de sesión y controles de descarga. El modelo no protege por sí solo contra un root/DBA comprometido, no garantiza borrado de copias externas ni alta disponibilidad. Registro de amenazas inicial sujeto a revisión; ninguna prueba ejecutada ni control implementado. No se publicó en GitHub.

## 18. Referencias externas

- OWASP ASVS 5.0.0: https://asvs.owasp.org/
- OWASP API Security Top 10 2023: https://api-security.owasp.org/editions/2023/en/0x11-t10/
- OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- STRIDE: https://learn.microsoft.com/en-us/archive/msdn-magazine/2008/july/security-briefs-reinvigorate-your-threat-modeling-process
- OAuth 2.0 Security BCP RFC 9700: https://www.rfc-editor.org/rfc/rfc9700.html
- PostgreSQL RLS: https://www.postgresql.org/docs/current/ddl-rowsecurity.html
- NIST SSDF SP 800-218 v1.1: https://csrc.nist.gov/pubs/sp/800/218/final
- NIST SP 800-61 Rev.3: https://csrc.nist.gov/pubs/sp/800/61/r3/final

Siguiente documento: `docs/10-testing-strategy.md` (pruebas unitarias, integración, contrato, E2E, seguridad, rendimiento, recuperación y validación MMAM).
