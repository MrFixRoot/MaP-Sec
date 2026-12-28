# MaP-Sec — Software Architecture Document (SAD)

| Atributo | Valor |
|---|---|
| Identificador | MAP-SEC-SAD-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para aprobación |
| Producto objetivo | MaP-Sec 1.0.0 |
| Ruta | `docs/04-software-architecture.md` |
| Dependencias | MAP-SEC-SRS-001; MAP-SEC-METH-001; 03.1-assessment-instrument |

## 1. Propósito y alcance

Definir arquitectura lógica, componentes, dependencias, límites de confianza, despliegue y decisiones técnicas. El MVP comprende organizaciones, identidades, catálogo, evaluaciones, evidencias, MMAM, brechas, recomendaciones, dashboard y PDF; radar, Excel y comparación histórica son objetivos secundarios de v1.0 según SRS. Riesgos y planes de mejora integrales se reservan para v2.0; IA para v3.0; integraciones para v4.0. El diseño no implica implementación ni validación de seguridad o capacidad. No se presupone que MMAM esté científicamente validado ni que existan las 106 rúbricas completas.

## 2. Estilo y principios

Monolito modular de tres capas (presentación, aplicación y persistencia), con arquitectura hexagonal en los módulos de negocio y DDD pragmático. Un backend desplegable, una base PostgreSQL y un worker del mismo código para trabajos durables; el proveedor de identidad, proxy y almacenamiento son componentes de infraestructura, no microservicios del dominio. Separación de responsabilidades, SOLID, denegación por defecto, mínimo privilegio, seguridad y privacidad desde el diseño, trazabilidad, independencia de proveedor y reglas deterministas. Evitar CQRS completo, event sourcing, Kubernetes y mensajería distribuida en v1.0. Los comandos y consultas pueden separarse dentro del código sin duplicar bases de datos.

## 3. Contexto y contenedores (vistas inspiradas en C4)

```mermaid
flowchart LR
    U[Usuarios autorizados] -->|HTTPS| M[MaP-Sec]
    M <-->|OIDC| I[Proveedor de identidad]
    A[Operador de instancia] --> M
    M -->|Informe autorizado| U
    N[Catálogo oficial NIST] -->|Importación controlada por operador| M
```

```mermaid
flowchart TB
    B[Navegador] -->|HTTPS| P[Proxy Nginx y SPA estática]
    B <-->|Redirección OIDC| I[Keycloak o IdP compatible]
    P -->|API y sesión| A[FastAPI: monolito modular y BFF]
    P -->|Ruta IdP si local| I
    A <-->|OIDC servidor| I
    A --> D[(PostgreSQL MaP-Sec)]
    A --> S[(Almacén privado de evidencias)]
    W[Worker: mismo código backend] --> D
    W --> S
    W --> C[Inspección de archivos]
    I --> K[(Base de identidad separada)]
    D --> R[Respaldo cifrado externo]
    K --> R
    S --> R
```

El navegador accede por un origen de aplicación; no conecta directamente a PostgreSQL, worker o almacén. El IdP tiene su propio origen o ruta correctamente configurada, sus endpoints de administración restringidos. El backend usa una sesión BFF (Backend for Frontend); tokens OIDC permanecen en servidor. API y worker son procesos del mismo artefacto de backend; escalan de manera independiente si es necesario.

## 4. Stack tecnológico propuesto

| Componente | Elección | Motivo |
|---|---|---|
| Frontend | React + TypeScript + Vite | SPA autenticada, sin necesidad de SSR en MVP |
| Navegación y datos | React Router, TanStack Query | Rutas y estado de servidor |
| UI y formularios | Tailwind CSS, shadcn/ui, React Hook Form, Zod | Componentes, validación y accesibilidad a verificar |
| Gráficos e idiomas | Apache ECharts, i18next | Radar, visualizaciones, ES/EN |
| Backend | Python, FastAPI, Pydantic, Uvicorn | Contratos HTTP, validación y routers |
| Persistencia | PostgreSQL, SQLAlchemy 2, Alembic | Transacciones, restricciones, migraciones |
| Identidad | OIDC, Keycloak autoalojado como referencia, Authlib | MFA, federación y autenticación delegada |
| Evidencias | Adaptador filesystem privado, opción futura S3 compatible | Bajo costo de operación; interfaz portable |
| Inspección | ClamAV u otro motor aprobado | Cuarentena y detección; no garantiza ausencia de malware |
| Jobs | Cola durable PostgreSQL, worker Python | Sin Redis obligatorio; reintentos y recuperación |
| PDF y Excel | WeasyPrint, openpyxl | Renderizado de plantillas controladas y exportación |
| Infraestructura | Linux, Docker Compose, Nginx | Despliegue reproducible autoalojado |
| Pruebas | pytest, Vitest, Playwright | Dominio, integración y navegador |
| Calidad y CI | Ruff, mypy, ESLint, GitHub Actions, escáner de dependencias e imágenes | Verificación automatizada |

Versiones exactas se seleccionarán entre ramas mantenidas tras prueba de compatibilidad, licencias y vulnerabilidades; fijar lockfiles y digests de imágenes. No se presupone que toda edición de un producto externo sea libre ni se prescribe MinIO como dependencia. Las alternativas S3 y proveedores OIDC se validan mediante pruebas de contrato. Next.js, Redis y Celery son alternativas futuras, no requisitos del MVP.

## 5. Módulos y límites de responsabilidad

| Código | Módulo | Responsabilidad y propiedad de datos | SRS | Versión |
|---|---|---|---|---|
| MOD-01 | identity_access | Identidades externas, sesiones, membresías, roles y permisos | RF-02 | 1.0 |
| MOD-02 | organizations | Organizaciones, departamentos y alcance | RF-01 | 1.0 |
| MOD-03 | frameworks | Catálogos, versiones, resultados, instrumentos y rúbricas publicadas | RF-04, RF-17 | 1.0 |
| MOD-04 | assessments | Revisiones, unidades del alcance, respuestas, objetivos, exclusiones y cierre | RF-03, RF-05, RF-08.01 | 1.0 |
| MOD-05 | evidence | Metadatos, archivos, cuarentena, revisiones y suficiencia por unidad | RF-06 | 1.0 |
| MOD-06 | maturity | Cálculos puros MMAM, agregaciones y versiones de estrategia | RF-07 | 1.0 |
| MOD-07 | gaps | Brechas por unidad, pares comparables, importancia y prioridad | RF-08 | 1.0 |
| MOD-08 | recommendations | Reglas versionadas y sugerencias, revisión y aprobación | RF-10 | 1.0 |
| MOD-09 | analytics | Proyecciones de lectura, dashboard, radar y comparación | RF-11, RF-12, RF-15 | 1.0 |
| MOD-10 | reporting | Trabajos, plantillas, informes y metadatos de exportación | RF-14 | 1.0 |
| MOD-11 | audit | Eventos de negocio y seguridad con acceso restringido | RF-16 | 1.0 |
| MOD-12 | administration | Configuración de instancia, catálogo y preferencias, delega a módulos propietarios | RF-17 | 1.0 |
| MOD-13 | risks | Escenarios, evaluación, tratamiento y residual | RF-09 | 2.0 |
| MOD-14 | improvement | Planes, tareas y seguimiento | RF-13 | 2.0 |

El módulo assessments es propietario del snapshot de cierre y orquesta el caso de uso. Maturity y gaps son servicios puros de dominio, sin acceso directo a DB; assessments persiste sus resultados finales. Analytics consume contratos de lectura de assessments y recomendaciones; reporting consume snapshots/proyecciones autorizados, nunca recalcula por su cuenta. Audit recibe eventos estructurados; no depende de módulos funcionales. Administration es una fachada, no duplica entidades. Identity y organizations intercambian referencias por contratos; la validación de membresías usa IDs y un servicio de aplicación para evitar dependencias circulares. No se modifican tablas de otros módulos directamente desde servicios de negocio. Claves foráneas compartidas y consultas de lectura explícitas están permitidas, documentadas y acotadas.

```mermaid
flowchart TD
    UI[API / UI] --> AS[Assessments: orquestador]
    AS --> ID[Identity / Organizations]
    AS --> F[Frameworks]
    AS --> E[Evidence]
    AS --> M[MMAM: cálculo puro]
    AS --> G[Gaps: cálculo puro]
    AS --> REC[Recommendations]
    AN[Analytics] --> AS
    AN --> REC
    R[Reporting] --> AS
    R --> REC
    AS --> AU[Audit port]
    E --> AU
    R --> AU
```

## 6. Arquitectura interna hexagonal

Cada módulo relevante contiene `domain/` (entidades, invariantes, servicios puros), `application/` (casos de uso, DTO, puertos, unidad de trabajo), `infrastructure/` (repositorios, ORM, adaptadores) y `presentation/` (routers, esquemas HTTP). Dependencias de código apuntan hacia dominio; infraestructura implementa puertos, composición en `bootstrap.py`. Dominio no importa FastAPI, SQLAlchemy, Pydantic ni proveedores externos. No imponer cuatro capas a un módulo trivial si no aporta valor. No usar repositorio genérico para todas las entidades por obligación.

```mermaid
flowchart LR
    H[HTTP Router] --> U[Use case]
    U --> D[Domain]
    U --> P[Repository / Storage ports]
    A[SQLAlchemy / filesystem adapters] -. implementa .-> P
    A --> DB[(PostgreSQL / archivos)]
```

## 7. Motor MMAM y consistencia

Entradas tipadas: unidades y agrupaciones, estado, puntuación 0–5, peso positivo (1 en MVP), objetivo, importancia, respaldo suficiente revisado, versión de catálogo/instrumento/metodología. Salidas: MMI, MMP, ACI, EVI, MGI, GPI, distribución, denominadores y brechas desconocidas. MEI compara snapshots compatibles. No convertir pendientes en cero ni N/A solicitadas en exclusiones aprobadas. Excluir N/A aprobada de cobertura; cero confirmado sí cuenta. Denominadores vacíos producen null. Calcular brechas individuales positivas antes de agregarlas. La prioridad de brecha no es riesgo. Tiers independientes, sin conversión automática. Cálculo con enteros y fracciones/Decimal, precisión documentada y comparación de umbrales sin redondeo; usar racionales o comparaciones cruzadas en límites críticos. Formatear solo al presentar. Estrategias versionadas, pruebas MM-T01 a MM-T13; rúbricas y recomendaciones declarativas, sin ejecutar código cargado por usuarios. No llamar IA, reloj, red ni DB desde funciones puras. La interfaz no es fuente de puntuaciones calculadas.

Para borradores, recalcular sobre lecturas consistentes al consultar indicadores (106 unidades en instrumento previsto); si se cachea, clave por organización, revisión y versión de contenido, invalidación tras commit. Para cierre: autorizar, bloquear revisión y verificar versión esperada, comprobar estados, justificaciones, evidencia suficiente, metas y exclusiones, calcular sobre el mismo conjunto de datos, persistir snapshot, estado y evento de auditoría en una transacción. Todas las escrituras de respuestas, objetivos y revisiones de evidencia que afecten el cierre deben adquirir el mismo bloqueo de revisión y validar estado; evitar carreras. Una rectificación crea revisión nueva. Los informes finales se generan desde snapshot, no reglas actuales; las recomendaciones posteriores se versionan y no alteran informe histórico. El snapshot guarda valores, versiones, referencias de evidencia y reglas de redondeo; retención autorizada puede eliminar bytes de evidencia dejando constancia.

```mermaid
sequenceDiagram
    actor E as Evaluador
    participant A as API / caso de uso
    participant D as DB
    participant M as MMAM / Gaps
    E->>A: Finalizar revisión + versión esperada
    A->>D: Transacción, autorización y bloqueo de revisión
    A->>D: Leer alcance, respuestas, metas y evidencia
    A->>M: Datos congelados + versión
    M-->>A: Indicadores y brechas
    A->>D: Snapshot + cierre + auditoría
    D-->>A: Commit
    A-->>E: Revisión finalizada
```

## 8. API y frontend

REST JSON `/api/v1`; OpenAPI generado y revisado en CI. Rutas orientativas: `/organizations`, `/organizations/{org_id}/assessments`, `/assessments/{id}/responses/{unit_id}`, `/assessments/{id}/finalize`, `/assessments/{id}/results`, `/assessments/{id}/evidence`, `/assessments/{id}/reports`, `/reports/{id}`. Cada recurso se resuelve con organización y permiso comprobados en servidor. IDs UUID no sustituyen autorización. Paginación, filtros permitidos, fechas UTC ISO 8601, errores consistentes (400/401/403/404/409/422/429), identificador de correlación, control optimista de versión y claves de idempotencia para cierres y trabajos. No exponer campos internos ni tokens. Para recursos ajenos se puede devolver 404 consistente para evitar enumeración. Los resultados nulos se mantienen nulos. Contrato exacto en documento 08. Frontend por features, con rutas protegidas solo como UX, validación en cliente para ayuda y siempre en servidor; TanStack Query sin persistir datos confidenciales en navegador, limpiar caché al cambiar organización/sesión, i18n, tabla accesible equivalente a radar. Descargar archivos e informes por ruta autorizada.

## 9. Datos y aislamiento

Base compartida, tablas compartidas con `organization_id NOT NULL` para datos de tenant; catálogos globales publicados separados. Claves y restricciones compuestas por organización para impedir referencias cruzadas (por ejemplo, `(organization_id, assessment_id)`); UUID, índices por tenant y estado; historial append-only lógico. Una identidad puede pertenecer a múltiples organizaciones y tiene roles por membresía. Identificador IdP estable `(issuer, subject)`, no correo. Cuentas de base separadas: migración/propietario, aplicación, worker y respaldo. Aplicación y worker sin superusuario, sin BYPASSRLS y sin propiedad de tablas. RLS como defensa adicional con políticas de lectura/escritura y FORCE cuando corresponda. Contexto de tenant establecido por transacción tras autorización mediante configuración local parametrizada; ausencia de contexto deniega. Pool no conserva contexto de una operación; probar reutilización de conexiones y jobs. RLS no sustituye autorización de objeto ni protege frente a compromisos del servidor o administradores de base. Backups globales protegidos y acceso auditado. Los administradores de plataforma no acceden por defecto a contenido de tenants. Detalle ER y DDL en documento 05.

## 10. Identidad y seguridad

BFF confidencial, OIDC Authorization Code + PKCE S256, state y nonce, redirect URI exacta, verificación issuer/audience/firma/expiración y nonce según tipo de token. Tokens y refresh solo en servidor, cifrados si persistidos; cookie opaca de sesión Secure, HttpOnly, SameSite=Lax, sin Domain, rotación al autenticar, expiración inactiva y absoluta. CSRF con token y verificación de origen en mutaciones; mismo origen, CORS cerrado por defecto. Revocar sesiones MaP-Sec al desactivar usuario o retirar acceso; sincronización de revocaciones externas mediante logout/backchannel o política de revalidación y vida corta, probar SLA. MFA obligatoria para administradores y evaluadores mediante IdP y política de nivel de autenticación verificable; sin recuperación local de contraseñas en aplicación. RBAC combinado con pertenencia, asignación y estado del recurso. No confiar en roles enviados por cliente ni en encabezados de proxy no confiables. TLS 1.2+, preferir 1.3, HSTS tras configuración, CSP, límites de carga y tasa, secretos externos a imagen, rotación, cifrado de volúmenes y backups y claves separadas. Administradores de infraestructura con acceso potencial a datos se consideran roles de alta confianza y requieren controles operativos. Modelo de amenazas STRIDE, pruebas de autorización y guía OWASP ASVS en documento 09.

## 11. Evidencias y archivos

Backend genera IDs y claves opacas, valida membresía, cuota, tamaño, extensión y tipo real, calcula SHA-256 en streaming y escribe en cuarentena privada. Estado técnico PENDING_SCAN/CLEAN/BLOCKED/SCAN_ERROR separado de PRESENTED/UNDER_REVIEW/VALIDATED/REJECTED metodológico. Worker inspecciona y promueve objetos limpios; no se descargan archivos no aprobados técnicamente. No ejecutar ni renderizar documentos activos; descargar con attachment y nosniff. ClamAV actualizado y fallos de inspección bloquean acceso. Adaptador filesystem privado con rutas no derivadas de nombres proporcionados; futura interfaz S3 permite migración. Acceso por API con autorización en cada descarga; enlaces firmados solo como mejora posterior con vida corta y autorización inicial. Hash no acredita autenticidad. DB y archivos no comparten ACID: estados pendientes, claves inmutables, operaciones idempotentes, reconciliación de archivos huérfanos y limpieza controlada; respaldos coordinados, manifiestos/hash y restauración probada. Retención y eliminación autorizada preservan auditoría y limitaciones históricas. No recopilar secretos innecesarios.

## 12. Trabajos durables, informes y eventos

Cola en PostgreSQL para escaneo, PDF/Excel, limpieza y mantenimiento. API crea job junto con metadatos relevantes en transacción. Worker reclama con bloqueo de fila SKIP LOCKED en transacción breve, lease con expiración/heartbeat, intentos limitados y backoff, recuperación de jobs abandonados, estado FAILED consultable. Ejecución al menos una vez; efectos idempotentes por ID y claves deterministas, publicación de resultados con token de lease/compare-and-set para evitar escrituras de workers vencidos. Jobs contienen IDs, tenant y actor; revalidar autorización/estado al ejecutar y al descargar; tareas sistémicas con permisos explícitos. No usar BackgroundTasks como cola durable. PDF con WeasyPrint y plantillas controladas, escape, sin HTML arbitrario ni acceso de renderer a red/rutas no permitidas; Excel neutraliza fórmulas en campos de texto. Auditoría de mutaciones en misma transacción, exportación de logs protegidos y registro de accesos/denegaciones sin secretos. Eventos internos tipados; outbox futuro si se necesita entrega a consumidores externos.

## 13. Despliegue y operación

Docker Compose en Linux: `gateway` (Nginx + build estático), `api`, `worker` (misma imagen), `postgres`, `identity` (Keycloak o IdP externo), `scanner`; base de identidad separada lógica y por credenciales, puede compartir instancia física de PostgreSQL inicialmente. Un job de migración con credenciales separadas se ejecuta antes de publicar API. Solo proxy HTTPS público; servicios privados por redes internas, no publicar puertos DB/scanner; IdP público solo en endpoints requeridos. Volúmenes persistentes DB y almacenamiento, configuración y claves fuera del repo, contenedores sin privilegios, límites de recursos, health checks y reinicio controlado. Entornos dev, test, staging y prod segregados. Producción usa datos propios, pruebas datos sintéticos. Respaldo externo cifrado de DB, identidad, evidencias, claves/configuración recuperable y manifiestos; ensayos de recuperación. Monitorear p95, disponibilidad, error rate, espacio, cola, escaneo y antigüedad de backups; logs JSON con correlation ID, sin contenidos sensibles. `/health/live` y `/health/ready` con detalle interno restringido. Una sola VM es punto único de fallo; no promete 99.5 %; HA requerirá redundancia y pruebas.

## 14. Calidad, capacidad y verificación

| SRS | Objetivo | Diseño y prueba |
|---|---|---|
| RNF-01–09 | Seguridad | MFA, sesión, RLS, RBAC, cuarentena, auditoría; pruebas negativas y de aislamiento |
| RNF-10 | p95 <3 s | Prueba con 20 usuarios concurrentes, carga/infraestructura documentada |
| RNF-11 | PDF <30 s | Medir desde solicitud hasta disponible (cola incluida), informe habitual sin anexos |
| RNF-12 | 99.5 % mensual | Sonda HTTPS externa, disponibilidad medida; sin garantía en nodo único |
| RNF-13 | RPO 24 h / RTO 4 h | Backup coordinado, prueba de restauración cronometrada |
| RNF-14 | Integridad | Restricciones, bloqueo de revisión, pruebas concurrentes y transacciones |
| RNF-15 | Accesibilidad | Pruebas teclado, contraste, tabla alternativa, móvil |
| RNF-16–17 | Mantenibilidad/portabilidad | Reglas de imports, migración y despliegue limpio reproducible |
| RNF-18 | Retención | Pruebas de purga y referencias históricas, backups |
| RNF-19 | Reproducibilidad | Pruebas MM-T01–13, snapshot y versiones |
| RNF-20 | Escalabilidad | 10 organizaciones / 100 evaluaciones y carga RNF-10 |

Dimensionamiento piloto sugerido 4 vCPU, 16 GiB RAM, 100 GiB SSD iniciales ampliables, almacenamiento externo de backup; medir recursos de IdP/escáner y cuotas de evidencia. No son mínimos comprobados. CI: lint, tipos, unitarias, integración PostgreSQL real/RLS, contract tests, E2E, escaneo de secretos, SCA, imágenes y SBOM; build con dependencias fijadas, staging, migración y aprobación antes de producción. Pruebas de restauración y carga separadas. Rollback de aplicación compatible con esquema; migraciones destructivas requieren plan explícito, no restaurar DB indiscriminadamente perdiendo escrituras.

## 15. Organización del repositorio

```text
MaP-Sec/
├── README.md / LICENSE / NOTICE / SECURITY.md
├── docs/
│   ├── 01-project-definition.md
│   ├── 02-srs.md
│   ├── 03-assessment-methodology.md
│   ├── 03.1-assessment-instrument.md
│   ├── 04-software-architecture.md
│   ├── 05-database-design.md
│   └── adr/
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py
│   │   ├── bootstrap.py
│   │   ├── core/                 # config, DB, security ports, errors
│   │   ├── modules/              # identity_access, organizations, ...
│   │   │   └── assessments/
│   │   │       ├── domain/
│   │   │       ├── application/
│   │   │       ├── infrastructure/
│   │   │       └── presentation/
│   │   └── worker/
│   ├── migrations/
│   └── tests/
├── frontend/
│   ├── package.json
│   └── src/                     # app, features, shared, i18n
├── catalog/                     # source metadata, versions, instrument
├── infra/                       # nginx, containers, identity config
├── scripts/                     # seed, backup, restore
├── compose.yaml
├── compose.prod.yaml
├── .env.example                 # no secretos
└── .github/workflows/
```

## 16. ADR y evolución

| ADR | Decisión propuesta | Alternativa / costo |
|---|---|---|
| 001 | Monolito modular | Microservicios: más operación; monolito exige disciplina de límites |
| 002 | React SPA + FastAPI | Next.js: SSR innecesario para MVP |
| 003 | PostgreSQL multi-tenant + RLS | DB por tenant: mayor aislamiento operacional, mayor costo |
| 004 | OIDC + BFF, Keycloak referencia | Auth local: menos servicios, más responsabilidad criptográfica y de identidad |
| 005 | Motor puro y versionado | Cálculo en frontend/SQL disperso: inconsistencia |
| 006 | Almacenamiento privado por puerto | S3 compatible posterior; filesystem exige respaldo y volumen compartido si hay varios hosts |
| 007 | Cola durable PostgreSQL | Redis/Celery: infraestructura adicional; revisar con carga |
| 008 | Snapshots inmutables | Recalcular con reglas nuevas rompe reproducibilidad |
| 009 | Compose inicial | Kubernetes: complejidad no justificada |
| 010 | Catálogo declarativo separado | Hardcode NIST dificulta extensibilidad |

Todos los ADR permanecen propuestos. En v2 añadir risks e improvement por contratos; v3 adaptador IA optativo con autorización y minimización de datos, sugerencias no calificaciones; v4 conectores con credenciales segregadas y eventos/outbox cuando se justifique. Extraer servicios solo ante necesidad medida de escalado, aislamiento o ciclo de entrega; no convertir cada módulo en servicio automáticamente.

## 17. Riesgos y decisiones abiertas

| Riesgo / decisión | Tratamiento |
|---|---|
| Acceso entre organizaciones | RLS, claves compuestas, política de recurso y pruebas adversariales |
| Evidencia maliciosa | Cuarentena, escáner, cuotas, descarga controlada |
| Cambios de metodología | Versiones y snapshots, validación de compatibilidad |
| Cierre concurrente | Bloqueo común, control de versión y transacción |
| Desfase DB/archivos | Estados, reconciliación, backups coherentes |
| Nodo único y dependencia IdP | Monitoreo, restauración, eventual redundancia |
| Dependencias y licencias | Inventario, SBOM, versiones mantenidas, revisión de compatibilidad |
| Rúbricas incompletas | Completar documento 03.1 y validación MMAM antes de producción |

Pendiente aprobación: SPA/Vite, Keycloak y BFF, RLS, almacenamiento filesystem, cola PostgreSQL, librerías PDF/Excel, cuotas y retención, capacidad y despliegue, exigencias de MFA/revocación y revisión independiente. La arquitectura no define aún DDL, especificación final de API, diseño detallado de amenazas ni procedimiento completo de instalación: corresponden a documentos 05, 08, 09 y 12. No se ha creado código, ejecutado pruebas ni publicado repositorio. El documento 03.1 sigue pendiente y no impide diseñar la infraestructura, pero bloquea la entrega de un instrumento completo validado.

## 18. Referencias

- Documentos de proyecto 01, 02 y 03.
- C4: https://c4model.com/
- FastAPI: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- PostgreSQL RLS: https://www.postgresql.org/docs/current/ddl-rowsecurity.html
- Keycloak: https://www.keycloak.org/securing-apps/overview
- Vite: https://vite.dev/guide/build.html
- Docker Compose: https://docs.docker.com/compose/how-tos/production/
- OWASP ASVS: https://owasp.org/www-project-application-security-verification-standard/
- NIST CSF 2.0: https://doi.org/10.6028/NIST.CSWP.29
