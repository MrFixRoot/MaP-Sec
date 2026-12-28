# 06 — MaP-Sec: Use Case Specification (UCS)

| Atributo | Valor |
|---|---|
| Identificador | MAP-SEC-UCS-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto objetivo | MaP-Sec 1.0.0; extensión conceptual 2.0 |
| Ruta | `docs/06-use-cases.md` |
| Dependencias | MAP-SEC-SRS-001, MAP-SEC-METH-001, MAP-SEC-SAD-001, MAP-SEC-DBD-001 |

## 1. Propósito y alcance

Especificar objetivos de usuario, actores, precondiciones, desencadenantes, flujo principal, alternativas, excepciones, postcondiciones y trazabilidad. Los casos de uso describen comportamiento esperado, no endpoints ni pruebas ya ejecutadas. Se incluyen 36 casos v1.0 y cuatro casos conceptuales v2.0. Radar, Excel y comparación histórica son objetivos secundarios de v1.0; el MVP prioritario permite una evaluación documentada completa con PDF. No se incluyen IA, conectores, certificación NIST ni evaluación completa de Tiers. El instrumento 03.1 (106 rúbricas) y su validación siguen pendientes.

## 2. Actores y autorización

| ID | Código | Actor | Ámbito |
|---|---|---|---|
| ACT-01 | SA | Super Administrator | Instancia, organizaciones, catálogo, identidad global y auditoría global; sin acceso implícito al contenido tenant |
| ACT-02 | OA | Organization Administrator | Organización, unidades, membresías, asignaciones y resultados autorizados |
| ACT-03 | EV | Evaluator | Evaluaciones asignadas, calificación, validación, objetivos, recomendaciones, cierre y rectificación con permisos |
| ACT-04 | CO | Contributor | Unidades asignadas, observaciones, aportes, solicitud N/A y evidencias; no fija puntuación definitiva |
| ACT-05 | AU | Auditor | Lectura de evaluaciones, evidencias y auditoría autorizadas; no modifica resultados |
| ACT-06 | EX | Executive | Indicadores e informes ejecutivos autorizados, sin evidencias detalladas por defecto |
| ACT-07 | IdP | Identity Provider | Autenticación OIDC, MFA, recuperación de acceso |
| ACT-08 | Scanner | File Scanner | Inspección de archivos en cuarentena |

MMAM, worker, persistencia y reportes son componentes internos, no actores externos. Roles humanos son contextuales y no mutuamente excluyentes. Un actor con múltiples roles puede ejercer permisos explícitos de cada uno, sujeto a separación de funciones. La mención de actores en cada ficha no concede todos los subflujos: las restricciones por rol del flujo prevalecen. Todos los usuarios autenticados pueden cerrar sesión y cambiar idioma. SA puede administrar identidades globales; OA administra membresías de su tenant, no identidades de otros. La provisión inicial de SA se realiza por operador autorizado fuera del flujo ordinario. MFA obligatorio para SA/OA/EV; política configurable más estricta para otros roles.

| Operación | SA | OA | EV | CO | AU | EX |
|---|---|---|---|---|---|---|
| Administrar instancia / crear tenant / publicar instrumento | Sí | — | — | — | — | — |
| Departamentos y membresías de tenant | — | Sí | — | — | — | — |
| Crear evaluación | — | Sí | Sí | — | — | — |
| Asignar participantes | — | Sí | — | — | — | — |
| Aportar información y evidencias | — | — | Sí | Asignadas | — | — |
| Calificar / resolver N/A / validar respaldo | — | — | Sí | — | — | — |
| Definir y aprobar objetivos / recomendaciones / cerrar | — | — | Sí | — | — | — |
| Consultar resultados | — | Sí | Sí | Unidades asignadas | Sí | Resumen |
| Consultar evidencias detalladas | — | — | Sí | Asignadas | Sí | — |
| Exportar informes | — | Sí | Sí | — | Sí | Ejecutivos |
| Auditoría global | Sí | — | — | — | — | — |
| Auditoría tenant | — | Sí | — | — | Sí | — |

Sí significa permiso candidato, no autorización universal. OA puede solicitar exportación sin acceso implícito a anexos confidenciales: plantilla y campos deben respetar permisos del solicitante. La retención exige permiso separado de lectura y no habilita contenido. La revisión independiente se recomienda para alto impacto; AU permanece de solo lectura salvo que posea también rol EV con asignación y separación de funciones aplicable. No crear permisos de aprobación de riesgos en v1.0.

## 3. Reglas transversales

| Código | Regla | Relación SRS |
|---|---|---|
| G01 | Denegación por defecto; sesión, rol, tenant, membresía, asignación, estado y permiso de objeto verificados en servidor; RLS adicional. | RNF-01/02/06, RF-02 |
| G02 | OIDC/BFF, MFA según política; tokens en servidor, sesiones revocables, recuperación delegada al IdP. | RF-02.03/04, RNF-05/06 |
| G03 | Mutaciones sensibles y denegaciones relevantes auditadas; no guardar secretos; historial no se destruye por desactivación. | RF-16, RNF-09/14/18 |
| G04 | Catálogo, metodología, instrumento y reglas versionados; publicaciones inmutables; origen oficial diferenciado de traducciones y contenido propio. | RF-04, RF-17, RNF-19 |
| G05 | Estados DRAFT/IN_PROGRESS/UNDER_REVIEW/COMPLETED/ARCHIVED; control optimista y bloqueo común en cambios de contenido. Alcance se congela al iniciar (propuesta). | RF-03, RN-11/12 |
| G06 | Score entero 0–5 y acumulativo en niveles 1–5; 0 requiere ausencia confirmada; falta de datos es PENDING; peso 1 por unidad. | RN-01/02/05/06, RF-05 |
| G07 | N/A solicitada no excluye cobertura; N/A aprobada requiere justificación y aprobación, sin score; fuera de alcance es distinto. | RN-03/07, RF-05.03 |
| G08 | Escaneo y revisión metodológica separados; archivo no suma score; suficiencia ligada a entradas vigentes; acceso privado y retención controlada. | RN-10, RF-06, RNF-07/18 |
| G09 | Metas por subcategoría; brecha positiva max(0, objetivo−actual); desconocida si faltan datos; prioridad no es riesgo. | RN-04/08/09, RF-08 |
| G10 | MMAM determinista; MMI/MMP, ACI, EVI, MGI, GPI y MEI independientes; denominadores vacíos NULL; resultados abiertos provisionales; comparación sobre pares compatibles. | RN-06/07/13/16, RF-07/08/11/12/15 |
| G11 | Recomendaciones versionadas, orientativas, revisión humana; prioridad contextual; sin IA obligatoria. | RN-14, RF-10 |
| G12 | Cierre formal DOCUMENTED, sin pendientes, con N/A resueltas, sustento suficiente vigente y objetivos aprobados; solo evaluador autorizado; revisión independiente si política lo exige. | RN-12/13, RF-03/05/06/07/08 |
| G13 | Snapshot y auditoría atómicos; cierre inmutable; rectificación en nueva revisión, reevaluación en evaluación distinta; sin certificación oficial NIST. | RN-11/15/16, RF-03/15 |
| G14 | Jobs durables, reintentos idempotentes, revalidación de permisos al ejecutar y descargar; informes provisionales etiquetados. | RF-14, RNF-02/07/11/14 |
| G15 | Riesgo independiente y planes de mejora v2.0; acciones terminadas no aumentan madurez sin reevaluación. | RN-09/15, RF-09/13 |

Los códigos G son agrupaciones de reglas para estas fichas, no sustituyen los RN originales. En todas las excepciones se preservan datos válidos y se devuelve error controlado sin detalles sensibles. En todas las mutaciones se aplica auditoría conforme a G03. En ausencia de permiso o tenant válido, no se inicia la operación. Las lecturas no modifican puntuaciones. Si existe conflicto de versión, no sobrescribir silenciosamente. En UNDER_REVIEW solo se permiten decisiones de revisión (N/A, evidencia, suficiencia, recomendaciones); cambios en score, alcance, objetivos o aportes ordinarios requieren devolución a IN_PROGRESS. Si se cambia alcance congelado, se requiere rectificación controlada; para una revisión no finalizada, cancelar/sustituir borrador mediante procedimiento auditado aún por definir, nunca dos revisiones editables. No se presupone que la modalidad SELF_DECLARED pueda cerrarse formalmente.

## 4. Diagramas

### 4.1. Vista UML de casos de uso (PlantUML)

El siguiente código usa el límite del sistema y asociaciones; las relaciones include se reservan a comportamiento obligatorio reutilizado, no representan una secuencia cronológica. PlantUML requiere renderer compatible.

```plantuml
@startuml
left to right direction
actor "Super Administrator" as SA
actor "Organization Administrator" as OA
actor Evaluator as EV
actor Contributor as CO
actor Auditor as AU
actor Executive as EX
actor "Identity Provider" as IDP
actor "File Scanner" as SC
rectangle "MaP-Sec v1.0" {
  usecase "UC-001 Iniciar sesión" as Login
  usecase "UC-004 Gestionar organizaciones" as Org
  usecase "UC-008 Publicar instrumento" as Cat
  usecase "UC-010 Crear evaluación" as Create
  usecase "UC-011 Asignar participantes" as Assign
  usecase "UC-013 Calificar / aportar" as Score
  usecase "UC-016 Adjuntar evidencia" as Evidence
  usecase "UC-018 Validar suficiencia" as Suff
  usecase "UC-019 Aprobar objetivos" as Target
  usecase "UC-026 Finalizar" as Close
  usecase "Verificar condiciones de cierre" as Verify
  usecase "UC-029 Consultar dashboard" as Dash
  usecase "UC-031 Solicitar informe" as Report
  usecase "UC-034 Consultar auditoría" as Audit
}
SA -- Login
SA -- Org
SA -- Cat
SA -- Audit
OA -- Create
OA -- Assign
OA -- Dash
OA -- Report
OA -- Audit
EV -- Create
EV -- Score
EV -- Evidence
EV -- Suff
EV -- Target
EV -- Close
EV -- Dash
EV -- Report
CO -- Score
CO -- Evidence
AU -- Dash
AU -- Report
AU -- Audit
EX -- Dash
EX -- Report
IDP -- Login
SC -- Evidence
Close ..> Verify : <<include>>
note right of Verify
  Subflujo obligatorio de UC-026;
  no es un nuevo caso del catálogo.
end note
@enduml
```

Todos los roles humanos se autentican mediante UC-001; se omiten asociaciones repetitivas por legibilidad. El diagrama es una vista parcial: las fichas y la matriz son la especificación completa.

### 4.2. Actividad principal (Mermaid, compatible con GitHub)

```mermaid
flowchart TD
 A[UC-001 y 003 Autenticación y tenant] --> B[UC-010 Crear evaluación]
 B --> C[UC-011 Asignar participantes]
 C --> D[UC-012 Iniciar evaluación]
 D --> E[UC-013 Calificar y aportar información]
 E --> F[UC-016 a 018 Evidencias y suficiencia]
 F --> G[UC-019 Perfil objetivo]
 G --> H[UC-020 a 023 Madurez, brechas y recomendaciones]
 H --> I[UC-024 Enviar a revisión]
 I --> J{Condiciones de cierre satisfechas}
 J -->|No| K[UC-025 Devolver para correcciones]
 K --> E
 J -->|Sí| L[UC-026 Finalizar y congelar snapshot]
 L --> M[UC-029 a 032 Dashboard e informes]
 L --> N[UC-033 Comparar histórico]
```

Las actividades de calificación, evidencia, objetivos y análisis se pueden intercalar durante IN_PROGRESS. El cálculo preliminar no requiere cierre.

```mermaid
stateDiagram-v2
 [*] --> DRAFT: UC-010
 DRAFT --> IN_PROGRESS: UC-012
 IN_PROGRESS --> UNDER_REVIEW: UC-024
 UNDER_REVIEW --> IN_PROGRESS: UC-025
 UNDER_REVIEW --> COMPLETED: UC-026
 COMPLETED --> ARCHIVED: UC-027
```

UC-028 crea una revisión distinta DRAFT, no una transición de COMPLETED a DRAFT.

## 5. Catálogo de casos de uso

| ID | Caso | Actores | Requisitos | Prioridad | Versión |
|---|---|---|---|---|---|
| UC-001 | Iniciar sesión | SA/OA/EV/CO/AU/EX + IdP | RF-02.03, RF-02.04 | Alta | 1.0 |
| UC-002 | Cerrar sesión o recuperar acceso | SA/OA/EV/CO/AU/EX + IdP | RF-02.03, RF-02.04 | Alta | 1.0 |
| UC-003 | Seleccionar organización | OA/EV/CO/AU/EX | RF-01, RF-02.02 | Alta | 1.0 |
| UC-004 | Gestionar organizaciones | SA | RF-01.01, RF-01.02 | Alta | 1.0 |
| UC-005 | Gestionar departamentos y alcance organizacional | OA | RF-01.03 | Alta | 1.0 |
| UC-006 | Gestionar usuarios y membresías | SA/OA | RF-02.01, RF-02.02 | Alta | 1.0 |
| UC-007 | Asignar roles y revocar permisos | SA/OA | RF-02.02 | Alta | 1.0 |
| UC-008 | Importar y publicar catálogo e instrumento | SA | RF-04.01, RF-04.02, RF-04.04, RF-17.02 | Alta | 1.0 |
| UC-009 | Consultar catálogo y cuestionario | SA/OA/EV/CO/AU/EX | RF-04.01, RF-04.02, RF-04.03, RF-17.02 | Alta | 1.0 |
| UC-010 | Crear evaluación | OA/EV | RF-03.01, RF-04.04 | Alta | 1.0 |
| UC-011 | Asignar participantes a evaluación | OA | RF-03.02 | Alta | 1.0 |
| UC-012 | Iniciar o reanudar evaluación | EV | RF-03.03, RF-03.04, RF-04.03, RF-05.04 | Alta | 1.0 |
| UC-013 | Registrar información y calificar unidad | EV/CO | RF-05.01, RF-05.02, RF-03.04 | Alta | 1.0 |
| UC-014 | Solicitar exclusión N/A | EV/CO | RF-05.01, RF-05.03 | Alta | 1.0 |
| UC-015 | Resolver exclusión N/A | EV | RF-05.03, RF-07.03 | Alta | 1.0 |
| UC-016 | Registrar y adjuntar evidencia | EV/CO + Scanner | RF-06.01, RF-06.02, RF-06.04 | Alta | 1.0 |
| UC-017 | Revisar evidencia individual | EV | RF-06.03, RF-06.04 | Alta | 1.0 |
| UC-018 | Validar suficiencia de evidencia por unidad | EV | RF-06.03, RF-07.04 | Alta | 1.0 |
| UC-019 | Definir y aprobar perfil objetivo | EV | RF-08.01 | Alta | 1.0 |
| UC-020 | Consultar cálculo de madurez y cobertura | OA/EV/CO/AU/EX | RF-07.01, RF-07.02, RF-07.03, RF-07.04 | Alta | 1.0 |
| UC-021 | Consultar brechas y prioridades | OA/EV/CO/AU/EX | RF-08.02, RF-08.03, RF-08.04, RF-10.03 | Alta | 1.0 |
| UC-022 | Generar recomendaciones | EV | RF-10.01, RF-10.03 | Alta | 1.0 |
| UC-023 | Revisar y aprobar recomendaciones | EV | RF-10.02, RF-10.03 | Alta | 1.0 |
| UC-024 | Enviar evaluación a revisión | EV | RF-03.03, RF-05.04 | Alta | 1.0 |
| UC-025 | Devolver evaluación para correcciones | EV | RF-03.03, RF-03.04 | Alta | 1.0 |
| UC-026 | Finalizar evaluación | EV | RF-03.03, RF-03.05, RF-07, RF-08 | Alta | 1.0 |
| UC-027 | Archivar evaluación finalizada | EV | RF-03.03, RF-03.05, RF-15.01 | Media | 1.0 |
| UC-028 | Rectificar evaluación finalizada | EV | RF-03.05, RF-15.01 | Alta | 1.0 |
| UC-029 | Consultar dashboard | OA/EV/AU/EX | RF-11.01, RF-11.02, RF-11.03 | Alta | 1.0 |
| UC-030 | Visualizar gráfico radar | OA/EV/AU/EX | RF-12.01, RF-12.02 | Media | 1.0 |
| UC-031 | Solicitar generación de informe PDF o Excel | OA/EV/AU/EX | RF-14.01, RF-14.02, RF-14.03 | Alta PDF / Media Excel | 1.0 |
| UC-032 | Consultar estado y descargar informe | OA/EV/AU/EX | RF-14.03 | Alta | 1.0 |
| UC-033 | Comparar evaluaciones históricas | OA/EV/AU/EX | RF-15.01, RF-15.02 | Media | 1.0 |
| UC-034 | Consultar registros de auditoría | SA/OA/AU | RF-16.01, RF-16.02 | Alta | 1.0 |
| UC-035 | Gestionar configuración e idioma | SA/OA/EV/CO/AU/EX | RF-17.01, RF-17.02 | Alta | 1.0 |
| UC-036 | Gestionar acceso y retención de evidencia | EV/CO/AU/OA/SA | RF-06.04, RNF-07, RNF-18 | Alta | 1.0 |
| UC-037 | Registrar y evaluar escenario de riesgo | EV | RF-09.01, RF-09.02 | Alta | 2.0 |
| UC-038 | Gestionar tratamiento y riesgo residual | EV/OA | RF-09.03 | Alta | 2.0 |
| UC-039 | Crear plan de mejora | EV/OA | RF-13.01, RF-13.02 | Alta | 2.0 |
| UC-040 | Dar seguimiento a acciones de mejora | EV/OA/CO | RF-13.02, RF-13.03 | Alta | 2.0 |

## 6. Especificación individual

### UC-001 — Iniciar sesión

**Objetivo:** Iniciar sesión de forma autorizada y trazable.

**Actor(es):** SA/OA/EV/CO/AU/EX + IdP. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario solicita acceso.

**Precondiciones:** Identidad habilitada en IdP y cuenta MaP-Sec autorizada o alta controlada. Aplican las reglas transversales.

**Flujo principal:**

1. Solicitar autenticación OIDC.
2. Completar autenticación y MFA según política.
3. Validar respuesta OIDC en backend.
4. Crear sesión opaca y mostrar organizaciones permitidas.

**Flujos alternativos:** Si existe sesión válida, continuar sin nuevo inicio cuando la política lo permita; sin membresías, mostrar acceso limitado.

**Excepciones y garantía mínima:** Credencial inválida, MFA insuficiente, callback inválido o identidad desactivada: denegar sin sesión y auditar sin secretos.

**Postcondiciones de éxito:** Sesión válida con identidad verificada; ningún acceso tenant implícito.

**Reglas:** G01, G02. **Trazabilidad:** RF-02.03, RF-02.04.

### UC-002 — Cerrar sesión o recuperar acceso

**Objetivo:** Cerrar sesión o recuperar acceso de forma autorizada y trazable.

**Actor(es):** SA/OA/EV/CO/AU/EX + IdP. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario solicita salida o recuperación.

**Precondiciones:** Para salir, sesión existente; para recuperar, acceso a flujo del IdP. Aplican las reglas transversales.

**Flujo principal:**

1. Elegir salir.
2. Revocar sesión local y limpiar cookie/caché.
3. Solicitar cierre federado cuando proceda.
4. Mostrar pantalla de acceso.

**Flujos alternativos:** Si olvidó credenciales, redirigir al proceso seguro del IdP sin enumerar cuentas; autenticarse de nuevo tras recuperación.

**Excepciones y garantía mínima:** Si IdP no responde, mantener revocación local; recuperación no se realiza localmente.

**Postcondiciones de éxito:** Sesión local inválida tras salida; recuperación gestionada por IdP.

**Reglas:** G01, G02. **Trazabilidad:** RF-02.03, RF-02.04.

### UC-003 — Seleccionar organización

**Objetivo:** Seleccionar organización de forma autorizada y trazable.

**Actor(es):** OA/EV/CO/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario selecciona tenant.

**Precondiciones:** Sesión válida; membresía activa. Aplican las reglas transversales.

**Flujo principal:**

1. Listar solo membresías autorizadas.
2. Seleccionar organización.
3. Verificar membresía y estado.
4. Establecer contexto transaccional y cargar permisos.

**Flujos alternativos:** Si hay una organización, seleccionarla automáticamente; si hay varias, permitir cambio limpiando caché.

**Excepciones y garantía mínima:** Membresía revocada o tenant ajeno: denegar; no exponer existencia de recursos.

**Postcondiciones de éxito:** Contexto autorizado; datos de otra organización no se mezclan.

**Reglas:** G01, G02. **Trazabilidad:** RF-01, RF-02.02.

### UC-004 — Gestionar organizaciones

**Objetivo:** Gestionar organizaciones de forma autorizada y trazable.

**Actor(es):** SA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Administrador registra, edita o desactiva tenant.

**Precondiciones:** Permiso global explícito. Aplican las reglas transversales.

**Flujo principal:**

1. Introducir código y datos mínimos.
2. Validar unicidad y campos.
3. Crear o actualizar organización.
4. Registrar operación administrativa.

**Flujos alternativos:** Desactivar organización conservando historial y bloqueando acceso operativo; reactivar según política.

**Excepciones y garantía mínima:** Código duplicado o actor sin permiso: rechazar sin cambio.

**Postcondiciones de éxito:** Organización registrada o actualizada; no se concede acceso al contenido por crearla.

**Reglas:** G01, G03. **Trazabilidad:** RF-01.01, RF-01.02.

### UC-005 — Gestionar departamentos y alcance organizacional

**Objetivo:** Gestionar departamentos y alcance organizacional de forma autorizada y trazable.

**Actor(es):** OA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Administrador configura estructura.

**Precondiciones:** Organización activa y permiso de administración. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar unidad padre si procede.
2. Registrar código y nombre.
3. Validar jerarquía y pertenencia.
4. Guardar estructura.

**Flujos alternativos:** Desactivar unidad sin borrar referencias históricas.

**Excepciones y garantía mínima:** Código duplicado, ciclo o padre ajeno: rechazar.

**Postcondiciones de éxito:** Estructura disponible para definir alcance; nombres históricos preservados.

**Reglas:** G01, G03. **Trazabilidad:** RF-01.03.

### UC-006 — Gestionar usuarios y membresías

**Objetivo:** Gestionar usuarios y membresías de forma autorizada y trazable.

**Actor(es):** SA/OA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Alta, modificación o baja de acceso.

**Precondiciones:** SA para identidad global; OA solo para membresía de su tenant. Aplican las reglas transversales.

**Flujo principal:**

1. Identificar usuario por vínculo OIDC verificado.
2. Crear o vincular identidad autorizada.
3. Asignar membresía activa según ámbito.
4. Registrar operación.

**Flujos alternativos:** OA invita identidad existente o inicia alta controlada vía IdP; SA desactiva cuenta global cuando proceda.

**Excepciones y garantía mínima:** Identidad ambigua o usuario no autorizado: no vincular por correo solamente; si falla IdP, mostrar estado de alta incompleta sin acceso.

**Postcondiciones de éxito:** Identidad y membresía coherentes; historial conservado.

**Reglas:** G01, G02, G03. **Trazabilidad:** RF-02.01, RF-02.02.

### UC-007 — Asignar roles y revocar permisos

**Objetivo:** Asignar roles y revocar permisos de forma autorizada y trazable.

**Actor(es):** SA/OA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Administrador modifica permisos.

**Precondiciones:** Actor autorizado a delegar el rol en el ámbito correspondiente. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar identidad o membresía.
2. Mostrar roles delegables.
3. Asignar o retirar rol.
4. Invalidar acceso afectado y auditar.

**Flujos alternativos:** Revocar membresía sin eliminar historial; SA gestiona roles globales, OA roles organizacionales.

**Excepciones y garantía mínima:** Intento de autoescalada, rol fuera del ámbito o último administrador sin alternativa: rechazar según política.

**Postcondiciones de éxito:** Permisos vigentes aplicados en siguientes operaciones; revocación efectiva según diseño de sesiones.

**Reglas:** G01, G02, G03. **Trazabilidad:** RF-02.02.

### UC-008 — Importar y publicar catálogo e instrumento

**Objetivo:** Importar y publicar catálogo e instrumento de forma autorizada y trazable.

**Actor(es):** SA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Operador prepara versión de referencia.

**Precondiciones:** Fuente identificada y permiso de publicación. Aplican las reglas transversales.

**Flujo principal:**

1. Importar catálogo en borrador y registrar fuente/hash.
2. Vincular versión metodológica e instrumento.
3. Validar jerarquía, correspondencia, rúbricas y reglas.
4. Publicar versión inmutable y registrar auditoría.

**Flujos alternativos:** Corregir borrador; retirar versión para nuevas evaluaciones manteniendo las existentes; traducciones identificadas.

**Excepciones y garantía mínima:** Fuente no verificable, unidad duplicada, rúbrica incompleta o modificación de versión publicada: rechazar publicación.

**Postcondiciones de éxito:** Versión publicada lista para selección; versiones históricas intactas.

**Reglas:** G03, G04. **Trazabilidad:** RF-04.01, RF-04.02, RF-04.04, RF-17.02.

### UC-009 — Consultar catálogo y cuestionario

**Objetivo:** Consultar catálogo y cuestionario de forma autorizada y trazable.

**Actor(es):** SA/OA/EV/CO/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario consulta framework o pregunta autorizada.

**Precondiciones:** Sesión válida y catálogo visible; permiso de recurso si se consulta evaluación. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar versión.
2. Mostrar funciones, categorías y subcategorías.
3. Abrir pregunta y criterios asociados.
4. Aplicar filtros solicitados.

**Flujos alternativos:** Consultar versión histórica fijada a revisión; mostrar texto original si traducción no disponible.

**Excepciones y garantía mínima:** Versión no visible o evaluación ajena: denegar sin revelar datos.

**Postcondiciones de éxito:** Catálogo consultado sin modificarlo.

**Reglas:** G01, G04. **Trazabilidad:** RF-04.01, RF-04.02, RF-04.03, RF-17.02.

### UC-010 — Crear evaluación

**Objetivo:** Crear evaluación de forma autorizada y trazable.

**Actor(es):** OA/EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario inicia nueva evaluación.

**Precondiciones:** Organización activa; permiso de creación; instrumento publicado y utilizable. Aplican las reglas transversales.

**Flujo principal:**

1. Introducir nombre, período, contexto y alcance.
2. Seleccionar instrumento y evaluador autorizado.
3. Materializar unidades y respuestas pendientes dentro del alcance.
4. Guardar evaluación y revisión 1 DRAFT en una transacción.

**Flujos alternativos:** Guardar borrador sin iniciar; registrar modalidad SELF_DECLARED como provisional si se habilita.

**Excepciones y garantía mínima:** Período inválido, código duplicado, versión retirada para nuevos usos o fallo transaccional: rechazar sin creación parcial.

**Postcondiciones de éxito:** Evaluación DRAFT con versiones fijadas, alcance y asignación inicial.

**Reglas:** G01, G04, G05. **Trazabilidad:** RF-03.01, RF-04.04.

### UC-011 — Asignar participantes a evaluación

**Objetivo:** Asignar participantes a evaluación de forma autorizada y trazable.

**Actor(es):** OA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Administrador organiza equipo.

**Precondiciones:** Revisión editable; miembros activos del mismo tenant. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar evaluación.
2. Elegir evaluadores, colaboradores y auditores.
3. Definir alcance completo o unidades asignadas.
4. Validar roles y guardar asignaciones.

**Flujos alternativos:** Retirar o reasignar participación conservando trazabilidad; para histórico, gestionar acceso de lectura por permiso sin alterar contenido cerrado.

**Excepciones y garantía mínima:** Miembro ajeno, rol incompatible o falta de evaluador responsable: rechazar cambio inválido.

**Postcondiciones de éxito:** Equipo autorizado actualizado; acceso revocado cuando corresponda.

**Reglas:** G01, G03, G05. **Trazabilidad:** RF-03.02.

### UC-012 — Iniciar o reanudar evaluación

**Objetivo:** Iniciar o reanudar evaluación de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador abre evaluación asignada.

**Precondiciones:** DRAFT o IN_PROGRESS; versión fija; alcance y asignación válidos. Aplican las reglas transversales.

**Flujo principal:**

1. Verificar alcance y condiciones iniciales.
2. Confirmar inicio si DRAFT.
3. Cambiar a IN_PROGRESS y congelar alcance.
4. Mostrar progreso y recuperar respuestas guardadas.

**Flujos alternativos:** Si ya IN_PROGRESS, reanudar sin reiniciar; si necesita cambiar alcance congelado, utilizar procedimiento de revisión según política.

**Excepciones y garantía mínima:** Revisión cerrada o sin asignación: impedir edición; conflicto de versión: recargar.

**Postcondiciones de éxito:** Evaluación en progreso; datos previos intactos.

**Reglas:** G01, G04, G05. **Trazabilidad:** RF-03.03, RF-03.04, RF-04.03, RF-05.04.

### UC-013 — Registrar información y calificar unidad

**Objetivo:** Registrar información y calificar unidad de forma autorizada y trazable.

**Actor(es):** EV/CO. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Participante abre unidad asignada.

**Precondiciones:** IN_PROGRESS; unidad dentro del alcance; permiso y versión vigentes. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar pregunta y rúbrica.
2. CO aporta observaciones y evidencias sin fijar calificación.
3. EV registra verificaciones de criterios, score entero 0–5 y justificación.
4. Validar nivel acumulativo y guardar historial.
5. Actualizar progreso e invalidar respaldo afectado.

**Flujos alternativos:** Dejar PENDING si falta información; confirmar cero solo con ausencia sustentada; editar respuesta en progreso.

**Excepciones y garantía mínima:** Score inválido, criterio obligatorio incumplido, revisión cerrada o cambio concurrente: rechazar y conservar datos anteriores.

**Postcondiciones de éxito:** Información guardada; SCORED solo por EV autorizado; respaldo pendiente si cambió entrada.

**Reglas:** G01, G05, G06, G08. **Trazabilidad:** RF-05.01, RF-05.02, RF-03.04.

### UC-014 — Solicitar exclusión N/A

**Objetivo:** Solicitar exclusión N/A de forma autorizada y trazable.

**Actor(es):** EV/CO. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Participante identifica práctica posiblemente no aplicable.

**Precondiciones:** IN_PROGRESS; unidad asignada y dentro de alcance. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar solicitar N/A.
2. Explicar razón contextual y adjuntar sustento si procede.
3. Validar justificación y conservar historial.
4. Registrar NA_REQUESTED sin puntuación.

**Flujos alternativos:** Retirar solicitud antes de decisión y dejar PENDING para reevaluar.

**Excepciones y garantía mínima:** Sin razón, o exclusión usada solo por falta de implementación: rechazar o devolver para corrección.

**Postcondiciones de éxito:** Solicitud pendiente; sigue en denominador de cobertura; no participa en madurez.

**Reglas:** G01, G05, G06, G07. **Trazabilidad:** RF-05.01, RF-05.03.

### UC-015 — Resolver exclusión N/A

**Objetivo:** Resolver exclusión N/A de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador revisa solicitud.

**Precondiciones:** NA_REQUESTED; EV asignado con permiso; revisión IN_PROGRESS o UNDER_REVIEW. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar justificación y contexto.
2. Verificar aplicabilidad real.
3. Aprobar o rechazar con razón.
4. Registrar actor, fecha y actualizar indicadores.

**Flujos alternativos:** Si rechazada, retornar PENDING sin score; si requiere información, mantener solicitud y solicitar corrección.

**Excepciones y garantía mínima:** Aprobación sin autorización, sin razón o con score no nulo: rechazar.

**Postcondiciones de éxito:** NA_APPROVED excluida de cobertura y madurez, o PENDING si rechazada; historial conservado.

**Reglas:** G01, G05, G07. **Trazabilidad:** RF-05.03, RF-07.03.

### UC-016 — Registrar y adjuntar evidencia

**Objetivo:** Registrar y adjuntar evidencia de forma autorizada y trazable.

**Actor(es):** EV/CO + Scanner. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Participante aporta sustento.

**Precondiciones:** IN_PROGRESS; asignación válida; cuota y formatos permitidos. Aplican las reglas transversales.

**Flujo principal:**

1. Registrar título, tipo, procedencia y vínculo a unidad.
2. Si hay archivo, validar tamaño y formato y calcular hash.
3. Guardar privado en cuarentena y encolar escaneo.
4. Procesar resultado técnico y permitir acceso solo si CLEAN y AVAILABLE.

**Flujos alternativos:** Registrar entrevista/observación sin archivo; reutilizar evidencia del mismo tenant solo con autorización explícita.

**Excepciones y garantía mínima:** Archivo inválido, cuota superada, contenido bloqueado, fallo de escaneo o almacenamiento: no habilitar descarga; registrar estado recuperable.

**Postcondiciones de éxito:** Evidencia vinculada, PRESENTED metodológicamente; archivo con estado técnico independiente.

**Reglas:** G01, G05, G08. **Trazabilidad:** RF-06.01, RF-06.02, RF-06.04.

### UC-017 — Revisar evidencia individual

**Objetivo:** Revisar evidencia individual de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador examina evidencia presentada.

**Precondiciones:** Revisión IN_PROGRESS o UNDER_REVIEW; vínculo y acceso autorizados; archivo disponible si existe. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar evidencia y procedencia.
2. Evaluar pertinencia, autenticidad, vigencia, integridad y representatividad.
3. Registrar VALIDATED o REJECTED con justificación.
4. Conservar revisión histórica.

**Flujos alternativos:** Dejar UNDER_REVIEW si requiere comprobaciones; solicitar nueva evidencia.

**Excepciones y garantía mínima:** Archivo bloqueado, purgado o no autorizado: impedir acceso y no declarar validado sin sustento alternativo.

**Postcondiciones de éxito:** Revisión metodológica registrada; no cambia score automáticamente.

**Reglas:** G01, G05, G08. **Trazabilidad:** RF-06.03, RF-06.04.

### UC-018 — Validar suficiencia de evidencia por unidad

**Objetivo:** Validar suficiencia de evidencia por unidad de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador verifica respaldo de calificación.

**Precondiciones:** Unidad SCORED; revisión IN_PROGRESS o UNDER_REVIEW; evidencia y rúbrica accesibles. Aplican las reglas transversales.

**Flujo principal:**

1. Examinar score, criterios y conjunto de evidencias.
2. Evaluar suficiencia frente a nivel asignado.
3. Registrar decisión y huella de entradas vigentes.
4. Actualizar EVI calculado por MMAM.

**Flujos alternativos:** Declarar insuficiente y solicitar nuevas pruebas; cero confirmado puede estar respaldado.

**Excepciones y garantía mínima:** Cambio concurrente, evidencia contradictoria no resuelta o intento de validar sin criterio: no registrar suficiencia vigente.

**Postcondiciones de éxito:** Suficiencia registrada e invalidable ante cambios relevantes; EVI actualizado.

**Reglas:** G01, G06, G08. **Trazabilidad:** RF-06.03, RF-07.04.

### UC-019 — Definir y aprobar perfil objetivo

**Objetivo:** Definir y aprobar perfil objetivo de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador establece objetivos.

**Precondiciones:** DRAFT o IN_PROGRESS; unidad dentro de alcance; contexto organizacional disponible. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar objetivo entero 0–5 por unidad.
2. Justificar meta y plazo cuando corresponda.
3. Registrar importancia 1–3 si se requiere priorización.
4. Aprobar objetivo con actor y fecha autorizados.

**Flujos alternativos:** Definir objetivos preliminares antes de calificar; revisar meta con razón y volver a aprobar en progreso.

**Excepciones y garantía mínima:** Objetivo fuera de rango, unidad ajena o revisión cerrada: rechazar.

**Postcondiciones de éxito:** Perfil objetivo versionado en revisión; brechas calculables cuando exista score.

**Reglas:** G01, G05, G09. **Trazabilidad:** RF-08.01.

### UC-020 — Consultar cálculo de madurez y cobertura

**Objetivo:** Consultar cálculo de madurez y cobertura de forma autorizada y trazable.

**Actor(es):** OA/EV/CO/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario consulta indicadores autorizados.

**Precondiciones:** Revisión accesible; instrumento y método fijados. Aplican las reglas transversales.

**Flujo principal:**

1. Obtener entradas consistentes o snapshot cerrado.
2. Ejecutar MMAM solo para borrador vigente.
3. Calcular MMI, MMP, ACI, EVI y distribución.
4. Mostrar denominadores, alcance y estado del resultado.

**Flujos alternativos:** Si no hay calificaciones, madurez sin datos; todas N/A aprobadas: cobertura sin datos; CO recibe solo detalle permitido, no agregado engañoso.

**Excepciones y garantía mínima:** Método no disponible, entradas inválidas o acceso denegado: informar sin inventar resultados.

**Postcondiciones de éxito:** Indicadores reproducibles; consulta no altera calificaciones.

**Reglas:** G01, G04, G06, G10. **Trazabilidad:** RF-07.01, RF-07.02, RF-07.03, RF-07.04.

### UC-021 — Consultar brechas y prioridades

**Objetivo:** Consultar brechas y prioridades de forma autorizada y trazable.

**Actor(es):** OA/EV/CO/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario solicita análisis de brechas.

**Precondiciones:** Revisión accesible; objetivos y scores disponibles total o parcialmente. Aplican las reglas transversales.

**Flujo principal:**

1. Identificar pares válidos.
2. Calcular max(0, objetivo−actual) y prioridad según importancia.
3. Agregar brechas sin compensar déficits con excedentes.
4. Mostrar y filtrar resultados con cobertura de pares.

**Flujos alternativos:** Si falta dato, mostrar brecha desconocida; EV puede elevar prioridad con razón registrada antes del cierre.

**Excepciones y garantía mínima:** Meta inválida o datos incoherentes: señalar error; no convertir desconocido en cero ni prioridad en riesgo.

**Postcondiciones de éxito:** Brechas y prioridades orientativas disponibles según permisos.

**Reglas:** G01, G09, G10. **Trazabilidad:** RF-08.02, RF-08.03, RF-08.04, RF-10.03.

### UC-022 — Generar recomendaciones

**Objetivo:** Generar recomendaciones de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador solicita sugerencias para brechas.

**Precondiciones:** IN_PROGRESS; instrumento con reglas publicadas; brechas conocidas. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar brechas positivas.
2. Aplicar regla del siguiente nivel no satisfecho.
3. Asociar hallazgo, acción, evidencia esperada y prioridad.
4. Guardar sugerencias DRAFT de forma idempotente.

**Flujos alternativos:** Si no hay brecha, no generar acción correctiva automática; si falta regla, informar y permitir propuesta manual justificada.

**Excepciones y garantía mínima:** Regla ausente, entradas obsoletas o revisión cerrada: no generar sugerencia como si fuera válida.

**Postcondiciones de éxito:** Recomendaciones preliminares vinculadas a versión de entrada.

**Reglas:** G01, G04, G09, G11. **Trazabilidad:** RF-10.01, RF-10.03.

### UC-023 — Revisar y aprobar recomendaciones

**Objetivo:** Revisar y aprobar recomendaciones de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador revisa sugerencias.

**Precondiciones:** IN_PROGRESS o UNDER_REVIEW; recomendación vigente y acceso permitido. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar brecha, hallazgo y regla.
2. Editar acción contextualizada o conservar propuesta.
3. Revisar prioridad, evidencia y criterio de cierre.
4. Aprobar o rechazar y registrar versión/actor.

**Flujos alternativos:** Marcar obsoleta si cambian entradas; revalidar nueva propuesta.

**Excepciones y garantía mínima:** No aprobar recomendación sin relación válida, sin justificación de cambio o en cierre ya realizado.

**Postcondiciones de éxito:** Recomendación revisada; no modifica madurez ni constituye tratamiento de riesgo.

**Reglas:** G01, G05, G11. **Trazabilidad:** RF-10.02, RF-10.03.

### UC-024 — Enviar evaluación a revisión

**Objetivo:** Enviar evaluación a revisión de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador solicita revisión formal.

**Precondiciones:** IN_PROGRESS; asignación y versión vigentes. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar estado de unidades y evidencias.
2. Verificar que no queden PENDING ni NA_REQUESTED para envío formal.
3. Registrar solicitud de revisión.
4. Cambiar a UNDER_REVIEW y congelar edición ordinaria.

**Flujos alternativos:** Si faltan datos, continuar IN_PROGRESS y mostrar tareas pendientes.

**Excepciones y garantía mínima:** Conflicto de versión o falta de permiso: no cambiar estado.

**Postcondiciones de éxito:** Evaluación UNDER_REVIEW; permite operaciones de revisión autorizadas, no edición libre.

**Reglas:** G01, G05, G07, G12. **Trazabilidad:** RF-03.03, RF-05.04.

### UC-025 — Devolver evaluación para correcciones

**Objetivo:** Devolver evaluación para correcciones de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Revisor identifica inconsistencias.

**Precondiciones:** UNDER_REVIEW; EV con permiso de revisión. Aplican las reglas transversales.

**Flujo principal:**

1. Identificar unidades o evidencias observadas.
2. Registrar hallazgos y motivo.
3. Cambiar estado a IN_PROGRESS.
4. Notificar pendientes en la aplicación.

**Flujos alternativos:** Si no requiere correcciones, continuar validación y cierre.

**Excepciones y garantía mínima:** Revisión ya cerrada o versión obsoleta: no reabrir.

**Postcondiciones de éxito:** Evaluación vuelve a IN_PROGRESS con observaciones auditadas.

**Reglas:** G01, G05, G12. **Trazabilidad:** RF-03.03, RF-03.04.

### UC-026 — Finalizar evaluación

**Objetivo:** Finalizar evaluación de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador autorizado confirma cierre.

**Precondiciones:** UNDER_REVIEW; modalidad DOCUMENTED; versiones fijas; permiso de cierre y versión esperada. Aplican las reglas transversales.

**Flujo principal:**

1. Bloquear revisión y verificar estado, permisos y vigencia.
2. Comprobar todas las unidades, exclusiones, rúbricas, suficiencia y objetivos aprobados.
3. Calcular MMAM y brechas desde entradas coherentes.
4. Congelar snapshot, resultados y recomendaciones aprobadas.
5. Guardar cierre y auditoría en una sola transacción.

**Flujos alternativos:** Si todo es N/A aprobado, permitir cierre documentado sin índice numérico solo si se aprueba esa política; solicitar corrección si falla criterio.

**Excepciones y garantía mínima:** Pendientes, evidencia insuficiente, objetivo sin aprobar, conflicto o fallo de persistencia: abortar sin snapshot parcial.

**Postcondiciones de éxito:** COMPLETED con snapshot único y contenido inmutable; informe se solicita por separado.

**Reglas:** G01, G04, G05, G08, G10, G12, G13. **Trazabilidad:** RF-03.03, RF-03.05, RF-07, RF-08.

### UC-027 — Archivar evaluación finalizada

**Objetivo:** Archivar evaluación finalizada de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Media.

**Disparador:** Evaluador solicita conservar revisión fuera de trabajo activo.

**Precondiciones:** COMPLETED; permiso explícito de archivo. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar revisión.
2. Confirmar motivo.
3. Cambiar estado operativo a ARCHIVED.
4. Registrar auditoría.

**Flujos alternativos:** Consultar revisión archivada según permisos.

**Excepciones y garantía mínima:** Revisión abierta o intento de modificar resultado: rechazar.

**Postcondiciones de éxito:** ARCHIVED; snapshot e informes históricos conservados.

**Reglas:** G01, G05, G13. **Trazabilidad:** RF-03.03, RF-03.05, RF-15.01.

### UC-028 — Rectificar evaluación finalizada

**Objetivo:** Rectificar evaluación finalizada de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Evaluador detecta error de evaluación anterior.

**Precondiciones:** COMPLETED o ARCHIVED; permiso de rectificación; no existe otra revisión editable. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar revisión origen.
2. Registrar razón.
3. Crear nueva revisión DRAFT vinculada con nuevos IDs y copia controlada.
4. Revalidar objetivos y evidencias antes de nuevo cierre.

**Flujos alternativos:** Si se requiere nueva medición temporal, crear evaluación distinta mediante UC-010; cambios de alcance congelado requieren procedimiento de nueva revisión.

**Excepciones y garantía mínima:** Otra revisión editable, permiso insuficiente o versión incompatible para copia: rechazar.

**Postcondiciones de éxito:** Nueva revisión DRAFT; original y su snapshot sin alteraciones.

**Reglas:** G01, G04, G05, G13. **Trazabilidad:** RF-03.05, RF-15.01.

### UC-029 — Consultar dashboard

**Objetivo:** Consultar dashboard de forma autorizada y trazable.

**Actor(es):** OA/EV/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario abre panel ejecutivo o técnico.

**Precondiciones:** Sesión y permiso sobre organización/evaluación. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar evaluación y filtros.
2. Obtener resultados de UC-020 y UC-021.
3. Mostrar indicadores, cobertura, respaldo y principales brechas.
4. Navegar al detalle según permiso.

**Flujos alternativos:** Si no hay evaluación o datos, mostrar estado vacío; si es borrador, etiquetar provisional.

**Excepciones y garantía mínima:** Acceso ajeno o fallo de cálculo: no mostrar caché de otro tenant ni datos antiguos como actuales.

**Postcondiciones de éxito:** Dashboard contextualizado y trazable; no recalcula fórmulas en frontend.

**Reglas:** G01, G10. **Trazabilidad:** RF-11.01, RF-11.02, RF-11.03.

### UC-030 — Visualizar gráfico radar

**Objetivo:** Visualizar gráfico radar de forma autorizada y trazable.

**Actor(es):** OA/EV/AU/EX. **Versión:** 1.0. **Prioridad:** Media.

**Disparador:** Usuario consulta perfil actual frente a objetivo.

**Precondiciones:** Evaluación accesible; datos agrupados por función disponibles. Aplican las reglas transversales.

**Flujo principal:**

1. Construir series sobre los mismos pares comparables y pesos.
2. Mostrar seis funciones con escala 0–5.
3. Identificar ausencia de datos y cobertura.
4. Ofrecer tabla equivalente accesible.

**Flujos alternativos:** Si falta valor, señalar N/D y no sustituir por cero; si no hay pares, no trazar comparación engañosa.

**Excepciones y garantía mínima:** Datos incompatibles o permiso revocado: impedir gráfico no válido.

**Postcondiciones de éxito:** Visualización y tabla consistentes con MMAM.

**Reglas:** G01, G09, G10. **Trazabilidad:** RF-12.01, RF-12.02.

### UC-031 — Solicitar generación de informe PDF o Excel

**Objetivo:** Solicitar generación de informe PDF o Excel de forma autorizada y trazable.

**Actor(es):** OA/EV/AU/EX. **Versión:** 1.0. **Prioridad:** Alta PDF / Media Excel.

**Disparador:** Usuario elige exportar.

**Precondiciones:** Permiso de exportación; revisión accesible; plantilla y formato permitidos. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar formato, idioma y tipo de informe autorizado.
2. Fijar snapshot si cerrado o entrada congelada si provisional.
3. Crear metadatos y job durable en transacción.
4. Worker revalida permisos, genera archivo y registra READY o fallo.

**Flujos alternativos:** Permitir informe provisional claramente marcado; reintentar job idempotente; Excel en alcance secundario v1.0.

**Excepciones y garantía mínima:** Permiso revocado, plantilla inválida, fallo de generación o timeout: FAILED sin descarga parcial.

**Postcondiciones de éxito:** Solicitud rastreable y archivo privado cuando esté listo.

**Reglas:** G01, G10, G13, G14. **Trazabilidad:** RF-14.01, RF-14.02, RF-14.03.

### UC-032 — Consultar estado y descargar informe

**Objetivo:** Consultar estado y descargar informe de forma autorizada y trazable.

**Actor(es):** OA/EV/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario consulta solicitud o descarga.

**Precondiciones:** Sesión y permiso vigente de informe y evaluación. Aplican las reglas transversales.

**Flujo principal:**

1. Consultar estado del job autorizado.
2. Si READY, verificar archivo y autorización.
3. Entregar descarga controlada.
4. Registrar evento de descarga.

**Flujos alternativos:** Si QUEUED/RUNNING, mostrar estado; si FAILED, ofrecer reintento permitido; si PURGED, informar y ofrecer nueva solicitud autorizada.

**Excepciones y garantía mínima:** Archivo ajeno, hash inconsistente, permiso revocado o archivo no disponible: denegar.

**Postcondiciones de éxito:** Informe descargado o estado mostrado sin exposición de almacenamiento.

**Reglas:** G01, G08, G14. **Trazabilidad:** RF-14.03.

### UC-033 — Comparar evaluaciones históricas

**Objetivo:** Comparar evaluaciones históricas de forma autorizada y trazable.

**Actor(es):** OA/EV/AU/EX. **Versión:** 1.0. **Prioridad:** Media.

**Disparador:** Usuario selecciona dos evaluaciones.

**Precondiciones:** Ambas revisiones cerradas accesibles; mismo tenant. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar versiones y períodos.
2. Verificar alcance, rúbricas, pesos, método y cobertura.
3. Calcular MEI para población comparable.
4. Mostrar diferencias, límites y trazabilidad.

**Flujos alternativos:** Si comparabilidad parcial, mostrar intersección explícita cuando sea metodológicamente válida; si no, presentar por separado sin MEI.

**Excepciones y garantía mínima:** Comparación incompatible o tenant distinto: no producir evolución numérica.

**Postcondiciones de éxito:** Comparación reproducible sin cambiar snapshots.

**Reglas:** G01, G04, G10, G13. **Trazabilidad:** RF-15.01, RF-15.02.

### UC-034 — Consultar registros de auditoría

**Objetivo:** Consultar registros de auditoría de forma autorizada y trazable.

**Actor(es):** SA/OA/AU. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Actor solicita trazabilidad.

**Precondiciones:** Permiso específico de auditoría; ámbito global o tenant según rol. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar ámbito autorizado.
2. Aplicar filtros de fecha, actor, acción y recurso.
3. Mostrar eventos paginados y minimizados.
4. Registrar consulta sensible cuando corresponda.

**Flujos alternativos:** SA consulta eventos globales; OA/AU consultan solo eventos de tenant autorizados.

**Excepciones y garantía mínima:** Filtro fuera de ámbito o intento de alterar evento: denegar.

**Postcondiciones de éxito:** Consulta de eventos protegidos sin modificación ni exposición de secretos.

**Reglas:** G01, G03. **Trazabilidad:** RF-16.01, RF-16.02.

### UC-035 — Gestionar configuración e idioma

**Objetivo:** Gestionar configuración e idioma de forma autorizada y trazable.

**Actor(es):** SA/OA/EV/CO/AU/EX. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario cambia preferencias o administrador configura política.

**Precondiciones:** Permiso según tipo de configuración. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar idioma o ajuste permitido.
2. Validar valores y ámbito.
3. Guardar preferencia o configuración autorizada.
4. Mostrar interfaz localizada conservando identificadores originales.

**Flujos alternativos:** Si no existe traducción, mostrar texto original identificado; OA configura límites de su tenant dentro de política global.

**Excepciones y garantía mínima:** Valor inválido o intento de elevar límites no autorizados: rechazar.

**Postcondiciones de éxito:** Preferencias actualizadas; catálogos publicados no modificados.

**Reglas:** G01, G03, G04. **Trazabilidad:** RF-17.01, RF-17.02.

### UC-036 — Gestionar acceso y retención de evidencia

**Objetivo:** Gestionar acceso y retención de evidencia de forma autorizada y trazable.

**Actor(es):** EV/CO/AU/OA/SA. **Versión:** 1.0. **Prioridad:** Alta.

**Disparador:** Usuario consulta archivo o solicita retiro/purga.

**Precondiciones:** Permiso de lectura o de retención específico; recurso autorizado. Aplican las reglas transversales.

**Flujo principal:**

1. Para lectura, verificar vínculo, estado CLEAN/AVAILABLE y autorización.
2. Entregar archivo controlado y auditar.
3. Para retiro o purga, verificar política, referencias y legal_hold.
4. Ejecutar retiro de vínculo editable o purga durable autorizada preservando constancia.

**Flujos alternativos:** OA tramita retención sin permiso implícito de lectura; SA gestiona política global sin abrir archivos; referencias históricas conservan estado original y disponibilidad actual.

**Excepciones y garantía mínima:** Archivo bloqueado, permiso insuficiente, retención vigente o legal_hold: denegar; fallo de purga: reconciliar y reintentar.

**Postcondiciones de éxito:** Acceso registrado o purga/retirada autorizada trazable sin alterar snapshot.

**Reglas:** G01, G03, G08, G13, G14. **Trazabilidad:** RF-06.04, RNF-07, RNF-18.

### UC-037 — Registrar y evaluar escenario de riesgo

**Objetivo:** Registrar y evaluar escenario de riesgo de forma autorizada y trazable.

**Actor(es):** EV. **Versión:** 2.0 (conceptual). **Prioridad:** Alta.

**Disparador:** Evaluador documenta escenario asociado o no a brecha.

**Precondiciones:** Módulo v2.0; metodología de riesgo aprobada; permiso. Aplican las reglas transversales.

**Flujo principal:**

1. Registrar escenario, activos, amenazas y consecuencias.
2. Vincular hallazgos cuando corresponda.
3. Aplicar metodología independiente de probabilidad e impacto.
4. Guardar evaluación y justificación.

**Flujos alternativos:** Registrar escenario sin brecha asociada; reevaluar con nueva versión histórica.

**Excepciones y garantía mínima:** Datos insuficientes o método no aprobado: no calcular riesgo definitivo.

**Postcondiciones de éxito:** Riesgo registrado y evaluado de forma independiente.

**Reglas:** G01, G15. **Trazabilidad:** RF-09.01, RF-09.02.

### UC-038 — Gestionar tratamiento y riesgo residual

**Objetivo:** Gestionar tratamiento y riesgo residual de forma autorizada y trazable.

**Actor(es):** EV/OA. **Versión:** 2.0 (conceptual). **Prioridad:** Alta.

**Disparador:** Responsable propone tratamiento.

**Precondiciones:** Módulo v2.0; escenario evaluado; autoridad de aceptación definida. Aplican las reglas transversales.

**Flujo principal:**

1. Seleccionar estrategia y responsable.
2. Registrar medidas y plazos.
3. Evaluar riesgo residual con método aprobado.
4. Someter aceptación a autoridad designada y registrar decisión.

**Flujos alternativos:** Solicitar tratamiento adicional o reevaluación; aceptación condicionada por política.

**Excepciones y garantía mínima:** Actor sin autoridad de aceptación o información insuficiente: no aceptar riesgo.

**Postcondiciones de éxito:** Tratamiento y riesgo residual versionados con decisión trazable.

**Reglas:** G01, G15. **Trazabilidad:** RF-09.03.

### UC-039 — Crear plan de mejora

**Objetivo:** Crear plan de mejora de forma autorizada y trazable.

**Actor(es):** EV/OA. **Versión:** 2.0 (conceptual). **Prioridad:** Alta.

**Disparador:** Organización decide acciones.

**Precondiciones:** Módulo v2.0; permiso; orígenes autorizados. Aplican las reglas transversales.

**Flujo principal:**

1. Crear plan y vincular brechas, riesgos o recomendaciones.
2. Definir tareas, responsables, prioridades y fechas.
3. Revisar dependencias.
4. Guardar y asignar tareas.

**Flujos alternativos:** Crear plan parcial con tareas justificadas; ajustar plazos con historial.

**Excepciones y garantía mínima:** Responsable ajeno, origen no autorizado o fecha inválida: rechazar.

**Postcondiciones de éxito:** Plan y tareas registradas; no cambia score histórico.

**Reglas:** G01, G15. **Trazabilidad:** RF-13.01, RF-13.02.

### UC-040 — Dar seguimiento a acciones de mejora

**Objetivo:** Dar seguimiento a acciones de mejora de forma autorizada y trazable.

**Actor(es):** EV/OA/CO. **Versión:** 2.0 (conceptual). **Prioridad:** Alta.

**Disparador:** Responsable actualiza tarea asignada.

**Precondiciones:** Módulo v2.0; tarea autorizada. Aplican las reglas transversales.

**Flujo principal:**

1. Registrar avance y evidencia de implementación.
2. Revisar cumplimiento del criterio de cierre.
3. Actualizar estado y responsable autorizado.
4. Programar reevaluación como nueva evaluación cuando corresponda.

**Flujos alternativos:** Reabrir tarea con razón; solicitar correcciones o evidencia adicional.

**Excepciones y garantía mínima:** Cierre sin evidencia exigida o actor no asignado: denegar.

**Postcondiciones de éxito:** Seguimiento trazable; mejora de madurez solo tras nueva evaluación.

**Reglas:** G01, G13, G15. **Trazabilidad:** RF-13.02, RF-13.03.

## 7. Matriz de trazabilidad funcional

| Grupo SRS | Casos relacionados | Versión |
|---|---|---|
| RF-01 Organizaciones | UC-003, 004, 005 | 1.0 |
| RF-02 Identidad y roles | UC-001, 002, 003, 006, 007 | 1.0 |
| RF-03 Evaluaciones | UC-010, 011, 012, 013, 024, 025, 026, 027, 028 | 1.0 |
| RF-04 Frameworks | UC-008, 009, 010, 012 | 1.0 |
| RF-05 Respuestas | UC-012, 013, 014, 015, 024 | 1.0 |
| RF-06 Evidencias | UC-016, 017, 018, 026, 036 | 1.0 |
| RF-07 Madurez | UC-015, 018, 020, 026 | 1.0 |
| RF-08 Brechas | UC-019, 021, 026 | 1.0 |
| RF-09 Riesgos | UC-037, 038 | 2.0 |
| RF-10 Recomendaciones | UC-021, 022, 023 | 1.0 |
| RF-11 Dashboard | UC-029 | 1.0 |
| RF-12 Radar | UC-030 | 1.0 |
| RF-13 Planes de mejora | UC-039, 040 | 2.0 |
| RF-14 Informes | UC-031, 032 | 1.0 |
| RF-15 Histórico | UC-027, 028, 033 | 1.0 |
| RF-16 Auditoría | UC-034 y regla transversal G03 | 1.0 |
| RF-17 Configuración | UC-008, 009, 035 | 1.0 |

La matriz cubre los 17 grupos funcionales; no equivale a validación de cobertura de todos los subrequisitos. La trazabilidad fina se consolidará al aprobar el SRS y redactar historias y pruebas.

## 8. Escenarios de aceptación de referencia

| ID | Dado / Cuando | Entonces | UC |
|---|---|---|---|
| UCS-T01 | Usuario EV con MFA exigida, intenta iniciar sin segundo factor | No hay sesión autorizada | 001 |
| UCS-T02 | Usuario de tenant A intenta leer o modificar recurso B | Denegado sin fuga de datos | 003, todos los recursos |
| UCS-T03 | OA intenta asignarse SA | Rechazo y auditoría | 007 |
| UCS-T04 | Se publica instrumento con rúbricas faltantes | Publicación rechazada; borrador conservado | 008 |
| UCS-T05 | CO intenta fijar score definitivo | Rechazo; aporte permitido según asignación | 013 |
| UCS-T06 | EV confirma ausencia y registra 0 con justificación | Score 0 válido y contabilizado | 013, 020 |
| UCS-T07 | Unidad N/A solicitada, pero no aprobada | Sin score; permanece en denominador de cobertura | 014, 015 |
| UCS-T08 | Archivo bloqueado o escaneo falla | No descargable; no se considera evidencia disponible | 016, 036 |
| UCS-T09 | Evidencia validada individualmente pero insuficiente para el nivel | EVI no aumenta para esa unidad hasta validar suficiencia | 017, 018 |
| UCS-T10 | Cambio de respuesta luego de validar suficiencia | Invalidación de respaldo anterior | 013, 018 |
| UCS-T11 | Datos 0, 4, PENDING, NA_APPROVED | MMI=2; MMP=40%; ACI=66.67%; provisional | 020 |
| UCS-T12 | Actual 5, objetivo 4; otra unidad pendiente, objetivo 4 | Brechas 0 y desconocida respectivamente | 021 |
| UCS-T13 | Cierre con objetivo sin aprobar o respaldo insuficiente | Rechazo sin snapshot parcial | 026 |
| UCS-T14 | Dos cierres o cambio concurrente de respuesta | Un snapshot único coherente; conflicto controlado | 013, 026 |
| UCS-T15 | Rectificación tras cierre | Nueva revisión; original idéntica | 028 |
| UCS-T16 | Radar con función sin pares válidos | N/D, no cero; tabla equivalente | 030 |
| UCS-T17 | Informe parcial solicitado y luego cambian respuestas | Informe representa entrada congelada y muestra provisional | 031 |
| UCS-T18 | Permiso revocado entre solicitud y descarga | Revalidar y denegar acceso | 031, 032 |
| UCS-T19 | Revisiones incompatibles en método o alcance | No mostrar MEI engañoso | 033 |
| UCS-T20 | Purga solicitada con legal_hold | Rechazo sin borrar evidencia | 036 |
| UCS-T21 | Brecha alta sin escenario de riesgo evaluado | No inferir riesgo crítico automáticamente | 037 |
| UCS-T22 | Tarea de mejora completada | Score histórico intacto hasta reevaluación | 040 |

Estos escenarios son propuestas de aceptación y no pruebas ejecutadas. Completar con MM-T01–13 y DB-T01–20. Los objetivos RNF de seguridad, rendimiento y recuperación requieren pruebas independientes.

## 9. Decisiones abiertas y límites

- Matriz RBAC, delegación de roles, alta controlada OIDC, prohibición de eliminar último administrador, permisos de archivo/rectificación y acceso granular: propuestas por aprobar. Debe definirse el mecanismo de asignación de auditores/lectores en histórico y la separación de funciones para revisión independiente.
- Se propone que CO no fije puntuación definitiva, que EV apruebe objetivos y cierre, y que AU sea solo lectura salvo asignación EV explícita; la organización puede requerir aprobación adicional. Confirmar quién tiene autoridad sobre objetivos y aceptación de riesgo en v2.0.
- Se adopta cierre DOCUMENTED y tratamiento SELF_DECLARED provisional, alcance congelado al inicio, envío a revisión sin pendientes y recomendaciones aprobadas congeladas. Falta precisar cancelación/sustitución de borradores con alcance cambiado y el caso de cierre de todas las unidades N/A (sin índice). El cierre no exige inventar recomendaciones donde no existen brechas.
- Confirmar reglas de prioridad sin importancia, retención, cuotas, tipos de archivo, aprobación de purga y políticas de MFA/revocación. No se han especificado todos los errores HTTP ni contratos; documento 08 los desarrollará.
- Las 106 rúbricas, su validación científica, la metodología de riesgo y el módulo de Tiers siguen pendientes. El documento no constituye certificación NIST ni implementación probada. No se publicaron archivos en GitHub.

## 10. Referencias internas y siguiente paso

Documentos 01–05 de MaP-Sec, en particular SRS RF-01–17, MMAM RN-01–16 y diseño de revisiones/snapshots. La siguiente etapa es `docs/07-user-stories.md`: épicas, historias, criterios Given/When/Then, prioridad y dependencias, con trazabilidad a UC y RF. Después se define `docs/08-api-specification.md`.
