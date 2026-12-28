# 11 — MaP-Sec: Development Roadmap & Project Implementation Plan

| Atributo | Valor |
|---|---|
| ID | MAP-SEC-DRP-001 |
| Versión documental | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto | MaP-Sec 1.0.0 |
| Ruta | `docs/11-roadmap.md` |
| Anexo | `docs/planning/11-roadmap-plan.json` |
| Referencias internas | 01–10 y 03.1-assessment-instrument |

## 1. Objetivo y alcance

Construir MaP-Sec como monolito modular self-hosted con entregas verticales verificables. Mantener React/Vite/TypeScript, FastAPI BFF, Keycloak/OIDC, PostgreSQL/RLS, Alembic, almacenamiento privado, worker durable, ClamAV y Docker Compose. No introducir microservicios, Kubernetes, IA ni dependencias comerciales obligatorias en v1. El roadmap no reemplaza SRS, MMAM, contratos ni criterios de aceptación. 40 historias v1 (36 Must, 4 Should), 36 casos de uso, 97 operaciones HTTP y 47 tablas propuestas; 26 controles de seguridad; 123 escenarios de prueba (122 candidatos v1). Los números representan diseño, no implementación. US-037–040 (riesgo y mejora) fuera de v1.

## 2. Línea base y estimación

| Versión | US | SP funcionales | SP habilitadores | Total SP | Sprints base |
|---|---:|---:|---:|---:|---:|
| 0.1.0 | 11 | 57 | 18 | 75 | 4 |
| 0.2.0 | 13 | 72 | 16 | 88 | 5 |
| 0.3.0 | 5 | 28 | 0 | 28 | 2 |
| 0.9.0 | 11 | 63 | 8 | 71 | 4 |
| 1.0.0 | 0 | 0 | 16 | 16 | 1 |
| Total | 40 | 220 | 58 | 278 | 16 |

Fuente: documento 07, secciones 7, 10–13. Must: 200 SP, Should: 20 SP (US-027 2, US-030 5, US-033 8, US-043 5). EN-004 y EN-010 sin puntos; no convertir SP a horas. Mantener los ocho habilitadores estimados; las nuevas actividades de 08–10 pueden requerir refinamiento y estimación adicional. No asumir que 278 SP cubre exhaustivamente los requisitos ASVS ni la infraestructura de producción. Reserva de planificación: 20% de 278 = 55.6 SP equivalentes de capacidad, redondeo de presupuesto a 334; no son historias ficticias. Con capacidad hipotética de 20 SP/sprint, 16 sprints base = 320 SP de capacidad, holgura 42, más un sprint móvil de reserva de 20 = 340, holgura total 62. 17 sprints = 34 semanas técnicas bajo las hipótesis; no fecha comprometida de v1.0. Si reserva se consume antes, desplazar hitos. Velocidad inicial es supuesto, no dato medido; recalibrar tras 2–3 sprints. No confundir velocidad de personas/equipos ni sumar sus SP.

| Velocidad hipotética | Sprints mínimos aritméticos con 334 SP de presupuesto | Semanas |
|---:|---:|---:|
| 8 | 42 | 84 |
| 12 | 28 | 56 |
| 16 | 21 | 42 |
| 20 | 17 | 34 |
| 30 | 12 | 24 |

La tabla es una cota de planificación por capacidad agregada; dependencias, granularidad, ausencias, validación y revisiones pueden alargarla. El plan detallado usa 20 SP. El plan inicial de ocho semanas (definición 01) se considera prototipo reducido, no entrega estable del alcance ampliado. Si se requiere demo a semana 8, mostrar identidad, catálogo y spike de motor con datos sintéticos, etiquetado no profesional; no eliminar controles críticos.

## 3. Dependencias y rutas de trabajo

```mermaid
flowchart TD
 A[Fundación CI RLS] --> B[IAM y organizaciones]
 A --> C[Esquema catálogo]
 M[EN-004 instrumento] --> P[Publicación instrumento revisado]
 C --> P
 B --> D[Evaluaciones y asignaciones]
 C --> D
 D --> E[Respuestas y objetivos]
 D --> F[Storage y evidencias]
 E --> G[MMAM y suficiencia]
 F --> G
 G --> H[Brechas y recomendaciones]
 G --> I[Dashboard y radar]
 H --> J[Cierre y snapshot]
 I --> J
 J --> K[Histórico e informes]
 F --> L[Retención y restore]
 K --> Q[Beta integrada]
 L --> Q
 P --> Q
 Q --> V[EN-010 piloto]
 Q --> S[Verificación técnica independiente]
 V --> R[Gate 1.0.0]
 S --> R
```

Ruta crítica candidata técnica: fundación → identidad/tenant → catálogo compatible → evaluación → respuestas/evidencias → suficiencia/MMAM → brechas/recomendaciones → cierre → informes/recuperación → verificación. Rama metodológica: protocolo y rúbricas → revisión → instrumento → piloto → correcciones y aprobación. La ruta crítica formal requiere duraciones reales y calendario de recursos; no confundir grafo de precedencias con CPM calculado. El esquema/importador y pruebas con instrumento sintético pueden avanzar sin 106 rúbricas definitivas; publicación del instrumento real exige cobertura y revisión, y la liberación profesional requiere piloto. Si EN-004 no está lista en S04, no publicar instrumento incompleto; alpha interna solo sintética o reprogramar hito. El motor de cálculo puede desarrollarse en paralelo como dominio puro, pero sus métricas de aceptación integradas dependen de respuestas, aplicabilidad, objetivos y evidencia. Auditoría, autorización, CI, seguridad y pruebas transversales desde primera ruta o tabla. Backups básicos desde fundación, recuperación integral en beta.

## 4. Plan de sprints (semanas relativas)

| Sprint | Semanas | Versión | Trabajo | Historias / habilitadores | SP | Entregable | Pruebas de referencia |
|---|---|---|---|---|---:|---|---|
| S01 | 1–2 | 0.1.0 | Fundación reproducible | EN-001, EN-002, EN-003 | 18 | Monorepo, CI, migraciones, RLS, auditoría base; dos tenants sintéticos | DB-T01/02/03/11; SEC-T06/20 |
| S02 | 3–4 | 0.1.0 | Identidad y organizaciones | US-001, US-004, US-005 | 18 | Login OIDC/MFA, organizaciones y departamentos; sesión segura desde el inicio | API-T01; SEC-T01–04 |
| S03 | 5–6 | 0.1.0 | Membresías y autorización | US-006, US-007, US-003, US-041 | 20 | Membresías, permisos, selector de tenant, recuperación vía IdP | UCS-T02/03; SEC-T05 |
| S04 | 7–8 | 0.1.0 | Catálogo y preferencias | US-002, US-035, US-008, US-009 | 19 | Logout, idiomas, importación y consulta versionada; catálogo oficial e instrumento revisado para publicar | UCS-T04; DB-T06/18; QA-T17 |
| S05 | 9–10 | 0.2.0 | Evaluación y asignaciones | US-010, US-011, US-012 | 16 | Crear revisión, alcance, asignaciones, iniciar/reanudar | QA-T08; DB-T05 |
| S06 | 11–12 | 0.2.0 | Motor y respuestas | US-013, US-042, EN-006 | 19 | Motor puro, rúbricas acumulativas, observaciones y versionado | MM-T01–13; QA-T01–03 |
| S07 | 13–14 | 0.2.0 | Aplicabilidad, objetivos y almacenamiento | US-014, US-015, US-019, EN-005 | 19 | N/A, aprobación de objetivos; storage privado y jobs durables | API-T06/08; SEC-T13/15 |
| S08 | 15–16 | 0.2.0 | Evidencias | US-016, US-017, US-036 | 18 | Carga en cuarentena, revisión individual y descarga autorizada | SEC-T11/12; DB-T13 |
| S09 | 17–18 | 0.2.0 | Suficiencia y madurez | US-018, US-020 | 16 | Suficiencia vigente y cálculo MMI/MMP/ACI/EVI con traza | API-T10/11; QA-T04 |
| S10 | 19–20 | 0.3.0 | Brechas y recomendaciones | US-021, US-022, US-023 | 18 | MGI/GPI, recomendaciones por reglas y aprobación | MM-T07–10; QA-T05 |
| S11 | 21–22 | 0.3.0 | Dashboard y radar | US-029, US-030 | 10 | Dashboard y radar con cobertura y N/D | UCS-T16; QA-T16 |
| S12 | 23–24 | 0.9.0 | Revisión y cierre | US-024, US-025, US-026, US-034 | 19 | Cierre atómico, snapshot, devolución y consulta de auditoría | DB-T07/08/15/16; SEC-T14/17 |
| S13 | 25–26 | 0.9.0 | Histórico y rectificaciones | US-028, US-027, US-033 | 18 | Rectificación, archivo y comparación compatible | MM-T12; UCS-T15/19; QA-T06 |
| S14 | 27–28 | 0.9.0 | Informes | US-031, US-032, US-043 | 18 | PDF, Excel, cola, revocación y descarga | API-T14/15/23; SEC-T16 |
| S15 | 29–30 | 0.9.0 | Retención y recuperación | US-044, EN-007 | 16 | Purga/hold, observabilidad, backup y restore coordinado | SEC-T13/21/22; QA-T12 |
| S16 | 31–32 | 1.0.0 | Validación integral | EN-008, EN-009 | 16 | ASVS, rendimiento, accesibilidad y regresión; gate de release condicionado al piloto | SEC-T24; QA-T13–20 |
| Reserva móvil | hasta 2 adicionales | — | Incertidumbre, remediación o integración | Sin alcance comprometido | 0 | Replanificación según evidencia | Regresión de cambios |

Los SP se acreditan al cumplir Definition of Done, nunca por porcentaje parcial. US-002 se completa en S04 pero controles mínimos de revocación/sesión se implementan desde S02; no exponer un login inseguro. US-008 contempla publicación del instrumento real solo cuando EN-004 esté listo; el trabajo técnico y las pruebas sintéticas no cierran toda la historia si falta ese criterio. Sprints se refinarán antes de comprometerlos; familias de prueba orientativas, no sustituyen AC individuales. S16 valida y corrige; no promete completar piloto en dos semanas. El hito estable es condicionado al gate, aun si termina la programación.

## 5. Línea metodológica y entregables

EN-004/03.1: definir esquema y versión, tomar catálogo NIST 6/22/106, una unidad puntuable por subcategoría, criterios acumulativos 0–5, evidencias orientativas, aplicabilidad, preguntas auxiliares sin peso extra, referencias, reglas de recomendaciones y traducción ES/EN revisada. Resolver redondeo, todo N/A, SELF_DECLARED, importancia ausente, cohortes comparables y condiciones de cierre antes de codificar ramas respectivas. Prototipar 6–10 rúbricas representativas, calibrar con expertos, luego completar lotes por función. Validar códigos, cobertura, duplicados y niveles; publicar versiones inmutables solo con revisión. Estimación inicial por horas de trabajo humano (independiente de SP, no medida): 2–4 h por rúbrica para redacción y revisión inicial = 212–424 h, más 24–40 h de esquema/calibración, total 236–464 h. No incluye piloto ni retrabajo profundo; recalibrar con primer lote. Traducir y revisar dentro de ese supuesto o estimar aparte si excede. No sustituir revisión humana por generación automática.

EN-010: 3–5 especialistas para revisión del instrumento; piloto exploratorio en 3–5 organizaciones voluntarias, dos evaluadores independientes, protocolo de datos y autorización; registrar concordancia por aplicabilidad y puntuación, acuerdo exacto/±1 y kappa ponderado con IC y límites; meta exploratoria ≥0.70, no certificación. Corregir y versionar, volver a verificar cambios; evaluación independiente de hallazgos críticos. Duración de calendario depende de reclutamiento, disponibilidad, datos y iteraciones; no está estimada. Preparar protocolo y participantes desde alpha, ejecutar piloto controlado sobre beta integrada segura y con instrumento revisado. Sin piloto y revisión, distribuir solo experimental, sin prometer aptitud profesional. En desarrollador individual, reservar capacidad separada para EN-004 (no usar doblemente 20 SP/sprint); en equipo pequeño puede ir en paralelo con responsable distinto. Ejemplo 10 h semanales dedicadas a EN-004 = 24–47 semanas de esfuerzo redondeado, excluye espera/piloto.

## 6. Milestones y gates

| Hito | Entrega | Condiciones de salida |
|---|---|---|
| 0.1.0 Alpha | Entorno reproducible, IAM, organizaciones, catálogo | CI, migraciones, MFA/CSRF/RLS con dos tenants, importación versionada; instrumento real solo revisado/completo; entorno interno |
| 0.2.0 Assessment Engine | Evaluación, respuestas, N/A, objetivos, evidencias, MMAM | Vectores de referencia, criterios acumulativos, integridad, autorización y cuarentena; evaluación vertical sintética |
| 0.3.0 Analytics | Brechas, recomendaciones, dashboard y radar | Exactitud y coherencia API/UI; N/D no se confunde con cero; GPI no equivale a riesgo |
| 0.9.0 Beta | Cierre, snapshots, histórico, PDF/XLSX, retención y recuperación | Cierre atómico, rectificación, permisos de descarga, restore coordinado, regresión; preparación de piloto autorizado |
| 1.0.0 | Release estable | Documento 10 completo, Must aplicables PASS, Should incluidos verificados, ASVS L2 aplicable, sin defectos críticos/altos explotables, rendimiento/restore, instrumento y piloto aprobados, documentación 12 y revisión independiente |

Las versiones 0.x no implican aptitud para uso profesional. API /api/v1 no cambia por cada versión de producto; metodología, instrumento, snapshots y producto versionan separadamente. 2.0: riesgo y planes; 3.0: IA asistida con revisión humana; 4.0: integraciones empresariales. No se estiman fechas ni esfuerzo de esas versiones sin alcance y metodología definidos.

## 7. Organización y recursos

Dueño de producto (alcance y prioridades), desarrollador full-stack (dominio, API y UI), operador/DevSecOps (infra/CI/backup), revisor QA y seguridad (evidencia y gates), experto metodológico (rúbricas/piloto). Una persona puede asumir varios roles, pero revisión de seguridad crítica y validez metodológica necesita independencia. Para equipo pequeño, separar carril software y metodología, y compartir revisión; estimar velocidad de equipo con datos. Entornos local, CI efímero y staging aislado; piloto solo autorizado. Recursos: máquina de desarrollo con virtualización Docker, servidor de staging Linux, storage cifrado y backup externo, DNS/TLS para despliegue, repositorio GitHub y herramientas de pruebas del documento 10. Dimensionamiento final en 12 y pruebas de capacidad; sin costos ni proveedores impuestos.

## 8. Primeras tareas de implementación

S01: (1) consolidar documentos originales, licencia y NOTICE aprobados, README y SECURITY.md, (2) ADR de monolito, almacenamiento y sesión, (3) fijar versiones soportadas y dependencias, (4) estructura backend/frontend/infra/docs/tests, (5) Compose local con DB y Keycloak privados, secretos de desarrollo no reutilizables, (6) migraciones y roles DB runtime/migration, (7) RLS y pruebas de tenant A/B con rol real, (8) auditoría mínima, (9) pipeline lint/types/unit/integration y escaneo secretos/dependencias, (10) smoke reproducible desde clon limpio. No abrir exposición pública de alpha. Prioridad inicial: un corte vertical seguro en lugar de construir 47 tablas y 97 operaciones de una sola vez.

## 9. Gestión de trabajo

GitHub Projects: campos ID, épica, versión, sprint, prioridad, SP, dependencias, responsable, estado, AC, referencia de prueba y evidencia. Issues por US/EN; tareas técnicas vinculadas, defectos BUG y spikes SPIKE; 1 PR de alcance acotado, revisión, checks y registro de decisión. Estados Backlog → Ready → In progress → Review → Testing → Done; Blocked explícito. WIP recomendado de 1 historia activa por desarrollador, más revisión. Sprint planning, actualización breve diaria de bloqueos, review con demo, retrospectiva y refinamiento. Branch principal protegida; ramas cortas feature/fix; commits trazables; tag de release tras gate, changelog, SBOM y digest verificado. No usar datos reales ni secretos en issues públicos. No se ha creado proyecto GitHub ni publicado issues.

Definition of Ready: AC verificables, reglas y dependencias resueltas, contrato y datos de prueba conocidos, permisos/amenazas definidos, tamaño abordable; si incertidumbre, spike timeboxed. Definition of Done: código revisado, pruebas positivas/negativas y RLS cuando aplique, migraciones/rollback o recuperación probados, API/UI coherentes, seguridad y auditoría verificadas, docs actualizadas, evidencia CI enlazada, AC aprobados, sin bloqueantes. No contar documentación como software entregado. Métricas: SP aceptados/sprint, cycle time, defectos escapados, historias bloqueadas, cobertura AC, pruebas obligatorias PASS/aplicables, gates; sin usar puntos como productividad individual.

## 10. Riesgos del proyecto

| ID | Riesgo | Impacto | Tratamiento | Dueño propuesto |
|---|---|---|---|---|
| PR-01 | Subestimación de 106 rúbricas | Alto | Primer lote calibrado, capacidad separada, gate de publicación | Metodología |
| PR-02 | Demora en reclutamiento/piloto | Alto | Protocolo y contactos tempranos, no declarar validación | Producto/metodología |
| PR-03 | Fuga cross-tenant | Crítico | RLS y autorización en cada entrega, pruebas negativas | Seguridad |
| PR-04 | Reglas MMAM ambiguas | Alto | ADR metodológicos, oráculo independiente, versionar | Metodología |
| PR-05 | Dependencia de un desarrollador | Alto | Documentación, PR pequeños, backup de repositorio, revisión externa | Producto |
| PR-06 | Integración OIDC y worker más compleja | Alto | Spikes, pruebas reales tempranas, límites de alcance | Desarrollo |
| PR-07 | Scope creep | Alto | MoSCoW y control de cambios, v2+ fuera de v1 | Producto |
| PR-08 | Fallos de rendimiento/restore | Alto | Ensayos progresivos, staging representativo, ajustar capacidad | Operación |
| PR-09 | Seguridad/licencias de dependencias | Alto | Inventario, SBOM, parches y revisión de atribuciones | DevSecOps |
| PR-10 | Inconsistencia entre documentos | Alto | Fuente canónica por contrato, reconciliar SRS/DB/API/AC/SEC | Desarrollo/QA |

Revisar en cada sprint, asignar responsable real y fecha de revisión. Estos son riesgos de planificación, no amenazas STRIDE ni módulo de riesgo de clientes. No aceptar riesgo crítico de aislamiento por presión de calendario.

## 11. Decisiones y limitaciones

Se conserva línea base 278 SP y distribución de 07. Se propone secuencia de 16 sprints, capacidad hipotética 20, 20% contingencia, 1 sprint móvil de reserva, horas de EN-004 y gestión de trabajo. Se ha comprobado unicidad de 40 US, 8 EN estimados, totales por versión y capacidad por sprint. No se estima EN-010 ni se fija una fecha de producción. Los archivos canónicos previos deben reconciliarse, incluyendo subrequisitos SRS, OpenAPI, permisos, retención y reglas metodológicas pendientes; los cambios de 08–10 pueden elevar esfuerzo. No se han programado módulos ni ejecutado pruebas ni publicado en GitHub. Próximo documento: `docs/12-deployment-guide.md`; completar 03.1 antes de publicar instrumento real.
