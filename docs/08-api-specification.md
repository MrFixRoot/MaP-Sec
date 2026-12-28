# 08 — MaP-Sec: API Specification (APISD)

| Atributo | Valor |
|---|---|
| ID | MAP-SEC-API-001 |
| Versión documental | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto | MaP-Sec 1.0.0 |
| Contrato | OpenAPI 3.1.1, API v1 |
| Ruta | `docs/08-api-specification.md` |
| Anexo | `docs/api/openapi.yaml` |
| Dependencias | SRS, METH, SAD, DBD, UCS, USBS |

## 1. Alcance y arquitectura

REST JSON sobre HTTPS, React/Vite/TypeScript, Nginx, FastAPI/Pydantic, SQLAlchemy/PostgreSQL, Keycloak OIDC/BFF, almacenamiento privado y worker del monolito modular. Riesgos, planes de mejora, IA, tokens para integraciones externas y webhooks quedan fuera de v1. Los 40 US funcionales v1 tienen rutas asociadas; no equivale a cobertura de todos los subrequisitos ni a funcionalidad implementada. El contrato OpenAPI adjunto define operaciones y DTO preliminares, no expone ORM ni columnas de persistencia. El paquete de importación de instrumento debe especificarse con 03.1. Las rutas son relativas a `/api/v1` y el servidor se configura por despliegue; no se presupone dominio existente.

```mermaid
flowchart LR
 Browser[React SPA] -->|HTTPS cookie y CSRF| Nginx
 Nginx --> BFF[FastAPI BFF y REST]
 BFF <-->|OIDC| IdP[Keycloak]
 BFF --> DB[(PostgreSQL y RLS)]
 BFF --> MMAM[Motor MMAM puro]
 BFF --> Store[Almacenamiento privado]
 DB --> Worker[Worker]
 Worker --> Store
 Worker --> Scanner[ClamAV]
```

## 2. Convenciones

Rutas plurales en inglés, kebab-case; campos JSON snake_case; estados y errores UPPER_SNAKE_CASE; UUID, fechas YYYY-MM-DD y timestamps RFC 3339 UTC. DTO de entrada con campos permitidos explícitos, tipos estrictos, longitud y rangos. Rechazar propiedades extra; no aceptar actor, tenant derivado, hash, estado final, campos de aprobación ni score calculado como asignación masiva. `null` significa ausencia explícita y campo omitido en PATCH significa no cambiar. Puntuaciones enteras 0–5; números decimales de indicadores se envían como cadenas con dos decimales, redondeo de presentación según MMAM (confirmar regla de empate antes de producción); numeradores y denominadores exactos y clasificación previa al redondeo. No usar porcentajes como cumplimiento oficial. `GET` es lectura de negocio; `POST` crea o ejecuta transición; `PUT` reemplaza representación editable; `PATCH` cambios permitidos; `DELETE` retira asociación sin destruir historia. Cambios incompatibles requieren versión mayor de API. Mantener versiones de metodología, framework, instrumento, snapshot y API separadas. `Cache-Control: no-store` para información autenticada y descargas. `X-Request-ID` generado/validado por servidor, devuelto y correlacionado con auditoría; no aceptar como identidad. `Accept-Language: es|en` para mensajes; códigos estables.

## 3. Identidad, autorización y tenant

Authorization Code + PKCE S256, state, nonce, callback registrado y validación de issuer, audience, firma, expiración y nivel de autenticación. Estado de autenticación de un uso, redirects de retorno en allowlist local y sin open redirects. Backend mantiene tokens del IdP; cookie opaca `__Host-mapsec_session`, Secure, HttpOnly, Path=/, sin Domain, SameSite=Lax para callback GET de navegación superior; rotar al autenticar y revocar localmente al cerrar. MFA obligatorio SA/OA/EV según SAD; revocar acceso y comprobar membresías/roles vigentes en cada solicitud. Recuperación exclusivamente en IdP. No emitir JWT a React ni aceptar contraseñas en API. El GET de login/callback es excepción de protocolo a lecturas sin mutación de negocio. El logout es POST con CSRF; después de revocación local puede iniciar navegación federada segura definida en diseño 09, aun si IdP falla.

CSRF de sesión obtenido de GET /auth/session; header X-CSRF-Token obligatorio en POST/PUT/PATCH/DELETE autenticados; verificar Origin y política same-origin (no confiar solo en SameSite). CORS deshabilitado en despliegue same-origin, lista estricta en desarrollo. No exponer detalles de sesión en logs; las cookies y CSRF no se incluyen en auditoría. Timeouts y política de sesiones se fijan en 09.

Todas las rutas de negocio tenant incorporan `/organizations/{organization_id}`; se selecciona en UI mediante GET /organizations y GET /organizations/{organization_id}/context, sin estado de tenant global mutable en sesión. Evita interferencias entre pestañas. Backend verifica membresía activa, permiso, asignación, jerarquía completa org→assessment→revision→unit→link y estado antes de operar. Contexto RLS transaccional establecido desde autorización del servidor, nunca por confiar en ID de la ruta. SA administra instancia sin acceso implícito a contenido; OA no lee evidencias por defecto; EV asignado califica y valida; CO solo aporta y solicita N/A; AU lectura; EX agregados ejecutivos. Permisos x-permission son identificadores propuestos, no enforcement automático por OpenAPI. Administradores delegan solo roles permitidos; verificación de identidad y aprovisionamiento IdP requieren workflow seguro. Sin pertenencia o sin visibilidad del recurso, 404; 403 para acción prohibida sobre recurso visible o CSRF; 401 si no sesión. Evitar enumeración de datos. Endpoints operativos no devuelven detalles de infraestructura; readiness restringido a red operativa y health público solo estado mínimo.

## 4. Catálogo de operaciones

Prefijos abreviados: O=`/organizations/{organization_id}`; A=O+`/assessments`; R=A+`/{assessment_id}/revisions/{revision_id}`; U=R+`/units/{unit_id}`. Las rutas completas están en YAML. Idempotency-Key obligatorio en operaciones marcadas I; X-Revision-Version en V; L indica paginación. US primarios se vinculan a UC de igual número para 001–036; 041→002, 042→013, 043→031, 044→036. El esquema no permite operaciones de v2.

| Módulo | Método | Ruta relativa | operationId | Permiso propuesto | US | Control | Éxito |
|---|---|---|---|---|---|---|---|
| Auth | GET | `/auth/login` | `startLogin` | `public` | 001 | PR | 302 |
| Auth | GET | `/auth/callback` | `completeLogin` | `oidc_transaction` | 001 | PR | 302 |
| Auth | GET | `/auth/recovery` | `recoverAccess` | `public` | 041 | PR | 302 |
| Auth | GET | `/auth/session` | `getSession` | `session` | 001 | — | 200 |
| Auth | POST | `/auth/logout` | `logout` | `session` | 002 | — | 204 |
| Auth | GET | `/me/preferences` | `getPreferences` | `session` | 035 | — | 200 |
| Auth | PUT | `/me/preferences` | `setPreferences` | `session` | 035 | — | 200 |
| Organizations | GET | `/organizations` | `listOrganizations` | `organizations.visible` | 003,004 | L | 200 |
| Organizations | POST | `/organizations` | `createOrganization` | `platform.organizations.manage` | 004 | I | 201 |
| Organizations | GET | `O` | `getOrganization` | `organization.read` | 003 | — | 200 |
| Organizations | PATCH | `O` | `updateOrganization` | `platform.organizations.manage` | 004 | — | 200 |
| Organizations | GET | `O/context` | `getOrganizationContext` | `membership.active` | 003 | — | 200 |
| Organizations | GET | `O/departments` | `listDepartments` | `departments.read` | 005 | L | 200 |
| Organizations | POST | `O/departments` | `createDepartment` | `departments.manage` | 005 | I | 201 |
| Organizations | PATCH | `O/departments/{department_id}` | `updateDepartment` | `departments.manage` | 005 | — | 200 |
| IAM | GET | `/admin/users` | `listIdentities` | `platform.identities.manage` | 006 | L | 200 |
| IAM | POST | `/admin/users` | `registerIdentity` | `platform.identities.manage` | 006 | I | 201 |
| IAM | PATCH | `/admin/users/{user_id}` | `updateIdentity` | `platform.identities.manage` | 006 | — | 200 |
| IAM | PUT | `/admin/users/{user_id}/roles` | `setPlatformRoles` | `platform.roles.delegate` | 007 | — | 200 |
| IAM | GET | `/roles` | `listRoles` | `roles.visible` | 007 | L | 200 |
| IAM | GET | `O/memberships` | `listMemberships` | `memberships.manage` | 006 | L | 200 |
| IAM | POST | `O/memberships` | `createMembership` | `memberships.manage` | 006 | I | 201 |
| IAM | PATCH | `O/memberships/{membership_id}` | `updateMembership` | `memberships.manage` | 006 | — | 200 |
| IAM | PUT | `O/memberships/{membership_id}/roles` | `setMembershipRoles` | `roles.delegate` | 007 | — | 200 |
| Catalog | GET | `/frameworks` | `listFrameworks` | `catalog.read` | 009 | L | 200 |
| Catalog | GET | `/frameworks/{framework_id}/versions` | `listFrameworkVersions` | `catalog.read` | 009 | L | 200 |
| Catalog | GET | `/framework-versions/{framework_version_id}/outcomes` | `listOutcomes` | `catalog.read` | 009 | L | 200 |
| Catalog | GET | `/instrument-versions` | `listInstrumentVersions` | `catalog.read` | 009 | L | 200 |
| Catalog | GET | `/instrument-versions/{instrument_version_id}/questions` | `listQuestions` | `catalog.read` | 009 | L | 200 |
| Catalog | POST | `/admin/catalog/imports` | `importCatalog` | `platform.catalog.manage` | 008 | IM | 201 |
| Catalog | POST | `/admin/instrument-versions/{instrument_version_id}/publish` | `publishInstrument` | `platform.catalog.publish` | 008 | I | 200 |
| Catalog | POST | `/admin/instrument-versions/{instrument_version_id}/retire` | `retireInstrument` | `platform.catalog.publish` | 008 | I | 200 |
| Assessments | GET | `A` | `listAssessments` | `assessment.read` | 010,012 | L | 200 |
| Assessments | POST | `A` | `createAssessment` | `assessment.create` | 010 | I | 201 |
| Assessments | GET | `A/{assessment_id}` | `getAssessment` | `assessment.read` | 012 | — | 200 |
| Assessments | GET | `A/{assessment_id}/revisions` | `listRevisions` | `revision.read` | 012,028 | L | 200 |
| Assessments | GET | `R` | `getRevision` | `revision.read` | 012 | — | 200 |
| Assessments | PUT | `R/scope` | `setScope` | `revision.scope.edit` | 010 | V | 200 |
| Assessments | GET | `R/assignments` | `listAssignments` | `assignment.manage` | 011 | L | 200 |
| Assessments | POST | `R/assignments` | `createAssignment` | `assignment.manage` | 011 | VI | 201 |
| Assessments | DELETE | `R/assignments/{assignment_id}` | `revokeAssignment` | `assignment.manage` | 011 | V | 204 |
| Assessments | POST | `R/start` | `startAssessment` | `revision.start` | 012 | VI | 200 |
| Assessments | GET | `R/units` | `listUnits` | `unit.read` | 012,013 | L | 200 |
| Assessments | GET | `U` | `getUnit` | `unit.read` | 013 | — | 200 |
| Assessments | GET | `U/response` | `getResponse` | `unit.response.read` | 013 | — | 200 |
| Assessments | PUT | `U/response` | `setResponse` | `unit.score` | 013 | V | 200 |
| Assessments | GET | `U/response/history` | `listResponseHistory` | `unit.history.read` | 013 | L | 200 |
| Assessments | POST | `U/observations` | `createObservation` | `unit.contribute` | 042 | VI | 201 |
| Assessments | GET | `U/observations` | `listObservations` | `unit.observation.read` | 042 | L | 200 |
| Assessments | POST | `U/na-requests` | `requestNA` | `unit.na.request` | 014 | VI | 200 |
| Assessments | POST | `U/na-decision` | `decideNA` | `unit.na.resolve` | 015 | VI | 200 |
| Assessments | POST | `U/na-withdrawal` | `withdrawNA` | `unit.na.request` | 014 | VI | 200 |
| Assessments | GET | `U/target` | `getTarget` | `unit.target.read` | 019 | — | 200 |
| Assessments | PUT | `U/target` | `setTarget` | `unit.target.edit` | 019 | V | 200 |
| Assessments | POST | `U/target/approve` | `approveTarget` | `unit.target.approve` | 019 | VI | 200 |
| Evidence | GET | `U/evidence-links` | `listEvidenceLinks` | `unit.evidence.read` | 016,036 | L | 200 |
| Evidence | POST | `U/evidence` | `createEvidence` | `unit.evidence.attach` | 016 | VIM | 201 |
| Evidence | POST | `U/evidence-links` | `linkEvidence` | `unit.evidence.attach` | 016 | VI | 201 |
| Evidence | GET | `U/evidence-links/{link_id}` | `getEvidenceLink` | `unit.evidence.read` | 036 | — | 200 |
| Evidence | GET | `U/evidence-links/{link_id}/download` | `downloadEvidence` | `unit.evidence.download` | 036 | F | 200 |
| Evidence | POST | `U/evidence-links/{link_id}/reviews` | `reviewEvidence` | `unit.evidence.review` | 017 | VI | 201 |
| Evidence | GET | `U/evidence-links/{link_id}/reviews` | `listEvidenceReviews` | `unit.evidence.read` | 017 | L | 200 |
| Evidence | POST | `U/sufficiency-reviews` | `reviewSufficiency` | `unit.sufficiency.review` | 018 | VI | 201 |
| Evidence | GET | `U/sufficiency-reviews` | `listSufficiencyReviews` | `unit.evidence.read` | 018 | L | 200 |
| Evidence | POST | `U/evidence-links/{link_id}/withdraw` | `withdrawEvidenceLink` | `unit.evidence.withdraw` | 044 | VI | 200 |
| Evidence | POST | `O/evidence/{evidence_id}/purge-requests` | `requestEvidencePurge` | `evidence.retention.manage` | 044 | I | 202 |
| Analysis | GET | `R/results` | `getResults` | `revision.results.read` | 020 | — | 200 |
| Analysis | GET | `R/gaps` | `listGaps` | `revision.gaps.read` | 021 | L | 200 |
| Analysis | PUT | `U/priority-override` | `overridePriority` | `unit.priority.override` | 021 | V | 200 |
| Analysis | GET | `R/dashboard` | `getDashboard` | `revision.dashboard.read` | 029 | — | 200 |
| Analysis | GET | `R/radar` | `getRadar` | `revision.dashboard.read` | 030 | — | 200 |
| Analysis | GET | `O/comparisons` | `compareRevisions` | `revision.compare` | 033 | — | 200 |
| Recommendations | GET | `R/recommendations` | `listRecommendations` | `revision.recommendations.read` | 022,023 | L | 200 |
| Recommendations | POST | `R/recommendations/generate` | `generateRecommendations` | `revision.recommendations.generate` | 022 | VI | 200 |
| Recommendations | POST | `R/recommendations` | `createManualRecommendation` | `revision.recommendations.edit` | 022,023 | VI | 201 |
| Recommendations | PUT | `R/recommendations/{recommendation_id}` | `editRecommendation` | `revision.recommendations.edit` | 023 | V | 200 |
| Recommendations | POST | `R/recommendations/{recommendation_id}/decision` | `decideRecommendation` | `revision.recommendations.approve` | 023 | VI | 200 |
| Lifecycle | POST | `R/submit-for-review` | `submitForReview` | `revision.submit` | 024 | VI | 200 |
| Lifecycle | POST | `R/return-for-corrections` | `returnForCorrections` | `revision.review` | 025 | VI | 200 |
| Lifecycle | GET | `R/closure-check` | `checkClosure` | `revision.finalize` | 026 | — | 200 |
| Lifecycle | POST | `R/finalize` | `finalizeAssessment` | `revision.finalize` | 026 | VI | 200 |
| Lifecycle | POST | `R/archive` | `archiveRevision` | `revision.archive` | 027 | VI | 200 |
| Lifecycle | POST | `R/rectifications` | `rectifyRevision` | `revision.rectify` | 028 | VI | 201 |
| Reporting | POST | `R/reports` | `requestReport` | `revision.report.create` | 031,043 | VI | 202 |
| Reporting | GET | `R/reports` | `listReports` | `revision.report.read` | 032 | L | 200 |
| Reporting | GET | `O/reports/{report_id}` | `getReport` | `report.read` | 032 | — | 200 |
| Reporting | GET | `O/reports/{report_id}/download` | `downloadReport` | `report.download` | 032 | F | 200 |
| Reporting | POST | `O/reports/{report_id}/retry` | `retryReport` | `report.retry` | 031,032,043 | I | 202 |
| Operations | GET | `O/jobs/{job_id}` | `getJob` | `job.read` | 044,031 | — | 200 |
| Audit | GET | `O/audit/events` | `listAuditEvents` | `audit.tenant.read` | 034 | L | 200 |
| Audit | GET | `/admin/audit/events` | `listPlatformAuditEvents` | `platform.audit.read` | 034 | L | 200 |
| Administration | GET | `/admin/settings` | `getInstanceSettings` | `platform.settings.manage` | 035 | — | 200 |
| Administration | PATCH | `/admin/settings` | `updateInstanceSettings` | `platform.settings.manage` | 035 | — | 200 |
| Administration | GET | `O/settings` | `getOrganizationSettings` | `organization.settings.manage` | 035 | — | 200 |
| Administration | PATCH | `O/settings` | `updateOrganizationSettings` | `organization.settings.manage` | 035 | — | 200 |
| Operations | GET | `/health/live` | `getLiveness` | `public` | - | P | 200 |
| Operations | GET | `/health/ready` | `getReadiness` | `internal_network` | - | P | 200 |

## 5. Respuestas, paginación y errores

Éxito: objeto directo; listas `{ "items": [...], "next_cursor": null }`. 200 lectura/acción completada, 201 creación, 202 trabajo aceptado no completado, 204 sin cuerpo, 302 redirección OIDC. 202 incluye Location de estado. No envolver binarios ni redirecciones en JSON. Las listas paginadas usan limit 25 por defecto, máximo 100; cursor opaco firmado o referenciado en servidor, ligado a tenant, actor, recurso, filtros, orden y expiración. Orden estable por clave e ID (catálogo por orden semántico, eventos por occurred_at DESC e id); no asumir snapshot entre páginas de datos mutables. Resultados de revisión cerrada son estables. Filtros iniciales: q para evaluaciones; función, estado y alcance para unidades; positive_only para brechas; intervalo/acción para auditoría. Rechazar filtros y cursores inválidos; filtrar por autorización antes de paginar, sin conteos globales. No aceptar sort libre SQL.

Errores RFC 9457 `application/problem+json`, no incluir stack traces, SQL, rutas físicas, tokens, archivos o valores confidenciales. El status HTTP coincide con status del cuerpo. Ejemplo 409:

```json
{
  "type": "urn:mapsec:problem:revision-conflict",
  "title": "Conflicto de versión",
  "status": 409,
  "code": "REVISION_VERSION_CONFLICT",
  "detail": "Recargue la revisión antes de editar.",
  "correlation_id": "00000000-0000-4000-8000-000000000099"
}
```

| HTTP | Código de aplicación orientativo | Uso |
|---|---|---|
| 400 | INVALID_REQUEST / REVISION_VERSION_REQUIRED | JSON inválido, cabecera obligatoria ausente, cursor inválido |
| 401 | AUTHENTICATION_REQUIRED | Sesión inválida o ausente; desafío de autenticación documentado por despliegue |
| 403 | FORBIDDEN / CSRF_INVALID | Operación prohibida sobre objeto visible |
| 404 | RESOURCE_NOT_FOUND | Inexistente o invisible |
| 409 | REVISION_VERSION_CONFLICT / INVALID_STATE / IDEMPOTENCY_CONFLICT / ASSESSMENT_NOT_READY | Concurrencia, estado, cierre, repetición con diferente contenido |
| 413 | FILE_TOO_LARGE | Límite proxy y backend |
| 415 | UNSUPPORTED_MEDIA_TYPE | Formato no permitido |
| 422 | VALIDATION_ERROR / RUBRIC_NOT_SATISFIED | Campos o reglas inválidas |
| 429 | RATE_LIMITED | Límite de solicitudes; Retry-After |
| 500 | INTERNAL_ERROR | Error inesperado minimizado |
| 503 | SERVICE_UNAVAILABLE | Dependencia indisponible; Retry-After cuando corresponda |

Personalizar manejadores FastAPI y proxy para los errores del contrato, incluyendo validación (no devolver valores de entrada sensibles). Redirect OIDC fallido no revela tokens; errores de red o proxy fuera de control pueden no cumplir JSON. No reintentar automáticamente 4xx salvo recargar ante conflicto.

## 6. Concurrencia, versiones e idempotencia

Se elige `X-Revision-Version` como precondición de dominio para mutaciones del agregado (incluyendo acciones, unidades, evidencias, recomendaciones, cierre e informes). No se trata de `If-Match` de un recurso HTTP: evita confundir ETag de hijo con versión del agregado. GET R devuelve lock_version y cabecera correspondiente. Mutaciones V exigen versión entera no negativa; ausente 400, desactualizada 409. Todas las operaciones que alteran contenido o suficiencia adquieren el mismo bloqueo de revisión, verifican versión y autorización bajo bloqueo, aplican mutación y auditoría en transacción, incrementan versión si cambia el agregado. En GET de resultados abiertos leer consistente y devolver revision_version. Operaciones externas técnicas que cambien suficiencia (escaneo, purga) coordinan el mismo bloqueo en revisiones editables afectadas, con orden estable; snapshots cerrados intactos. Operaciones de solo lectura, solicitud de reportes y archivo operativo no cambian contenido histórico; reportes congelan input bajo bloqueo, no requieren incrementar versión si no cambian el agregado. Para admin mutable no versionado: transacciones y constraints, PATCH solo campos permitidos; estrategia de edición concurrente de settings/roles pendiente (no prometer protección de lost update para esas entidades). No reintentar escritura obsoleta sin intervención del usuario.

Idempotency-Key aleatoria 16–128 caracteres, generada por cliente para cada intención, reutilizada al reintentar. Vincular a actor, tenant o ámbito global, operationId y recurso objetivo; hash canónico del método, ruta, parámetros, versión original, cuerpo y hash de archivo si aplica. Propuesta retención 24h, documentar límites antes de publicar. Misma clave+misma intención devuelve referencia/status original de forma segura tras revalidar acceso, incluso si versión ya cambió; distinta intención 409. Registro y efecto de negocio atómicos, concurrentes serializados por clave única; no almacenar cookies ni bytes en registro. Repetición en curso 409 con código IDEMPOTENCY_IN_PROGRESS; cliente consulta estado o reintenta con la misma clave. Workers al menos una vez, lease y compare-and-set para publicar efectos, no exactamente una vez. DBD debe extender claves idempotentes a ámbito global (no tenant ficticio) y almacenar status/ref/hash, más semántica de expiración. No reclamar que un replay preserve byte a byte representación mutable: se devuelve referencia y status original, estado actual autorizado del recurso cuando proceda.

## 7. Evaluaciones y ciclo de vida

Crear evaluación con versión publicada (no retirada para nuevos usos), período válido, alcance, responsable del tenant; materializar todas las preguntas de esa versión, respuestas PENDING solo para in_scope. Alcance DRAFT editable; exclusiones requieren motivo y aprobación antes de iniciar. Iniciar congela alcance; retorno de revisión permite corregir scores, metas y aportes, no alcance congelado. Sustitución/cancelación de borradores con alcance distinto sigue pendiente, no exponer bypass. En UNDER_REVIEW permitir decisiones de revisión autorizadas, no edición ordinaria. Revisión cerrada no se reabre. Rectificación crea nuevo DRAFT con IDs nuevos, referencia previa, razón y revalidación de objetivos/evidencias; una sola revisión editable. Reevaluación periódica crea nueva evaluación. No permitir cierre SELF_DECLARED, ni alcance con cero aplicables hasta decisión metodológica explícita. Consulta de cierre no reserva ni garantiza finalización; repetir todas las condiciones bajo bloqueo.

```mermaid
stateDiagram-v2
 [*] --> DRAFT
 DRAFT --> IN_PROGRESS: start
 IN_PROGRESS --> UNDER_REVIEW: submit-for-review
 UNDER_REVIEW --> IN_PROGRESS: return-for-corrections
 UNDER_REVIEW --> COMPLETED: finalize
 COMPLETED --> ARCHIVED: archive
```

PUT response acepta SCORED o PENDING; puntuación estricta entera 0–5 y justificación obligatoria al calificar; checks pertenecen a pregunta y niveles acumulativos. Cero confirma ausencia; desconocido PENDING. N/A solo acciones separadas: solicitud, aprobación/rechazo y retiro autorizado; no se asigna score. Solicitud en denominador ACI, aprobada fuera. No permitir PUT response para saltar decisión N/A; revisión de N/A aprobada requiere política de reapertura de unidad auditada (pendiente, no publicar bypass). CO aporta observaciones separadas, no escribe respuesta ni checks de evaluador. DBD requiere definir persistencia append-only de observaciones (tabla o entidad explícita) antes de implementar. Objetivo 0–5, importancia 1–3 cuando se prioriza, razón obligatoria si se informa importancia; modificar objetivo invalida aprobación, aprobación explícita por actor autorizado. Exclusión y aprobación del alcance necesitan campo/registro persistente que aún no está detallado en DBD.

Cierre DOCUMENTED: sin pendientes/NA_REQUESTED, rúbricas y justificaciones correctas, suficiente respaldo vigente por SCORED, metas aprobadas y autorización. Snapshot, agregados, resultados, recomendaciones aprobadas y evento auditado en una transacción; al fallo rollback. Recomendaciones no son condición de existencia si no hay brechas. El archivo solo cambia estado operativo. Historial y resultados permanecen inmutables.

## 8. Evidencias y archivos

POST U/evidence usa multipart/form-data con parte metadata application/json y file binaria opcional. Entrada sin archivo para entrevista/observación; archivo se procesa por streaming con límites de proxy/backend, extensión/MIME real y tamaño, hash SHA-256, clave opaca privada y cuarentena. No aceptar rutas, URL a recuperar por servidor, ni nombre de almacenamiento del cliente. Devuelve 201 vínculo creado; no significa escaneo completado. Metadatos y job durables; reconciliación si storage y DB divergen. Escaneo PENDING_SCAN/CLEAN/BLOCKED/SCAN_ERROR, almacenamiento QUARANTINE/AVAILABLE/PURGE_PENDING/PURGED. Descarga solo CLEAN y AVAILABLE y permiso vigente en vínculo de unidad; header Content-Disposition attachment y nosniff, sin rutas físicas, no ejecución inline. Reutilización de evidencia con permiso específico y misma organización. Validación metodológica independiente PRESENTED/UNDER_REVIEW/VALIDATED/REJECTED, con decisiones append-only. Suficiencia evalúa conjunto, huella de respuesta/checks/evidencia relevante; invalida cuando cambian entradas. Retirar vínculo solo revisión editable, no borrar historia. Purga 202 con permiso separado de lectura, política/retención/legal_hold, referencias y auditoría; no alterar snapshots, preservar disponibilidad observada al cierre. Cambios de estado técnico no sustituyen revisión humana. Límites reales, MIME allowlist y retención en 09. No permitir importar paquetes comprimidos arbitrarios ni código; importación administrativa validada por esquema del instrumento, sin fetch automático.

## 9. Indicadores y visualizaciones

MMAM puro, versionado y determinista; consulta abierta calcula desde entradas consistentes, cerrada recupera snapshot. Resultado global usa unidades calificadas, peso=1, no media simple de funciones. Campos decimales en cadenas de dos posiciones; NULL sin denominador. `scope_count` incluye solo in_scope; `scope_count=scored_count+na_count+pending_count`; NA_REQUESTED es pendiente, fuera de alcance separado; `backed_count<=scored_count`, `paired_count<=scored_count`, `positive_gap_count<=paired_count`. Distribución arreglo de seis contadores de niveles 0–5. `score_sum/score_weight_sum` = MMI; MMP = 20×MMI; ACI = 100×scored/(scope−na); EVI = 100×backed/scored; MGI = gap_sum/gap_weight_sum; GPI por unidad = brecha×importancia. Brecha positiva max(0, objetivo−actual) solo pares válidos; desconocida NULL. GPI sin importancia con brecha positiva NULL; caso brecha cero sin importancia pendiente de decisión metodológica (no convertir automáticamente). Clasificación MMAM muy bajo [0,20), bajo [20,40), intermedio [40,60), avanzado [60,80), alto [80,100], antes de redondear. Prioridad override exige razón y auditoría; confirmar bandas y autoridad, no confundir riesgo. DBD debe persistir overrides preliminares (actualmente solo unit_results cerrado). API provisional no emite Tiers ni certificación.

Radar actual/objetivo usa misma población de pares y pesos, 6 funciones, NULL para sin pares y tabla accesible. Comparación solo snapshots cerrados del mismo tenant; MEI sobre población compatible (intersección explícita si procede), NULL si incompatible. Comparability y limitaciones explícitas, no inferir mejora de rectificaciones como evolución temporal. Dashboard utiliza mismas cifras del motor. Para CO con acceso granular, usar U y sus recursos, no exponer agregado completo ni recomputar índice global sobre subconjunto sin etiqueta; agregados completos requieren permiso sobre población completa. EX recibe resumen, no detalle confidencial; dashboard top_gaps requiere permiso de detalle, de lo contrario vacío. No cache compartida entre organizaciones. Paginación de brechas y demás listas respeta autorización.

Ejemplo sintético (0,4,PENDING,NA_APPROVED, solo score 4 respaldado; sin objetivos):

```json
{"group_kind":"GLOBAL","group_code":"GLOBAL","counts":{"scope_count":4,"scored_count":2,"na_count":1,"pending_count":1,"backed_count":1,"paired_count":0,"positive_gap_count":0,"out_of_scope_count":0},"score_sum":4,"score_weight_sum":2,"gap_sum":0,"gap_weight_sum":0,"mmi":"2.00","mmp":"40.00","aci":"66.67","evi":"50.00","mgi":null,"classification":"INTERMEDIATE","distribution":[1,0,0,0,1,0]}
```

## 10. Recomendaciones e informes

Generar recomendaciones desde brechas positivas, reglas publicadas de siguiente nivel y versión de entrada; idempotencia de negocio además de header. No inventar regla faltante; propuesta manual motivada permitida, revisión humana explícita. Edición crea versión y reinicia aprobación; cambios de inputs vuelven obsoletas las anteriores. Congelar versiones aprobadas al cerrar. Nunca modifica score. Editar en IN_PROGRESS; decisiones de revisión permitidas en UNDER_REVIEW. Prioridad no representa riesgo cuantificado.

POST R/reports requiere versión esperada e idempotencia, formato PDF o XLSX (Should), locale y plantilla EXECUTIVE o TECHNICAL con permiso específico; snapshot si cerrado, input congelado si abierto, marca provisional. Respuesta 202 con Location del informe, GET estado; worker revalida permiso, renderiza con plantilla segura, actualiza READY solo tras archivo completo. Descargar bajo autorización actual, incluso si otro usuario solicitó; impedir anexos sensibles sin permiso. Reintento solo FAILED y autorizado, misma entrada congelada, nueva ejecución idempotente; reportes purgados requieren solicitud nueva. XLSX neutraliza fórmulas de texto no confiable; PDF sin ejecución ni fetch remoto. Estados QUEUED/RUNNING/READY/FAILED/PURGED. Polling inicial 2s con backoff hasta 15s, detener en estado terminal o al salir de pantalla; no tratar 202 como éxito final. Los jobs operativos no exponen leases, errores internos ni payloads. Jobs accesibles solo por autorización específica, no por UUID. No publicar endpoint de cola para workers externos.

```mermaid
sequenceDiagram
 actor UI
 participant API
 participant DB
 participant Worker
 participant Storage
 UI->>API: POST reports (version, idem, CSRF)
 API->>DB: congelar entrada y encolar
 API-->>UI: 202 Location
 Worker->>DB: reclamar y verificar permiso
 Worker->>Storage: escribir archivo privado
 Worker->>DB: confirmar READY con lease vigente
 UI->>API: GET report
 UI->>API: GET download
 API->>API: revalidar acceso
 API-->>UI: 200 attachment
```

## 11. Implementación y contrato

Estructura `backend/app/modules/<module>/presentation/router.py`, `schemas.py`, `application/use_cases/`, `domain/`, `infrastructure/`; `core/security/`, `core/errors/`, `core/database/`, `core/http/`. Router aplica autenticación, CSRF y DTO; caso de uso aplica reglas, autorización de recurso y unidad de trabajo. Modelos Pydantic estrictos, sin serializar ORM indiscriminadamente. Response models por permiso; ocultar rutas internas y secretos. El contrato YAML es referencia de diseño; una vez implementado, comparar OpenAPI generado por FastAPI con contrato revisado en CI, generar tipos TypeScript del contrato y verificar cambios incompatibles. Deshabilitar o restringir Swagger/ReDoc en producción. No confundir securitySchemes de cookie y CSRF con autenticación aplicada. Documentar capacidades por release para endpoints Should. Los permisos x-permission y x-user-stories son extensiones documentales.

## 12. Escenarios de prueba del contrato

| ID | Caso | Resultado esperado |
|---|---|---|
| API-T01 | Callback OIDC state/nonce inválidos o repetidos | Sin sesión, error seguro |
| API-T02 | Mutación sin CSRF o Origin inválido | 403, sin efecto |
| API-T03 | Tenant A con recurso B incluso si ID conocido | 404, sin fuga |
| API-T04 | CO intenta PUT response | 403 para recurso visible |
| API-T05 | Score 0 válido vs PENDING; score 6 o string | 0 contabilizado, pendiente null, inválidos 422 |
| API-T06 | N/A solicitado vs aprobado | Denominadores correctos |
| API-T07 | Cabecera de versión ausente/obsoleta | 400/409, sin cambio |
| API-T08 | Idempotency-Key repetida con cuerpo igual/distinto | misma referencia/409 |
| API-T09 | Evidencia bloqueada, error escaneo, archivo excesivo | descarga negada / 413 |
| API-T10 | Cambio de evidencia posterior a suficiencia | invalidación vigente |
| API-T11 | Datos 0,4,PENDING,N/A y 1 respaldo | MMI 2, MMP 40, ACI 66.67, EVI 50 |
| API-T12 | Cierre con metas no aprobadas, o dos cierres | 409 sin parcial / snapshot único |
| API-T13 | Rectificación | nuevo DRAFT, histórico intacto |
| API-T14 | Informe parcial y cambio posterior | entrada congelada y etiqueta provisional |
| API-T15 | Permiso revocado tras encolar/antes de descargar | revalidar, denegar |
| API-T16 | Cursor de tenant diferente o filtro distinto | rechazo sin fuga |
| API-T17 | Radar sin pares / comparación incompatible | null, no cero |
| API-T18 | Purga con legal_hold | 409 sin eliminar bytes |
| API-T19 | JSON con actor, score calculado o propiedad extra | rechazo, sin mass assignment |
| API-T20 | SA sin membresía consulta evidencias | denegado |
| API-T21 | Publicación incompleta o intento modificar publicado | rechazo y versión preservada |
| API-T22 | Respuesta de error y headers | status coincide, sin secretos |
| API-T23 | Excel con texto que parece fórmula | texto no ejecutable |
| API-T24 | Worker expirado intenta publicar | efecto rechazado, no sobrescribe |

Complementar con DB-T01–20, UCS-T01–22 y MM-T01–13. Se verificó lectura YAML, referencias internas, unicidad operationId, sintaxis JSON Schema de DTO y cobertura de IDs US de v1; no se ejecutó servidor, validador OpenAPI completo ni pruebas de integración.

## 13. Decisiones pendientes y cambios a documentos anteriores

Propuestas nuevas: rutas tenant/revisión explícitas en lugar de rutas abreviadas SAD, cabecera X-Revision-Version, decimal string de presentación, paginación cursor, códigos de permiso y errores, cookie y duración 24h de idempotencia, separación de observaciones y aprobación de objetivos. Ajustar DBD para observaciones, registro de aprobación de alcance, overrides preliminares e idempotencia global, y revisar estrategia de control de versión de recursos administrativos. El paquete de importación todavía es un archivo binario JSON con formato interno pendiente de 03.1; no es un esquema de instrumento completo. El contrato no define aún recuperación federada de logout, cancelación/sustitución de borradores, reapertura de N/A aprobada ni acceso histórico granular de auditores; acordar antes de release. El código de permisos, rangos de prioridad, redondeo de empates, GPI sin importancia, cierre todo N/A, separación de funciones, SELF_DECLARED, cuotas/retención y políticas de sesión deben aprobarse. Las rutas de lectura de catálogos históricos deben respetar acceso; importación y publicación de catálogo e instrumento requieren revisión de contenido y trazabilidad. Comparación y radar requieren revisión metodológica. Instrumento 106 rúbricas y piloto pendientes. No hay software implementado ni validado, ni publicación GitHub. Siguiente: 09-security-design.md.

## 14. Referencias

- OpenAPI 3.1.1: https://spec.openapis.org/oas/v3.1.1.html
- RFC 9457 Problem Details: https://www.rfc-editor.org/rfc/rfc9457.html
- RFC 9110 HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110.html
- Documentos internos MaP-Sec 01–07.
