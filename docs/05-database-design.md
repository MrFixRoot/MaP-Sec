# 05 — MaP-Sec: Database Design Document (DBD)

| Atributo | Valor |
|---|---|
| Identificador | MAP-SEC-DBD-001 |
| Versión documental | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto objetivo | MaP-Sec 1.0.0 |
| Ruta | `docs/05-database-design.md` |
| Dependencias | MAP-SEC-SRS-001, MAP-SEC-METH-001, MAP-SEC-SAD-001 |

## 1. Propósito y alcance

Diseñar el modelo conceptual, lógico y físico preliminar para PostgreSQL del monolito modular. Se conserva la identidad federada OIDC, la separación de archivos privados, el aislamiento multi-tenant, las revisiones inmutables y el cálculo determinista MMAM. La v1.0 incluye identidad, organizaciones, catálogos, evaluaciones, evidencias, resultados, recomendaciones, informes y auditoría; los riesgos y planes de mejora se diseñan conceptualmente para v2.0, sin crear tablas anticipadamente. La definición de las 106 rúbricas de NIST CSF 2.0 (instrumento 03.1) continúa pendiente. No se presenta como implementación ni como esquema ya probado.

## 2. Convenciones y principios

- PostgreSQL relacional; SQLAlchemy 2 y Alembic. Normalización objetivo 3NF en datos operativos; desnormalización intencional en snapshots cerrados.
- Nombres en inglés, snake_case, tablas plurales. UUID para entidades, smallint para niveles, bigint para tamaños, integer para contadores y versiones, numeric para magnitudes exactas, timestamptz para eventos UTC, date para períodos, text para descripciones, jsonb para documentos estructurados versionados y bytea para SHA-256 (32 bytes). No float para MMAM.
- PK identifica filas; FK protege relaciones; UQ garantiza unicidad. Cada tabla de tenant tiene organization_id UUID NOT NULL y FK a organization.organizations(id). Para entidades con id UUID PK, añadir UNIQUE(organization_id,id) cuando se referencien por tenant; cuando se necesite asegurar misma revisión, usar UNIQUE(organization_id,revision_id,id) y FK compuesta equivalente. Para tablas puente se usa PK compuesta. Los IDs se generan en servidor; las FK no sustituyen autorización.
- Salvo indicación, campos del diccionario son NOT NULL. `?` indica nullable, `[]` tipo array, `uuid`, `ts`, `int`, `smallint`, `bigint`, `bool`, `text`, `jsonb`, `numeric`, `date`, `bytea` son tipos. Todo `id` es uuid PK salvo excepción indicada. Las entidades mutables tienen created_at y updated_at ts; las append-only tienen created_at ts y no updated_at. Los eventos pueden usar occurred_at en vez de created_at. Se especifican los campos de negocio adicionales en cada fila; no duplicar los campos comunes.
- Desactivación lógica de organizaciones, membresías y usuarios. RESTRICT/NO ACTION como regla general en FK de información histórica; borrado en cascada únicamente en relaciones de borrador claramente autorizadas (no se presupone en este diseño).
- Campos de estado mediante text + CHECK y constantes del dominio, para facilitar migraciones. No aceptar transiciones arbitrarias. El diccionario especifica los valores principales, no un enum definitivo de API.
- Las reglas entre filas se implementan con FK compuestas, restricciones únicas y transacciones/servicios, más triggers de defensa en profundidad donde corresponda. Un CHECK no consulta otras tablas de manera fiable.

## 3. Esquemas

`iam` (identidad), `organization` (tenants), `catalog` (frameworks, métodos, instrumentos), `assessment` (evaluaciones y respuestas), `evidence` (metadatos y revisión), `analysis` (resultados y recomendaciones), `reporting` (exportaciones), `audit` (eventos), `system` (operaciones). `risk` e `improvement` se reservan para v2.0. Son límites lógicos, no bases de datos aisladas ni microservicios. La base del IdP se administra aparte y no se consulta directamente.

## 4. Modelo entidad-relación

### 4.1 Identidad y organizaciones

```mermaid
erDiagram
    USERS ||--o{ MEMBERSHIPS : pertenece
    ORGANIZATIONS ||--o{ MEMBERSHIPS : incorpora
    MEMBERSHIPS ||--o{ MEMBERSHIP_ROLES : recibe
    ROLES ||--o{ MEMBERSHIP_ROLES : asigna
    ROLES ||--o{ ROLE_PERMISSIONS : habilita
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : define
    USERS ||--o{ PLATFORM_ROLES : recibe
    USERS ||--o{ SESSIONS : inicia
    ORGANIZATIONS ||--o{ DEPARTMENTS : agrupa
    ORGANIZATIONS ||--o{ ASSESSMENTS : realiza
```

### 4.2 Catálogo e instrumento

```mermaid
erDiagram
    FRAMEWORKS ||--o{ FRAMEWORK_VERSIONS : publica
    FRAMEWORK_VERSIONS ||--o{ FUNCTIONS : contiene
    FUNCTIONS ||--o{ CATEGORIES : agrupa
    CATEGORIES ||--o{ SUBCATEGORIES : contiene
    METHODOLOGY_VERSIONS ||--o{ INSTRUMENT_VERSIONS : aplica
    FRAMEWORK_VERSIONS ||--o{ INSTRUMENT_VERSIONS : referencia
    INSTRUMENT_VERSIONS ||--o{ QUESTIONS : define
    SUBCATEGORIES ||--o{ QUESTIONS : evalua
    QUESTIONS ||--o{ QUESTION_PROMPTS : auxilia
    QUESTIONS ||--o{ RUBRIC_CRITERIA : exige
    QUESTIONS ||--o{ RECOMMENDATION_RULES : orienta
```

### 4.3 Evaluación, evidencias y resultados

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ ASSESSMENTS : realiza
    ASSESSMENTS ||--o{ ASSESSMENT_REVISIONS : versiona
    INSTRUMENT_VERSIONS ||--o{ ASSESSMENT_REVISIONS : fija
    ASSESSMENT_REVISIONS ||--o{ REVISION_DEPARTMENTS : delimita
    ASSESSMENT_REVISIONS ||--o{ ASSESSMENT_ASSIGNMENTS : asigna
    ASSESSMENT_REVISIONS ||--o{ ASSESSMENT_UNITS : materializa
    QUESTIONS ||--o{ ASSESSMENT_UNITS : referencia
    ASSESSMENT_UNITS ||--o| RESPONSES : califica
    ASSESSMENT_UNITS ||--o| TARGETS : objetiva
    RESPONSES ||--o{ CRITERION_CHECKS : justifica
    RESPONSES ||--o{ RESPONSE_HISTORY : registra
    ASSESSMENT_UNITS ||--o{ EVIDENCE_LINKS : sustenta
    EVIDENCE_ITEMS ||--o{ EVIDENCE_LINKS : vincula
    EVIDENCE_ITEMS ||--o| EVIDENCE_FILES : contiene
    EVIDENCE_LINKS ||--o{ EVIDENCE_REVIEWS : revisa
    ASSESSMENT_UNITS ||--o{ UNIT_REVIEWS : valida
    ASSESSMENT_REVISIONS ||--o| RESULT_SNAPSHOTS : cierra
    RESULT_SNAPSHOTS ||--o{ AGGREGATE_RESULTS : resume
    RESULT_SNAPSHOTS ||--o{ UNIT_RESULTS : detalla
    ASSESSMENT_UNITS ||--o{ RECOMMENDATIONS : genera
    RECOMMENDATIONS ||--o{ RECOMMENDATION_REVISIONS : versiona
    ASSESSMENT_REVISIONS ||--o{ REPORTS : exporta
```

## 5. Diccionario de datos — v1.0

### 5.1 Organización e identidad

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `organization.organizations` | id; code text; name text; sector text?; country_code text?; status text; deactivated_at ts? | UQ(code); ACTIVE/INACTIVE; es raíz del tenant, no tiene organization_id adicional. |
| `organization.departments` | id; organization_id; parent_id uuid?; code text; name text; status text | UQ(org,code); FK(org,parent_id) a misma tabla; impedir ciclos con servicio/triggers; desactivar sin perder historia. |
| `iam.users` | id; issuer text; subject text; email text?; display_name text; locale text; status text; deactivated_at ts? | UQ(issuer,subject); email no identifica de forma estable; locale es/en; no guardar contraseña local. |
| `iam.memberships` | id; organization_id; user_id uuid; status text; joined_at ts; revoked_at ts? | UQ(org,user_id); FK users; conservar membresía revocada como referencia histórica. |
| `iam.roles` | id; code text; name text; scope text | UQ(code); PLATFORM u ORGANIZATION. Seeds: SUPER_ADMIN, ORG_ADMIN, EVALUATOR, CONTRIBUTOR, AUDITOR, EXECUTIVE. |
| `iam.permissions` | id; code text; description text | UQ(code), permisos explícitos y versionados por migraciones. |
| `iam.role_permissions` | role_id uuid; permission_id uuid | PK(role_id,permission_id); FK roles y permissions. |
| `iam.membership_roles` | organization_id; membership_id uuid; role_id uuid; assigned_by_user_id uuid; assigned_at ts | PK(org,membership_id,role_id); FK(org,membership_id); roles solo ORGANIZATION, comprobar ámbito; registrar cambios en auditoría. |
| `iam.platform_roles` | user_id uuid; role_id uuid; assigned_by_user_id uuid; assigned_at ts | PK(user_id,role_id); roles PLATFORM solamente; sin acceso implícito al contenido tenant. |
| `iam.sessions` | id; user_id uuid; token_hash bytea; auth_level text; idp_session_id text?; token_ciphertext bytea?; key_id text?; last_seen_at ts; expires_at ts; revoked_at ts? | UQ(token_hash), hash de identificador opaco de alta entropía; tokens OIDC solo si necesarios, cifrados; clave fuera de DB; acceso restringido al servicio IAM. |

### 5.2 Catálogos globales versionados

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `catalog.frameworks` | id; code text; name text; publisher text | UQ(code). Ej. NIST-CSF. |
| `catalog.framework_versions` | id; framework_id uuid; version text; source_uri text; source_hash bytea; source_language text; imported_at ts; status text; published_at ts? | UQ(framework_id,version); DRAFT/PUBLISHED/RETIRED; conservar origen y hash del artefacto importado. |
| `catalog.functions` | id; framework_version_id uuid; code text; name_en text; name_es text?; description_en text; description_es text?; sort_order int | UQ(version,code), UQ(version,id). |
| `catalog.categories` | id; framework_version_id uuid; function_id uuid; code text; name_en text; name_es text?; description_en text; description_es text?; sort_order int | UQ(version,code), UQ(version,id); FK(version,function_id) garantiza misma versión. |
| `catalog.subcategories` | id; framework_version_id uuid; category_id uuid; code text; outcome_en text; outcome_es text?; sort_order int | UQ(version,code), UQ(version,id); FK(version,category_id). Textos ES identificados como traducciones. |
| `catalog.methodology_versions` | id; code text; version text; engine_key text; config jsonb; content_hash bytea; status text; published_at ts? | UQ(code,version); config contiene escala, pesos, límites y redondeo; esquema de config versionado y validado. |
| `catalog.instrument_versions` | id; framework_version_id uuid; methodology_version_id uuid; code text; version text; content_hash bytea; status text; published_at ts? | UQ(code,version); UQ(id,framework_version_id); vincula versiones exactas. |
| `catalog.questions` | id; instrument_version_id uuid; framework_version_id uuid; subcategory_id uuid; code text; question_es text; question_en text; applicability_guidance jsonb; weight numeric; sort_order int | UQ(instrument_version_id,subcategory_id), UQ(instrument_version_id,code), UQ(instrument_version_id,id); FK(instrument_version_id,framework_version_id) y FK(framework_version_id,subcategory_id). Una unidad principal por subcategoría; peso=1 para MMAM v0.1. |
| `catalog.question_prompts` | id; question_id uuid; code text; prompt_es text; prompt_en text; sort_order int | UQ(question_id,code); auxiliares sin peso independiente. |
| `catalog.rubric_criteria` | id; question_id uuid; level smallint; code text; criterion_es text; criterion_en text; evidence_guidance jsonb; required bool; sort_order int | level 0–5; UQ(question_id,code), UQ(question_id,id); criterios de nivel 0 confirman ausencia, no son prerrequisito de niveles superiores. |
| `catalog.recommendation_rules` | id; question_id uuid; code text; next_level smallint; action_es text; action_en text; expected_evidence jsonb; closure_criteria jsonb | UQ(question_id,code); next_level 1–5; reglas publicadas con instrumento, sin código arbitrario. |

La publicación valida la jerarquía, correspondencia con fuente, una pregunta principal por cada subcategoría prevista, rúbrica de los seis niveles, criterios mínimos coherentes y recomendaciones requeridas. Una versión publicada y sus hijos quedan inmutables; se permite retirar la versión para usos nuevos sin borrar ni modificar contenido. Correcciones/traducciones generan versión nueva. Los 106 registros son expectativa del instrumento inicial, no datos precargados en este documento. No existe una restricción global que obligue a cualquier otro framework a tener 106 subcategorías.

### 5.3 Evaluaciones y alcance

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `assessment.assessments` | id; organization_id; code text; name text; created_by_membership_id uuid | UQ(org,code); FK de membresía compuesta. Identidad lógica de una evaluación, no contiene score global mutable. |
| `assessment.assessment_revisions` | id; organization_id; assessment_id uuid; revision_no int; previous_revision_id uuid?; instrument_version_id uuid; status text; mode text; scope_description text; context jsonb; period_start date; period_end date; evaluator_membership_id uuid; lock_version int; finalized_by_membership_id uuid?; finalized_at ts? | FK(org,assessment_id); UQ(org,assessment_id,revision_no), UQ(org,id,instrument_version_id), UQ(org,assessment_id,id); FK(org,assessment_id,previous_revision_id), previa de misma evaluación; período válido; revision_no ≥1; DRAFT/IN_PROGRESS/UNDER_REVIEW/COMPLETED/ARCHIVED; mode DOCUMENTED/SELF_DECLARED; cierre formal solo DOCUMENTED; una revisión editable por evaluación (índice parcial). |
| `assessment.revision_departments` | organization_id; revision_id uuid; department_id uuid; department_name_snapshot text | PK(org,revision_id,department_id); FK compuestas a revisión/departamento; conservar denominación histórica. |
| `assessment.assessment_assignments` | id; organization_id; revision_id uuid; membership_id uuid; assignment_role text; unit_id uuid?; assigned_by_membership_id uuid; revoked_at ts? | FK tenant y revisión; unit_id si asignación granular; FK(org,revision_id,unit_id); roles EVALUATOR/CONTRIBUTOR/AUDITOR; unicidad de asignaciones activas por revisión/membresía/rol/alcance con dos índices parciales para NULL/no NULL. El rol de membresía debe permitir la asignación. |
| `assessment.assessment_units` | id; organization_id; revision_id uuid; instrument_version_id uuid; question_id uuid; in_scope bool; scope_exclusion_reason text? | UQ(org,revision_id,question_id), UQ(org,revision_id,id), UQ(org,revision_id,id,question_id); FK(org,revision_id,instrument_version_id) a revisión; FK(instrument_version_id,question_id) a catálogo. Materializar todas las preguntas de versión para documentar alcance; fuera de alcance exige razón y no admite respuesta/objetivo puntuable. |
| `assessment.responses` | id; organization_id; revision_id uuid; unit_id uuid; question_id uuid; state text; score smallint?; justification text?; comments text?; na_reason text?; na_approved_by_membership_id uuid?; na_approved_at ts?; evaluated_by_membership_id uuid?; evaluated_at ts?; row_version int | UQ(org,revision_id,unit_id), UQ(org,revision_id,id,question_id); FK(org,revision_id,unit_id,question_id) a unidad. Estado SCORED exige score 0–5, justificación, evaluador y fecha; otros score NULL; N/A solicitado/aprobado exige razón; aprobado exige aprobador y fecha; solo miembros autorizados. |
| `assessment.targets` | id; organization_id; revision_id uuid; unit_id uuid; target_score smallint; rationale text; importance smallint?; importance_rationale text?; due_date date?; approved_by_membership_id uuid?; approved_at ts? | UQ(org,revision_id,unit_id); FK compuesta a unidad; target 0–5; importance 1–3 si existe y justificación; aprobación requerida al cierre para cada SCORED; N/A aprobada no entra en comparación. |
| `assessment.criterion_checks` | id; organization_id; revision_id uuid; response_id uuid; question_id uuid; criterion_id uuid; finding text; observation text?; checked_by_membership_id uuid; checked_at ts | UQ(org,response_id,criterion_id); FK(org,revision_id,response_id,question_id) a respuesta y FK(question_id,criterion_id) a rúbrica. SATISFIED/NOT_SATISFIED/UNKNOWN. El servicio valida secuencia acumulativa y ausencia confirmada para cero; preguntas auxiliares se documentan en observaciones. |
| `assessment.response_history` | id; organization_id; revision_id uuid; response_id uuid; response_version int; state_payload jsonb; changed_by_membership_id uuid; reason text; changed_at ts | UQ(org,response_id,response_version); FK compuesta a respuesta (añadir UQ(org,revision_id,id)); append-only; registra estado/score, justificación y referencias a criterios, sin duplicar bytes de evidencia. |

La unidad es el objeto puntuable, no el archivo ni cada criterio auxiliar. Crear revisión, materializar unidades y respuestas PENDING para las unidades dentro del alcance en una transacción. Fuera de alcance no es N/A. La revocación de una asignación no elimina eventos históricos. Todas las FK de actor de tenant se resuelven por (organization_id,membership_id), nunca por user_id aislado. El cambio de una respuesta registra historial y auditoría, incrementa versión de fila y de revisión, invalida validaciones de suficiencia afectadas y usa bloqueo de revisión. Cambios de alcance posteriores al inicio requieren justificación/auditoría; no eliminar respuestas para ocultar resultados: registrar exclusión de alcance, conservar datos previos en historial y mantener invariantes de la unidad (o crear revisión nueva si ya existe respuesta calificada). Política propuesta: congelar alcance al pasar a IN_PROGRESS y exigir nueva revisión si se cambia. La lógica de rectificación copia datos a una revisión nueva con IDs nuevos; conserva la original y vuelve a validar las evidencias/objetivos antes de cerrar.

### 5.4 Evidencias

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `evidence.evidence_items` | id; organization_id; kind text; title text; description text?; source_reference text?; observed_at ts?; collected_by_membership_id uuid; retention_until date?; legal_hold bool | Tipos DOC/TEC/OBS/ENT/PRU/MET/AUD/REG (prefijo EV- en presentación). Referencias no son URLs ejecutadas por el servidor. Registro por tenant reutilizable con permiso explícito. |
| `evidence.evidence_files` | id; organization_id; evidence_id uuid; storage_key text; original_name text; media_type text; size_bytes bigint; sha256 bytea; scan_state text; storage_state text; scanned_at ts?; scanner_version text?; purged_at ts? | UQ(org,evidence_id), UQ(org,storage_key); FK(org,evidence_id); size ≥0, hash de 32 bytes; scan PENDING_SCAN/CLEAN/BLOCKED/SCAN_ERROR; storage QUARANTINE/AVAILABLE/PURGE_PENDING/PURGED; no acceso salvo CLEAN y AVAILABLE. No sobrescribir bytes bajo misma clave. |
| `evidence.evidence_links` | id; organization_id; revision_id uuid; unit_id uuid; evidence_id uuid; linked_by_membership_id uuid; relevance_note text?; withdrawn_at ts? | UQ(org,revision_id,unit_id,evidence_id); FK(org,revision_id,unit_id) y FK(org,evidence_id); enlace no autoriza acceso a otras revisiones. |
| `evidence.evidence_reviews` | id; organization_id; revision_id uuid; link_id uuid; review_no int; state text; reviewer_membership_id uuid; review_note text; reviewed_at ts | UQ(org,link_id,review_no); FK(org,revision_id,link_id) a enlace; append-only; PRESENTED/UNDER_REVIEW/VALIDATED/REJECTED. Último review determina estado; enlace nuevo sin revisión se considera PRESENTED. |
| `evidence.unit_reviews` | id; organization_id; revision_id uuid; unit_id uuid; response_version int; input_fingerprint bytea; sufficient bool; justification text; reviewer_membership_id uuid; reviewed_at ts | FK(org,revision_id,unit_id); append-only; suficiencia del conjunto de evidencias, no del archivo aislado. Huella del contenido de respuesta, checks, alcance y enlaces/revisiones relevantes, no de timestamps operativos ajenos; si cambia el contenido, la revisión deja de aplicar. |

No guardar archivos binarios grandes en PostgreSQL. Un elemento puede representar entrevista, observación o referencia sin archivo; las evidencias de ausencia pueden sustentar score 0. Los archivos se almacenan con claves opacas privadas. Si una evidencia debe corregirse, crear un nuevo elemento/archivo. Las revisiones metodológicas se asocian al vínculo con la unidad. Los metadatos compartidos con cierres se congelan; estados técnicos y retención pueden evolucionar, preservando constancia de cambios sin alterar snapshot histórico. Validar procedencia, pertinencia, vigencia, representatividad, integridad y suficiencia. Un hash comprueba integridad, no autenticidad. Evitar deduplicación global por hash para no filtrar existencia de archivos de otros tenants. La purga se coordina con retención, legal_hold y auditoría; no presupone borrar los datos inmediatamente de todos los respaldos.

### 5.5 Resultados y recomendaciones

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `analysis.result_snapshots` | id; organization_id; revision_id uuid; schema_version int; engine_key text; engine_build text; input_hash bytea; content_hash bytea; payload jsonb; finalized_at ts | UQ(org,revision_id), UQ(org,revision_id,id); FK revisión; append-only. Contiene versiones, alcance, respuestas, objetivos, criterios y referencias de evidencias/revisiones, aprobaciones y recomendaciones congeladas. Hash sobre serialización canónica documentada; no es firma digital. |
| `analysis.aggregate_results` | id; organization_id; revision_id uuid; snapshot_id uuid; group_kind text; group_code text; scope_count int; scored_count int; na_count int; pending_count int; backed_count int; paired_count int; positive_gap_count int; score_sum numeric; score_weight_sum numeric; gap_sum numeric; gap_weight_sum numeric; distribution jsonb; classification text? | UQ(org,snapshot_id,group_kind,group_code); FK(org,revision_id,snapshot_id); GLOBAL/FUNCTION/CATEGORY/SUBCATEGORY; contadores no negativos, consistencia de denominadores y distribución; group_code GLOBAL para total. Proyecciones de lectura derivadas del snapshot, inmutables. |
| `analysis.unit_results` | id; organization_id; revision_id uuid; snapshot_id uuid; unit_id uuid; current_score smallint?; target_score smallint?; gap smallint?; importance smallint?; priority_index smallint?; priority_override text?; override_reason text?; evidence_sufficient bool?; state text | UQ(org,snapshot_id,unit_id); FK(org,revision_id,snapshot_id) y FK(org,revision_id,unit_id); gap NULL si faltan datos, de lo contrario max(0,target-current); prioridad 0–15 según método; override conserva justificación y actor en payload. Para N/A o fuera de alcance, indicadores no aplican. |
| `analysis.recommendations` | id; organization_id; revision_id uuid; unit_id uuid; rule_id uuid?; generated_from_version int; status text | FK(org,revision_id,unit_id); rule_id global, verificar correspondencia con pregunta e instrumento; DRAFT/APPROVED/REJECTED/SUPERSEDED. UQ opcional parcial por unidad/regla/versión de entrada para generación idempotente. |
| `analysis.recommendation_revisions` | id; organization_id; revision_id uuid; recommendation_id uuid; version_no int; title text; finding text; action text; expected_evidence jsonb; closure_criteria jsonb; priority text; reason text?; author_membership_id uuid; approval_state text; approved_by_membership_id uuid?; approved_at ts? | UQ(org,recommendation_id,version_no); FK(org,revision_id,recommendation_id); append-only; aprobación explícita. Si cambia la entrada se marca sugerencia obsoleta; el cierre congela las versiones aprobadas. |

Los resultados preliminares se calculan en MMAM desde datos transaccionalmente consistentes; no se guardan como un score global en assessments. La fuente autoritativa final es el snapshot y sus proyecciones generadas en la misma transacción. Los informes no recalculan con versiones nuevas. Los cambios posteriores de recomendaciones deben crear una revisión de evaluación o un addendum independiente (futuro); no mutar el snapshot. El motor Python sigue siendo autoridad matemática; los CHECK básicos protegen forma y límites. En v1 los pesos son enteros iguales a 1; numeric exacto y fracciones conservan sumas. La evolución MEI se calcula al comparar snapshots compatibles y no es un atributo fijo de una evaluación.

### 5.6 Informes, auditoría y operación

| Tabla | Campos específicos (tipo) | Claves y reglas |
|---|---|---|
| `reporting.reports` | id; organization_id; revision_id uuid; snapshot_id uuid?; input_payload jsonb?; input_hash bytea; template_version text; format text; locale text; requested_by_membership_id uuid; status text; storage_key text?; sha256 bytea?; size_bytes bigint?; ready_at ts?; expires_at ts?; purged_at ts? | FK compuestas a revisión/snapshot; PDF/XLSX; QUEUED/RUNNING/READY/FAILED/PURGED; informe final requiere snapshot; parcial requiere payload congelado y etiqueta provisional; READY requiere archivo, hash y fecha. Datos confidenciales protegidos como evidencia; descargar con autorización vigente. |
| `audit.events` | id; organization_id; actor_membership_id uuid?; actor_kind text; action text; resource_type text; resource_id uuid?; outcome text; correlation_id uuid; details jsonb; occurred_at ts | append-only; actor nulo permitido para sistema; no guardar secretos, tokens, contenido documental ni payloads completos; recurso polimórfico auditado sin FK obligatoria; detalles mínimos. |
| `audit.platform_events` | id; actor_user_id uuid?; action text; resource_type text; resource_id uuid?; outcome text; correlation_id uuid; details jsonb; occurred_at ts | append-only; operaciones globales y autenticación sin tenant; no es copia de contenido confidencial de tenants. Acceso solo a operadores autorizados. |
| `system.jobs` | id; organization_id; job_type text; resource_id uuid; requested_by_membership_id uuid?; idempotency_key text; status text; priority int; available_at ts; attempt_count int; max_attempts int; lease_token uuid?; lease_until ts?; last_error_code text?; finished_at ts? | UQ(org,job_type,idempotency_key); QUEUED/RUNNING/SUCCEEDED/FAILED/CANCELLED; intentos válidos; RUNNING requiere lease. Solo IDs y metadatos mínimos; revalidar tipo de recurso, tenant y actor al ejecutar. |
| `system.instance_settings` | key text PK; value jsonb; schema_version int; updated_by_user_id uuid; updated_at ts | configuración global no secreta; validación por clave. |
| `system.organization_settings` | organization_id PK; preferences jsonb; schema_version int; updated_by_membership_id uuid; updated_at ts | idioma, retención y cuotas dentro de límites de instancia; no guardar secretos. |
| `system.idempotency_keys` | organization_id; actor_membership_id uuid; operation text; key text; request_hash bytea; response_ref uuid?; expires_at ts; created_at ts | PK(org,actor_membership_id,operation,key); misma clave + contenido distinto → 409; confirmar en transacción con operación; limpieza según retención. |

Las tablas de identidad sin organization_id y las globales de catálogo/configuración no reciben una política de tenant genérica. Se protegen mediante permisos específicos y servicios de acceso estrechos. Los logs globales no pueden usarse como canal de consulta indirecta de datos de organizaciones. Para usuarios globales, administradores de una organización consultan únicamente perfiles mínimos de sus miembros por servicio autorizado. La sesión no contiene roles confiados del navegador; la membresía y permisos vigentes se verifican en cada operación.

## 6. Estados, invariantes y cierre

| Objeto | Estados / transición |
|---|---|
| Revisión | DRAFT → IN_PROGRESS → UNDER_REVIEW → COMPLETED → ARCHIVED; UNDER_REVIEW → IN_PROGRESS para correcciones. Nunca reabrir COMPLETED. |
| Respuesta | PENDING / SCORED / NA_REQUESTED / NA_APPROVED; solo evaluador autorizado califica y aprueba N/A. |
| Evidencia metodológica | PRESENTED → UNDER_REVIEW → VALIDATED o REJECTED; nueva revisión append-only. |
| Escaneo | PENDING_SCAN → CLEAN/BLOCKED/SCAN_ERROR; reintentos autorizados; nunca exponer errores de escaneo como CLEAN. |
| Job | QUEUED → RUNNING → SUCCEEDED/FAILED/CANCELLED; reintento vuelve a QUEUED, lease expirado recuperable. |
| Informe | QUEUED → RUNNING → READY/FAILED; READY → PURGED por retención autorizada. |

### 6.1 Cierre transaccional

1. Iniciar transacción con contexto tenant y comprobar rol/asignación/estado. Adquirir `SELECT ... FOR UPDATE` de la revisión. Todas las operaciones que afecten sus datos deben adquirir el mismo bloqueo antes de modificar hijos. Verificar `lock_version` recibido.
2. Comprobar que el instrumento y la metodología están fijados; no hay pendientes ni N/A solicitadas; exclusiones aprobadas; todas las calificaciones satisfacen rúbricas acumulativas y tienen justificación y respaldo suficiente vigente; objetivos aprobados para todas las unidades calificadas. Revisión DOCUMENTED. Si todas las unidades son N/A, no producir un índice numérico; documentar explícitamente el resultado sin datos.
3. Leer entradas coherentes, resolver reglas versionadas, calcular MMAM con precisión suficiente, congelar recomendaciones aprobadas y construir snapshot y proyecciones. El hash de entrada incluye las versiones y referencias de evidencia, y no sustituye las restricciones.
4. Insertar snapshot único y resultados, cambiar estado y registrar evento de auditoría en una sola transacción. Ante cualquier fallo, rollback. No generar PDF dentro de la transacción; la solicitud de exportación se encola por separado o junto al cierre si se requiere.
5. La revisión COMPLETED no admite cambios de contenido; ARCHIVED modifica solo el estado operativo. Los triggers de protección comprueban el estado padre, incluyendo INSERT/UPDATE/DELETE y reparenting; se adquiere el bloqueo común para prevenir carreras. El rol de ejecución no tiene DELETE/UPDATE sobre tablas append-only. La protección no garantiza inmutabilidad frente al DBA o compromiso total; respaldos protegidos y exportación de auditoría complementan el control.
6. La rectificación crea revisión con previous_revision_id, versión incremental, copia explícita de contenido y razón auditada. Preservar evaluaciones anteriores; revalidar suficiencia y objetivos; no reescribir los resultados ya emitidos. Una reevaluación periódica distinta es una nueva evaluación lógica, no una rectificación.

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> IN_PROGRESS
    IN_PROGRESS --> UNDER_REVIEW
    UNDER_REVIEW --> IN_PROGRESS: Correcciones
    UNDER_REVIEW --> COMPLETED: Validación y snapshot
    COMPLETED --> ARCHIVED
```

### 6.2 Ejemplo de invariantes SQL (fragmentos ilustrativos)

Los siguientes fragmentos ejemplifican restricciones del diccionario; no son un instalador completo. Los roles, tablas padre y esquemas se crean previamente mediante migraciones.

```sql
-- En assessment.responses: estado y score coherentes.
ALTER TABLE assessment.responses
  ADD CONSTRAINT ck_responses_state_score CHECK (
    (state = 'SCORED' AND score IS NOT NULL AND score BETWEEN 0 AND 5
      AND NULLIF(btrim(justification), '') IS NOT NULL
      AND evaluated_by_membership_id IS NOT NULL AND evaluated_at IS NOT NULL)
    OR (state IN ('PENDING','NA_REQUESTED','NA_APPROVED') AND score IS NULL)
  ),
  ADD CONSTRAINT ck_responses_na CHECK (
    state NOT IN ('NA_REQUESTED','NA_APPROVED')
    OR NULLIF(btrim(na_reason), '') IS NOT NULL
  ),
  ADD CONSTRAINT ck_responses_na_approval CHECK (
    (state = 'NA_APPROVED' AND na_approved_by_membership_id IS NOT NULL
      AND na_approved_at IS NOT NULL)
    OR (state <> 'NA_APPROVED' AND na_approved_by_membership_id IS NULL
      AND na_approved_at IS NULL)
  );

-- Impide referencias a otra organización, revisión o pregunta.
ALTER TABLE assessment.responses
  ADD CONSTRAINT fk_responses_unit
  FOREIGN KEY (organization_id, revision_id, unit_id, question_id)
  REFERENCES assessment.assessment_units (organization_id, revision_id, id, question_id);

CREATE UNIQUE INDEX uq_revision_editable
  ON assessment.assessment_revisions (organization_id, assessment_id)
  WHERE status IN ('DRAFT','IN_PROGRESS','UNDER_REVIEW');
```

## 7. Persistencia de indicadores MMAM

Sea S=score_sum, W=score_weight_sum, T=scope_count, E=scored_count, N=na_count, B=backed_count, G=gap_sum y Wg=gap_weight_sum. Se almacenan cantidades exactas, no solo porcentajes redondeados:

| Indicador | Derivación | Denominador vacío |
|---|---|---|
| MMI | S/W | NULL |
| MMP | 20×S/W | NULL |
| ACI | 100×E/(T−N) | NULL |
| EVI | 100×B/E | NULL |
| MGI | G/Wg | NULL |
| GPI | gap × importance por unidad; si no hay brecha, 0 aun sin importancia; si gap positivo y falta importancia, NULL | NULL cuando falta gap o importancia requerida |
| MEI | MMI actual − MMI anterior sobre poblaciones compatibles | NULL si no comparable |

El GPI=0 sin importancia es una propuesta de caso límite (sin brecha no se necesita prioridad); confirmar con metodología antes de implementar. En v1 W=E y Wg=paired_count. Pendientes y N/A no se promedian; N/A solicitada cuenta pendiente. scope_count incluye solo in_scope=true. `T = E + N + pending_count`, `B ≤ E`, `paired_count ≤ E`, `positive_gap_count ≤ paired_count`, `0 ≤ S ≤ 5W`, `0 ≤ G ≤ 5Wg`. La distribución por nivel suma E. ACI=100 no implica por sí sola cierre ni respaldo. Clasificación desde fracciones exactas: muy bajo [0,20), bajo [20,40), intermedio [40,60), avanzado [60,80), alto [80,100]; cambios requieren versión metodológica nueva. La API aplica redondeo de presentación. Mostrar límites y cobertura de pares; el radar usa el mismo conjunto de pares para actual/objetivo.

Ejemplo 0,4,PENDING,NA_APPROVED: S=4, W=2, T=4, E=2, N=1; MMI=2, MMP=40 %, ACI=66.67 %. Si ambas tienen sustento, EVI=100 %. Resultado provisional. Si todas N/A, todos los índices pertinentes son NULL. NIST Tiers se mantienen separados; no se crea una columna derivada de MMI.

## 8. Aislamiento multi-tenant (RLS)

1. El backend autentica al usuario y verifica membresía activa, rol, asignación y estado de recurso. Obtiene organization_id de una selección validada por servidor, nunca de un encabezado no confiable. La transacción recibe contexto local (tenant y actor). No reutilizar contexto entre solicitudes; limpiar/transaccionar incluso en pool.
2. RLS impone el tenant en cada tabla de datos organizacionales; `ENABLE` y `FORCE ROW LEVEL SECURITY`. Para organization.organizations la comparación se realiza con `id`. Las políticas por tabla se revisan explícitamente; `USING` filtra filas, `WITH CHECK` valida nuevas filas; las concesiones SQL limitan operaciones. Las tablas de identidad global tienen permisos específicos, no RLS genérico. Ausencia de contexto deniega.
3. Crear cuentas separadas: `mapsec_owner` NOLOGIN propietaria; `mapsec_migrator` con privilegios de migración controlados; `mapsec_app` y `mapsec_worker` sin SUPERUSER, BYPASSRLS ni propiedad, sin poder asumir owner; respaldo/restore bajo cuenta operativa controlada; `mapsec_dispatcher` limitada exclusivamente a reclamar jobs y no consultar contenido de tenants. Revocar CREATE innecesario en esquemas y privilegios PUBLIC. Evitar GRANT ALL por comodidad; no conceder TRUNCATE a roles de ejecución.
4. Para listar membresías de un usuario autenticado antes de seleccionar tenant, usar interfaz de IAM acotada por actor (política separada o función revisada con privilegios mínimos). No dar acceso directo al listado global de organizaciones. Las funciones privilegiadas, si se usan, deben tener search_path fijo seguro, nombres cualificados, EXECUTE revocado de PUBLIC y validación de inputs. El dispatcher opera con política específica limitada a la cola y transfiere job/lease al worker, que establece contexto tenant y revalida actor/permiso; no otorga BYPASSRLS global al worker.
5. Archivos, reportes, vistas, cachés y jobs aplican la misma autorización. Las vistas no deben eludir RLS mediante privilegios de propietario; usar consultas directas o vistas security_invoker donde proceda. Las FK compuestas impiden enlaces entre tenants incluso si se conocen UUID ajenos. Las comprobaciones de FK pueden eludir RLS; limitar errores expuestos y usar claves tenant-scoped. RLS con variable de sesión es defensa frente a omisiones del filtro, no frente a SQL arbitrario desde una cuenta de aplicación comprometida, que podría cambiar esa variable. Tampoco sustituye RBAC ni aislamiento de objetos dentro de una organización.

### 8.1 Fragmento de política RLS

```sql
-- Ejecutado como propietario/migrador, después de crear tabla y roles.
ALTER TABLE assessment.responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment.responses FORCE ROW LEVEL SECURITY;

CREATE POLICY responses_tenant_isolation
ON assessment.responses
FOR ALL TO mapsec_app, mapsec_worker
USING (organization_id = NULLIF(current_setting('app.organization_id', true), '')::uuid)
WITH CHECK (organization_id = NULLIF(current_setting('app.organization_id', true), '')::uuid);
```

```python
# Ejemplo conceptual SQLAlchemy: ejecutar tras validar membresía.
from sqlalchemy import text

with session.begin():
    session.execute(
        text("SELECT set_config('app.organization_id', :org, true)"),
        {"org": str(authorized_organization_id)},
    )
    # Consultas y mutaciones autorizadas en esta misma transacción.
```

La política no concede por sí sola SELECT/INSERT/UPDATE; GRANT debe limitarse a funciones requeridas y la aplicación verifica recurso, asignación y estados. Validar que `org` sea UUID antes de configurar; valor malformado debe fallar cerrado. Para usuarios de varias organizaciones, establecer contexto nuevo por transacción. Los superadministradores de MaP-Sec no acceden a evidencias por defecto; administradores de infraestructura son una frontera de confianza diferente.

## 9. Índices iniciales

Además de PK/UQ y de índices para FK compuestas utilizadas, se proponen los siguientes (orden y necesidad sujetos a EXPLAIN ANALYZE sobre datos sintéticos):

| Tabla | Columnas/condición | Uso |
|---|---|---|
| memberships | (user_id,status,organization_id) | Selección de organización del usuario, acceso IAM acotado |
| departments | (organization_id,parent_id) | Jerarquía |
| framework_versions | (framework_id,status) | Versiones publicadas |
| questions | (instrument_version_id,sort_order) | Orden del instrumento |
| assessment_revisions | (organization_id,status,created_at DESC) | Listado y filtros |
| assessment_revisions | (organization_id,assessment_id,revision_no DESC) | Historial |
| assessment_assignments | (organization_id,membership_id,revision_id) WHERE revoked_at IS NULL | Asignaciones activas |
| assessment_units | (organization_id,revision_id,in_scope) | Alcance |
| responses | (organization_id,revision_id,state) | Cobertura y pendientes |
| evidence_links | (organization_id,evidence_id) | Evidencia reutilizada y retención |
| evidence_reviews | (organization_id,link_id,review_no DESC) | Última revisión |
| unit_reviews | (organization_id,revision_id,unit_id,reviewed_at DESC) | Suficiencia vigente |
| unit_results | (organization_id,snapshot_id,priority_index DESC) | Brechas priorizadas |
| reports | (organization_id,revision_id,created_at DESC) | Informes |
| events | (organization_id,occurred_at DESC) | Auditoría |
| jobs | (priority DESC,available_at,id) WHERE status='QUEUED' | Despacho |
| jobs | (lease_until) WHERE status='RUNNING' | Recuperación de lease |
| sessions | (expires_at) | Retención de sesión |

No crear índices redundantes a PK/UQ existentes. PostgreSQL no crea automáticamente todos los índices necesarios del lado referenciante de FK; revisar con planes de ejecución. No particionar auditoría ni añadir materialized views en MVP sin medir. Usar paginación y limitar consultas. Los resultados cerrados ya constituyen proyecciones de lectura.

## 10. Cola, archivos y consistencia externa

El dispatcher reclama trabajos elegibles mediante `SELECT ... FOR UPDATE SKIP LOCKED` y actualiza estado, intento y lease en una transacción breve. El worker procesa fuera de la transacción de reclamo, aplica contexto tenant y comprueba lease/estado antes de confirmar. Reintento con backoff, lease renovable, límite de intentos e idempotencia. La cola ofrece entrega al menos una vez, no exactamente una vez. La publicación de un artefacto necesita clave de intento o archivo inmutable y compare-and-set de lease; un worker expirado no debe sobrescribir el artefacto de otro. Los trabajos globales de mantenimiento se ejecutan por operador separado, no creando tenants ficticios. Los informes provisionales congelan su entrada antes de encolarse. Jobs completados no deben contener secretos ni resultados confidenciales en texto de error.

Para archivos: registrar intención/metadatos, escribir cuarentena con clave opaca, inspeccionar, promover y actualizar estado; reconciliar objetos huérfanos y estados incompletos. PostgreSQL y filesystem no comparten transacción ACID. Purga por retención usa estado PURGE_PENDING y reintentos, con auditoría y manifiesto. Los snapshots conservan referencias y el estado observado al cerrar, distinguiendo disponibilidad actual de bytes. Backups de DB, objetos, identidad, configuración y claves deben ser coordinados: pausa controlada de cambios o estrategia de manifiesto/objetos inmutables que permita recuperar punto coherente. RPO 24 h y RTO 4 h son metas de prueba, no resultados logrados.

## 11. Extensión conceptual v2.0 (no migrar todavía)

| Tabla futura | Campos principales y relaciones |
|---|---|
| `risk.assets` | id, org, code, name, type, criticality, owner_membership_id, status; inventario de activos |
| `risk.risks` | id, org, code, scenario, threat, vulnerability, consequence, owner_membership_id, status; riesgo independiente de brecha |
| `risk.risk_assets` | org, risk_id, asset_id; PK compuesta y FK por tenant |
| `risk.risk_gap_links` | org, risk_id, revision_id, unit_result_id; relación M:N con brechas históricas |
| `risk.risk_assessments` | id, org, risk_id, methodology_version, likelihood, impact, inherent_score, residual_likelihood, residual_impact, residual_score, justification, evaluated_by, evaluated_at; historial |
| `risk.treatments` | id, org, risk_id, strategy, rationale, responsible_membership_id, approved_by, due_date, status |
| `improvement.plans` | id, org, revision_id, name, owner_membership_id, status, start_date, due_date |
| `improvement.tasks` | id, org, plan_id, title, description, owner_membership_id, priority, due_date, status, completed_at |
| `improvement.task_recommendations` | org, task_id, recommendation_revision_id; FK al origen versionado |
| `improvement.task_risks` | org, task_id, risk_id; relación M:N |
| `improvement.task_evidence` | org, task_id, evidence_id; evidencia de implementación |

Cada tabla conserva aislamiento tenant, actores autorizados y trazabilidad. Una brecha puede vincularse a varios riesgos y viceversa; no calcular criticidad desde madurez. Matriz, campos finales, criterios de aceptación y estados de tratamiento dependen de la futura metodología de riesgo. Completar tareas no cambia resultados históricos.

## 12. Orden de migraciones Alembic

| Migración propuesta | Contenido |
|---|---|
| 0001 | Esquemas, convenciones, roles y permisos básicos (roles de instancia mediante script de provisión separado si se requiere) |
| 0002 | Organizaciones, IAM, membresías, sesiones y RBAC |
| 0003 | Catálogo, metodología e instrumento versionados |
| 0004 | Evaluaciones, revisiones, alcance, asignaciones, respuestas, targets, criterios e historial |
| 0005 | Evidencias, metadatos, vínculos y revisiones |
| 0006 | Snapshots, agregados, resultados por unidad y recomendaciones |
| 0007 | Informes, auditoría, configuración, cola e idempotencia |
| 0008 | Triggers, invariantes entre tablas y validación integral |
| 0009 | Semillas de roles, permisos y configuraciones; importación controlada de catálogo oficial separado |

Crear políticas RLS, grants mínimos e índices junto a cada tabla de tenant en su migración, antes de exponerla a aplicación; 0008 verifica que no existan excepciones sin revisar. Las migraciones se ejecutan con credenciales separadas y sin tráfico durante cambios incompatibles. Los seeds son idempotentes y no crean cuentas por defecto con contraseñas conocidas. No asumir que Alembic autogenerate captura políticas, grants y triggers: escribirlos y revisarlos explícitamente. Las migraciones destructivas requieren plan de respaldo y compatibilidad; no usar create_all como sustituto de migraciones en producción.

## 13. Pruebas y trazabilidad

| ID | Prueba | Resultado esperado | SRS |
|---|---|---|---|
| DB-T01 | Usuario con membresía A y B; seleccionar A | Solo filas autorizadas de A; cambiar tenant en nueva transacción | RF-01/02, RNF-02 |
| DB-T02 | Consultar/insertar/actualizar con contexto ausente o tenant ajeno | Denegación o cero filas; sin fuga | RNF-02 |
| DB-T03 | FK de respuesta a unidad ajena o de otra revisión | Rechazo por FK compuesta | RNF-14 |
| DB-T04 | Estado SCORED sin score, score -1/6, pendiente con score, N/A sin razón/aprobador | Rechazo | RF-05 |
| DB-T05 | Crear segunda unidad misma pregunta en revisión o pregunta de otro instrumento | Rechazo | RF-04/05 |
| DB-T06 | Cambiar catálogo publicado y consultar histórico | Edición rechazada; nueva versión no cambia revisión anterior | RF-04, RF-15 |
| DB-T07 | Cierre y actualización concurrentes | Bloqueo común; snapshot coherente; conflicto de versión controlado | RF-03, RNF-14 |
| DB-T08 | Editar/borrar respuesta, evidencia metodológica o snapshot de revisión COMPLETED | Rechazo; rectificación nueva preserva original | RF-03/06/07 |
| DB-T09 | Sustento revisado y posterior cambio de respuesta/enlace | Suficiencia anterior no vigente; cierre no autorizado hasta revalidar | RF-06, MMAM |
| DB-T10 | Puntuaciones 0,4,pendiente,N/A y todas N/A | Resultados MM-T02/MM-T04 y denominadores correctos | RF-07 |
| DB-T11 | Pool de conexión usado en A y luego B/sin contexto | No persiste contexto previo | RNF-02 |
| DB-T12 | Dos workers reclaman mismo job; vence lease | Reintento seguro, un efecto publicado; worker vencido no sobrescribe | RF-14 |
| DB-T13 | Evidencia con escaneo pendiente o bloqueado | No disponible para descarga; permisos y escaneo independientes | RNF-07 |
| DB-T14 | Restauración coordinada con archivos/DB/identidad | Referencias y hashes verificables; medir RPO/RTO | RNF-13 |
| DB-T15 | Intentar actualizar/borrar eventos de auditoría como app | Rechazo por privilegios | RF-16, RNF-09 |
| DB-T16 | Cerrar con pendiente, exclusión sin aprobación, objetivo sin aprobar o sustento insuficiente | Rechazo sin snapshot parcial | RF-03/05/07/08 |
| DB-T17 | Exportar informe y revocar permiso antes de ejecutar/descargar | Revalidar y denegar según estado vigente | RF-14, RNF-02 |
| DB-T18 | Importación de instrumento 106 unidades y checks de cobertura | Identificadores, jerarquía y criterios completos validados | RF-04 |
| DB-T19 | Informe parcial tras cambiar respuestas | Contenido y etiqueta coinciden con payload congelado | RF-14 |
| DB-T20 | Purga de archivo con legal_hold o referencia histórica | Respetar retención; conservar constancia y estado histórico | RNF-18 |

Ejecutar integración con PostgreSQL real, no sustituir RLS y concurrencia por SQLite. Pruebas MM-T01 a MM-T13 se mantienen en motor. Las métricas RNF-10/11/12 se prueban con infraestructura acordada. No se han ejecutado estas pruebas.

## 14. Decisiones pendientes, limitaciones y referencias

Este diseño propone esquemas lógicos separados, tablas de roles/permiso, materialización de alcance, evidencia reutilizable por tenant, revisiones explícitas de suficiencia y snapshots con proyecciones. Deben aprobarse: estado SELF_DECLARED y condiciones de cierre, política de alcance congelado, revisión independiente, límites de cuotas/retención y legal_hold, granularidad de permisos, estrategia de dispatcher y de aprovisionamiento de identidades, algoritmo de canonicalización/hash, revisión de restricciones y tipos definitivos, versiones exactas de PostgreSQL y librerías, y caso límite GPI=0. No se ha generado el DDL integral ni las clases ORM/Alembic ejecutables ni se ha probado PostgreSQL. El documento incluye fragmentos ilustrativos y diccionario para construirlos; no es una migración lista para producción. Las 106 rúbricas y la validación MMAM siguen pendientes. No se ha publicado en GitHub.

Referencias: definición de proyecto MaP-Sec; SRS v0.1.0; metodología MMAM v0.1.0; SAD v0.1.0; [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html); [restricciones](https://www.postgresql.org/docs/current/ddl-constraints.html); [SELECT y bloqueos](https://www.postgresql.org/docs/current/sql-select.html); [NIST CSF 2.0](https://doi.org/10.6028/NIST.CSWP.29).
