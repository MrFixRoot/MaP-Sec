# 14 — Requirements Traceability Matrix (RTM)

MAP-SEC-RTM-001 | v0.1.0 | 2026-12-28 | CANDIDATE | objetivo 1.0.0

## 1. Propósito y alcance

Trazabilidad bidireccional para Codex entre requisitos, casos de uso, historias, componentes, datos, API, pantallas, reglas, controles, tareas y pruebas. No es prueba de implementación ni reemplaza documentos fuente. 17 grupos funcionales (15 v1.0, 2 v2.0); 40 UC (36 v1.0); 44 US (40 v1.0: 36 Must, 4 Should); 97 operaciones HTTP; 47 tablas v1.0; 38 pantallas candidatas; 26 controles; 10 habilitadores. Las 106 rúbricas y 530 reglas son cobertura objetivo, no recuperación verificada. RF-09 y RF-13, UC/US-037–040 se difieren; evaluar capacidades relacionadas con riesgo en las rúbricas NIST sigue dentro de v1.0. UCS-T21 (no inferir riesgo desde brecha) continúa como regresión v1.0; UCS-T22 pertenece a v2.0.

## 2. Fuentes y precedencia

06 §14 y 07 §19 conservan relaciones RF→UC y RF→US; 05 §19 y 08 §21 aportan esquemas y módulos; 10 §28 aporta pruebas por grupo. Los títulos e IDs de 06, 07, 05, 08, 09 y 13 se extraen de las transcripciones disponibles. No se localizó el SRS independiente 02 ni todos los artefactos descargables previos (OpenAPI YAML, DDL, criterios detallados, paquetes de prototipo); `source_manifest.json` lista hashes de los textos procesados localmente, no hashes del software ni instrumento. Los documentos 03.3–03.5 se consultaron mediante fragmentos recuperados; el manifiesto local no acredita copias completas de estos. Los 40 UX-AC se reconstruyen de la matriz descrita en la conversación previa (19 aparecen en el documento 13 visible). Ratificar contra los archivos originales. Los IDs de operación API-OP-001..097 son identificadores RTM derivados del orden de las tablas de 08, no operationId oficiales; congelar y mapear al OpenAPI definitivo, no renumerar con cambios de orden. No definir RNF/RN originales por conjetura. `quality_requirements.csv` contiene temas provisionales RTM-Q, no IDs del SRS. Ningún documento posterior modifica contratos anteriores sin una decisión explícita en 15.

## 3. Modelo y estados

Nodo: id, tipo (grupo de archivo), título/propósito, scope, fuente. Arista: from, to, relation, status, source. DOCUMENTED indica que la relación está explícita en matriz fuente; DOCUMENTED_GROUP_CONTEXT identifica vínculo temático de regla con grupo, no prueba de una asociación formal uno a uno; CANDIDATE indica propuesta de este análisis, revisar semántica y aprobar. `NOT_RUN_PRODUCT` señala que no hay resultados de ejecución de producto en esta entrega, incluso si prototipos previos reportaron pruebas unitarias. No convertir estados de documento en PASS. No asumir que una relación transitiva implica permiso ni que cada endpoint usa todas las tablas de su historia.

Relaciones: described_by (RF→UC), planned_by (RF→US), realized_by (UC→US), group_test (RF→prueba), presented_in (US→pantalla), uses_api (US/EN→operación), calls_api (pantalla→operación), uses_table (US→tabla), supported_by (RF→EN), supports_table/screen (EN→tabla/pantalla), verified_by (US/EN/SEC/BR→prueba), constrained_by (RF→BR), implemented_by (US→tarea). Cada arista tiene procedencia; `reverse_index` permite navegar en ambas direcciones. Los 36 TASK de SES y RES son un subconjunto recuperado, no el backlog técnico completo.

## 4. Matriz maestra por grupo funcional

`data/rtm_master.csv` / `.json` son las vistas por RF; `rtm_stories` es la vista por US. Para navegación inversa, resolver IDs en sus catálogos o `reverse_index`. Los prefijos API O/A/R/U son los de 08: O=/organizations/{organization_id}, A=O/assessments, R=A/{assessment_id}/revisions/{revision_id}, U=R/units/{unit_id}; base /api/v1. La tabla de pantallas es propuesta, no concede permisos.

| RF | Grupo | Alcance | Módulos (08) | UC | US | Esquemas (05) |
|---|---|---|---|---|---|---|
| RF-01 | Organizaciones | 1.0 | Organizations | UC-003, UC-004, UC-005 | US-003, US-004, US-005 | organization |
| RF-02 | Usuarios y roles | 1.0 | Authentication, IAM | UC-001, UC-002, UC-003, UC-006, UC-007 | US-001, US-002, US-003, US-006, US-007, US-041 | iam |
| RF-03 | Evaluaciones | 1.0 | Assessments, Lifecycle | UC-010, UC-011, UC-012, UC-013, UC-024, UC-025, UC-026, UC-027, UC-028 | US-010, US-011, US-012, US-013, US-024, US-025, US-026, US-027, US-028, US-042 | assessment |
| RF-04 | Frameworks | 1.0 | Catalog | UC-008, UC-009, UC-010, UC-012 | US-008, US-009, US-010, US-012 | catalog |
| RF-05 | Respuestas | 1.0 | Assessments | UC-012, UC-013, UC-014, UC-015, UC-024 | US-012, US-013, US-014, US-015, US-024, US-042 | assessment |
| RF-06 | Evidencias | 1.0 | Evidence | UC-016, UC-017, UC-018, UC-026, UC-036 | US-016, US-017, US-018, US-026, US-036, US-044 | evidence |
| RF-07 | Madurez | 1.0 | Analysis | UC-015, UC-018, UC-020, UC-026 | US-015, US-018, US-020, US-026 | analysis |
| RF-08 | Brechas | 1.0 | Analysis | UC-019, UC-021, UC-026 | US-019, US-021, US-026 | assessment, analysis |
| RF-09 | Riesgos | 2.0 | Reservado para v2.0 | UC-037, UC-038 | US-037, US-038 | risk (v2.0) |
| RF-10 | Recomendaciones | 1.0 | Recommendations | UC-021, UC-022, UC-023 | US-021, US-022, US-023 | catalog, analysis |
| RF-11 | Dashboard | 1.0 | Analysis | UC-029 | US-029 | analysis |
| RF-12 | Radar | 1.0 | Analysis | UC-030 | US-030 | analysis |
| RF-13 | Planes de mejora | 2.0 | Reservado para v2.0 | UC-039, UC-040 | US-039, US-040 | improvement (v2.0) |
| RF-14 | Informes | 1.0 | Reporting | UC-031, UC-032 | US-031, US-032, US-043 | reporting, system |
| RF-15 | Comparación histórica | 1.0 | Analysis, Lifecycle | UC-027, UC-028, UC-033 | US-027, US-028, US-033 | assessment, analysis |
| RF-16 | Auditoría | 1.0 | Audit | UC-034 | US-026, US-034 | audit |
| RF-17 | Configuración | 1.0 | Administration | UC-008, UC-009, UC-035 | US-008, US-009, US-035 | system, catalog |

## 5. Matriz por historia de usuario

Los enlaces adicionales se consideran candidatos. Los identificadores de pruebas y API se resuelven en los catálogos.

| US | UC | Prioridad | Pantallas | Operaciones RTM | Pruebas relacionadas |
|---|---|---|---|---|---|
| US-001 | UC-001 | M | AUTH-01, AUTH-02 | API-OP-001, API-OP-002, API-OP-003 | API-T01, SEC-T01, UCS-T01, UX-AC01 |
| US-002 | UC-002 | M | AUTH-03 | API-OP-004 | SEC-T02, UX-AC03 |
| US-003 | UC-003 | M | AUTH-02 | API-OP-003, API-OP-008, API-OP-012 | API-T03, DB-T01, UCS-T02, UX-AC02 |
| US-004 | UC-004 | M | ADM-01, ORG-01 | API-OP-008, API-OP-009, API-OP-010, API-OP-011 | DB-T01, DB-T03, QA-T07 |
| US-005 | UC-005 | M | ORG-02 | API-OP-013, API-OP-014, API-OP-015 | DB-T03, QA-T07 |
| US-006 | UC-006 | M | ADM-02, ORG-03 | API-OP-016, API-OP-017, API-OP-018, API-OP-021, API-OP-022, API-OP-023 | API-T20, QA-T07, SEC-T05 |
| US-007 | UC-007 | M | ADM-02, ORG-03 | API-OP-019, API-OP-020, API-OP-024 | SEC-T05, UCS-T03, UX-AC37 |
| US-008 | UC-008 | M | ADM-03 | API-OP-025, API-OP-026, API-OP-027, API-OP-028, API-OP-029, API-OP-030, API-OP-031, API-OP-032 | API-T21, DB-T06, DB-T18, RES-AC26, SEC-T23, UCS-T04, UX-AC29 |
| US-009 | UC-009 | M | ASM-06, CAT-01 | API-OP-025, API-OP-026, API-OP-027, API-OP-028, API-OP-029, API-OP-043, API-OP-044 | DB-T18, QA-T08 |
| US-010 | UC-010 | M | ASM-01, ASM-02, ASM-03, ASM-04 | API-OP-013, API-OP-028, API-OP-033, API-OP-034, API-OP-035, API-OP-036, API-OP-037, API-OP-038 | QA-T08, UX-AC04 |
| US-011 | UC-011 | M | ASM-05 | API-OP-021, API-OP-039, API-OP-040, API-OP-041 | QA-T08, SEC-T05 |
| US-012 | UC-012 | M | ASM-04, ASM-06 | API-OP-037, API-OP-042, API-OP-043 | QA-T08, QA-T09, UX-AC05 |
| US-013 | UC-013 | M | ASM-06, ASM-07 | API-OP-044, API-OP-045, API-OP-046, API-OP-047 | API-T04, API-T05, DB-T04, DB-T05, QA-T01, SES-AC01, SES-AC02, SES-AC03, UCS-T05, UCS-T06, UX-AC06, UX-AC07, UX-AC08, UX-AC09, UX-AC36 |
| US-014 | UC-014 | M | ASM-08 | API-OP-044, API-OP-050, API-OP-052 | API-T06, SES-AC04, UCS-T07, UX-AC10 |
| US-015 | UC-015 | M | ASM-08 | API-OP-044, API-OP-051 | API-T06, SES-AC05, UCS-T07 |
| US-016 | UC-016 | M | EVD-01, EVD-02 | API-OP-056, API-OP-057, API-OP-058, API-OP-059 | API-T09, EMM-T07, EMM-T13, SEC-T11, UX-AC12, UX-AC13 |
| US-017 | UC-017 | M | EVD-03 | API-OP-059, API-OP-061, API-OP-062 | EMM-T01, EMM-T18, UCS-T08, UX-AC14 |
| US-018 | UC-018 | M | EVD-04 | API-OP-056, API-OP-063, API-OP-064 | API-T10, DB-T09, EMM-T02, EMM-T03, EMM-T04, EMM-T06, EMM-T08, EMM-T09, EMM-T10, EMM-T19, EMM-T20, SES-AC08, UCS-T09, UCS-T10, UX-AC15 |
| US-019 | UC-019 | M | ASM-09 | API-OP-043, API-OP-053, API-OP-054, API-OP-055 | QA-T05, SES-AC09, UX-AC11 |
| US-020 | UC-020 | M | ANA-02 | API-OP-067 | API-T11, DB-T10, MM-T01, MM-T02, MM-T03, MM-T04, MM-T05, MM-T06, MM-T11, MM-T13, QA-T02, QA-T03, QA-T04, SES-AC06, SES-AC07, SES-AC11, SES-AC12, SES-AC13, SES-AC20, UCS-T11, UX-AC16, UX-AC17 |
| US-021 | UC-021 | M | ANA-03 | API-OP-068, API-OP-069 | MM-T07, MM-T08, MM-T09, MM-T10, QA-T05, RES-AC09, RES-AC16, SES-AC10, UCS-T12, UCS-T21, UX-AC19 |
| US-022 | UC-022 | M | REC-01 | API-OP-073, API-OP-074 | RES-AC01, RES-AC02, RES-AC03, RES-AC04, RES-AC05, RES-AC06, RES-AC07, RES-AC08, RES-AC09, RES-AC10, RES-AC11, RES-AC12, RES-AC13, RES-AC14, RES-AC15, RES-AC18, RES-AC19, RES-AC20, RES-AC21, RES-AC22, RES-AC23, RES-AC29, UX-AC21, UX-AC38 |
| US-023 | UC-023 | M | REC-02, REC-03 | API-OP-073, API-OP-075, API-OP-076, API-OP-077 | RES-AC14, RES-AC16, RES-AC17, RES-AC19, RES-AC20, RES-AC27, UX-AC22, UX-AC23 |
| US-024 | UC-024 | M | LIF-01 | API-OP-078 | QA-T10 |
| US-025 | UC-025 | M | LIF-01 | API-OP-079 | QA-T10 |
| US-026 | UC-026 | M | LIF-01 | API-OP-080, API-OP-081 | API-T12, DB-T07, DB-T16, EMM-T14, RES-AC24, SES-AC15, SES-AC17, SES-AC19, UCS-T13, UCS-T14, UX-AC24, UX-AC25 |
| US-027 | UC-027 | S | LIF-02 | API-OP-082 | DB-T08, QA-T10 |
| US-028 | UC-028 | M | ASM-03, LIF-02 | API-OP-036, API-OP-037, API-OP-083 | API-T13, EMM-T15, MM-T12, RES-AC25, SES-AC14, UCS-T15, UX-AC26 |
| US-029 | UC-029 | M | ANA-01 | API-OP-070 | QA-T10, QA-T13, UX-AC16, UX-AC17, UX-AC40 |
| US-030 | UC-030 | S | ANA-02 | API-OP-071 | API-T17, QA-T16, UCS-T16, UX-AC18, UX-AC33 |
| US-031 | UC-031 | M | REP-01 | API-OP-084 | API-T14, DB-T19, QA-T14, RES-AC28, UCS-T17 |
| US-032 | UC-032 | M | REP-01 | API-OP-085, API-OP-086, API-OP-087, API-OP-088, API-OP-095 | API-T15, DB-T17, UCS-T18, UX-AC27, UX-AC28 |
| US-033 | UC-033 | S | ANA-04 | API-OP-072 | QA-T06, SES-AC18, UCS-T19, UX-AC20 |
| US-034 | UC-034 | M | ADM-05, AUD-01 | API-OP-093, API-OP-094 | DB-T15, QA-T11, SEC-T17 |
| US-035 | UC-035 | M | ADM-04, AUTH-03, ORG-01 | API-OP-006, API-OP-007, API-OP-089, API-OP-090, API-OP-091, API-OP-092 | QA-T17, UX-AC34 |
| US-036 | UC-036 | M | EVD-02, EVD-03 | API-OP-056, API-OP-059, API-OP-060 | EMM-T05, EMM-T11, SEC-T12, UX-AC28 |
| US-037 | UC-037 | W | Diferido | Diferido | Pendiente v2.0 |
| US-038 | UC-038 | W | Diferido | Diferido | Pendiente v2.0 |
| US-039 | UC-039 | W | Diferido | Diferido | Pendiente v2.0 |
| US-040 | UC-040 | W | Diferido | Diferido | UCS-T22 |
| US-041 | UC-002 | M | AUTH-01 | API-OP-005 | SEC-T01 |
| US-042 | UC-013 | M | ASM-07 | API-OP-048, API-OP-049 | QA-T09, UCS-T05 |
| US-043 | UC-031 | S | REP-01 | API-OP-084, API-OP-085, API-OP-087 | API-T23, QA-T11, SEC-T16 |
| US-044 | UC-036 | M | EVD-02, EVD-05 | API-OP-065, API-OP-066 | API-T18, DB-T20, EMM-T12, EMM-T16, SEC-T13, UCS-T20, UX-AC39 |

## 6. Ejemplo de trazabilidad RF-10

RF-10→UC-021/022/023 (06 §14) y US-021/022/023 (07 §19). US-022→REC-01, GET R/recommendations (API-OP-073), POST R/recommendations/generate (API-OP-074), catalog.recommendation_rules, analysis.recommendations y analysis.recommendation_revisions. BR-REC-003→RES-AC01/02 (progresión incremental), tarea RES-TASK-04. Caso actual 2, objetivo 4, importancia 3: seleccionar solo L3, brecha 2, GPI 6, prioridad media; regenerar sin duplicar; aprobación humana no cambia MMI. Verificar por separado elegibilidad, idempotencia, autorización, vigencia, persistencia, estado y cierre. US-021 comparte RF-08; no atribuir toda su implementación a RF-10 ni duplicar el motor GPI. 

## 7. Catálogo de verificación

123 escenarios iniciales: MM 13, DB 20, UCS 22, API 24, SEC 24, QA 20. Se agregan 109 IDs: EMM 20, SES 20, RES 29, UX 40. Total 232 (231 candidatos v1.0, 1 v2.0); no equivale a 232 tests independientes, ya que puede haber solapamientos y casos compuestos. Registrar cada ejecución con test_id, build/commit, versión de instrumento/metodología, entorno, fecha UTC, resultado PASS/FAIL/BLOCKED/SKIPPED, enlace de evidencia autorizado y responsable. No registrar secretos ni evidencias reales en CI. Mantener separadas pruebas unitarias, integración PostgreSQL real, API, E2E, seguridad, accesibilidad y validación científica. Las 33 reglas BR-EV/BR-REC recuperadas tienen asociaciones propuestas; 10 se marcan parciales porque un escenario relacionado no demuestra la regla completa. Las reglas RN del SRS aún no se contabilizan. Los 26 controles SEC tienen pruebas relacionadas, no equivalen a matriz ASVS L2.

## 8. Métricas y resultados

Cobertura estructural por grupo = grupos con arista requerida / grupos elegibles. Cobertura documental aceptada = artefactos con relaciones semánticamente aprobadas y completas / universo de alcance ratificado. Cobertura de verificación = requisitos con todos sus criterios obligatorios demostrados / requisitos aprobados aplicables. No mezclar métricas. Se encontraron 7 escenarios inicialmente sin asociación explícita en el cruce y se añadieron enlaces candidatos individuales (RTM-F11). Las comprobaciones de unicidad, referencias, alcance, vistas inversas y catálogo son estructurales. No existe evidencia de pruebas de producto en esta entrega; por tanto, no calcular un porcentaje de cumplimiento del producto a partir de la matriz.

## 9. Hallazgos, decisiones y control de cambios

Consultar `findings.csv` (17 entradas). Bloqueos: recuperar SRS original (incluye RNF/RN), recuperar/consolidar instrumento y ejecutar validación metodológica. Además conciliar OpenAPI y DBD reales, mapping SATISFIED vs MET/NOT_MET/UNKNOWN, autoridad de elevación de prioridad, estados/vigencia de recomendaciones, ampliaciones de evidencia y suficiencia, permisos y rutas. Los enlaces propuestos para pruebas huérfanas no constituyen aceptación. `quality_requirements.csv` registra temas de calidad provisionales sin apropiarse de RNF originales. En 15 resolver discrepancias mediante ADR con autoridad, alternativas, consecuencias, fecha y artefactos afectados; no sobrescribir historia documental. Si un requisito cambia: identificar nodo, recorrer vínculos en ambos sentidos, actualizar contrato/implementación/pruebas, revisar aislamiento y alcance, registrar aprobación y nueva versión, volver a ejecutar validador. No crear nuevas funcionalidades para cerrar métricas artificialmente.

## 10. Gates de entrega a Codex

G-RTM-01: todos los grupos RF existentes vinculados a UC/US; G-RTM-02: todos los recursos de v1.0 tienen justificación directa o de infraestructura; G-RTM-03: no aristas colgantes ni duplicadas; G-RTM-04: ningún endpoint o pantalla de riesgos/planes de mejora habilitado por v2.0; G-RTM-05: recuperar SRS y sus criterios individuales; G-RTM-06: ratificar relaciones candidatas y decisiones 15; G-RTM-07: ratificar contratos y permisos; G-RTM-08: ejecutar pruebas de software/seguridad; G-RTM-09: recuperar y validar instrumento para publicación profesional. Los primeros cuatro tienen comprobación estructural en este paquete; los restantes no están aprobados. El desarrollo de infraestructura y dominio con fixtures sintéticos puede avanzar bajo especificaciones acordadas, pero no se publicará un instrumento incompleto ni se declarará el producto profesionalmente validado. Codex no debe resolver contradicciones metodológicas por su cuenta.

## 11. Uso de archivos y siguiente entrega

Editar fuentes versionadas y relaciones normalizadas; vistas derivadas se deben regenerar, no modificar de forma independiente. `scripts/validate_rtm.py` verifica estructura con biblioteca estándar de Python. `scripts/build_from_transcripts.py --sources /ruta/textos --output /ruta/rtm` reproduce esta extracción para la versión exacta de las transcripciones (líneas fijas, incluye asociaciones humanas y extractos de documentos 03.3–03.5/13 incorporados explícitamente); no es un parser genérico de futuras revisiones. IDs de pantallas/rutas/roles y contenidos deben verificarse contra artefactos originales. Ejecutar `python scripts/validate_rtm.py` antes de congelar baseline. Siguiente documento: 15 — System Consistency and Architecture Review, para conciliar y ratificar decisiones, seguido de 16 — Codex Implementation Specification / AGENTS.md. No se modifica ningún repositorio remoto.
