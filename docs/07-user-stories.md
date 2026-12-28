# 07 — MaP-Sec: User Stories & Product Backlog Specification (USBS)

| Atributo | Valor |
|---|---|
| Identificador | MAP-SEC-USBS-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Ruta | `docs/07-user-stories.md` |
| Producto | MaP-Sec 1.0.0; extensión conceptual 2.0 |
| Referencias | MAP-SEC-SRS-001; MAP-SEC-METH-001; MAP-SEC-SAD-001; MAP-SEC-DBD-001; MAP-SEC-UCS-001 |

## 1. Propósito y convenciones

Convertir los 40 casos de uso en 44 historias funcionales, más 10 habilitadores técnicos/metodológicos. 40 historias son para v1.0 (incluye 4 Should), 4 son candidatas v2.0. Los identificadores US-001 a US-040 conservan correspondencia primaria con UC-001 a UC-040; US-041 divide recuperación de acceso, US-042 separa aportes de la calificación, US-043 separa Excel de PDF y US-044 separa retención de lectura. No implican una relación obligatoria uno a uno en futuras versiones. La trazabilidad se establece a nivel de grupos RF-01–17 y UC, no se afirma cobertura exhaustiva de subrequisitos SRS.

Cada historia usa «Como [rol], quiero [objetivo], para [beneficio]», dos escenarios de aceptación mínimos Given/When/Then (Dado/Cuando/Entonces), prioridad, puntos, dependencias y milestone. Los criterios son propuestas verificables; no son pruebas ejecutadas. Criterios transversales de seguridad se aplican a todas las historias y no se repiten en cada escenario. ID AC-USxxx-01/02 identifica el escenario para pruebas posteriores. Las tareas técnicas derivadas se identifican TASK-USxxx-nn; los habilitadores EN-xxx no se disfrazan de historias de usuario. Estado inicial: Backlog; los bloqueos de metodología o decisión se registran aparte.

MoSCoW relativo a v1.0: M = obligatorio para MVP seguro; S = deseable para v1.0 estable, no imprescindible para la primera evaluación completa; C = opcional (ninguno asignado inicialmente); W = fuera de v1.0. Riesgos y planes de mejora se estimarán tras definición de metodología y autoridad de tratamiento. Escala relativa 1,2,3,5,8,13; historias de 13 o mayores se refinan antes de compromiso. Puntos incluyen vertical funcional, pruebas y revisión; no son horas ni velocidad conocida. Los habilitadores cuantificables se estiman por separado para no duplicar infraestructura compartida. EN-004 y EN-010 no tienen puntos: dependen de trabajo de contenido, expertos y piloto. No convertir puntos a fechas sin medir capacidad y trabajo no estimado.

## 2. Actores y reglas transversales

SA superadministrador global; OA administrador de organización; EV evaluador; CO colaborador; AU auditor; EX directivo. IdP y scanner son actores externos de apoyo. Toda operación exige sesión y permiso correspondientes, tenant, asignación y estado del recurso; denegación por defecto. SA no accede por defecto al contenido tenant, CO no califica, AU solo lectura salvo rol EV explícito, EX recibe resúmenes autorizados. MFA según arquitectura; tokens OIDC en servidor. RLS y FK compuestas complementan autorización de objeto. Cambios sensibles auditados y versionados. Datos históricos cerrados inmutables; rectificaciones nuevas, reevaluación periódica nueva evaluación. Escala MMAM 0–5 acumulativa, nivel cero confirma ausencia, PENDING no es cero, NA_REQUESTED conserva denominador de cobertura, NA_APPROVED lo excluye. Evidencia técnica y suficiencia metodológica independientes. Peso 1 por unidad, no promediar funciones sin ponderación por unidades; denominador vacío NULL. Brecha positiva max(0, objetivo−actual); desconocida si faltan datos. GPI no equivale a riesgo. Resultados abiertos son provisionales; ninguna conversión automática a Tiers NIST ni certificación.

Condiciones de cierre: revisión DOCUMENTED, UNDER_REVIEW, sin pendientes ni N/A solicitadas, calificaciones sustentadas y objetivos aprobados. Lock/versionado común y snapshot con auditoría atómica. Cambio ordinario de score, objetivos o aportes en UNDER_REVIEW requiere devolución; aprobación N/A, revisión de evidencia y recomendaciones autorizadas son decisiones de revisión. Alcance congelado al iniciar (propuesta). El cierre de un alcance todo N/A, autoridad de aprobación, sustitución de borrador y revisión independiente requieren decisión explícita antes de implementar. No habilitar cierre formal todo N/A hasta resolver política; cálculo sin denominador permanece NULL. Para SELF_DECLARED, solo provisional si se habilita. Las recomendaciones aprobadas se congelan sin obligar a inventar recomendaciones ausentes.

## 3. Épicas

| ID | Épica | Propósito | Historias |
|---|---|---|---:|
| EP-01 | Identity & Access | Identidad, sesiones y control de acceso | 6 |
| EP-02 | Organizations | Organizaciones y estructura | 2 |
| EP-03 | Framework Management | Catálogo e instrumentos | 2 |
| EP-04 | Assessment Management | Alcance, cuestionario, respuestas y objetivos | 8 |
| EP-05 | Evidence Management | Evidencia, revisión y retención | 5 |
| EP-06 | Maturity & Gap Analysis | Indicadores MMAM y brechas | 2 |
| EP-07 | Recommendations | Recomendaciones versionadas | 2 |
| EP-08 | Assessment Lifecycle | Revisión, cierre y rectificación | 5 |
| EP-09 | Analytics | Dashboard, radar e histórico | 3 |
| EP-10 | Reporting | Exportación y descarga | 3 |
| EP-11 | Administration & Audit | Configuración y auditoría | 2 |
| EP-12 | Risk & Improvement | Riesgos y planes de mejora | 4 |

## 4. Backlog funcional

| ID | Épica | Historia | UC | RF | Prioridad | SP | Milestone | Dependencias |
|---|---|---|---|---|---|---:|---|---|
| US-001 | EP-01 | Iniciar sesión con OIDC y MFA | UC-001 | RF-02 | Must | 8 | 0.1.0 | EN-001, EN-002, EN-003 |
| US-002 | EP-01 | Cerrar sesión | UC-002 | RF-02 | Must | 3 | 0.1.0 | US-001 |
| US-003 | EP-01 | Seleccionar organización | UC-003 | RF-01, RF-02 | Must | 5 | 0.1.0 | US-001, US-006 |
| US-004 | EP-02 | Administrar organizaciones | UC-004 | RF-01 | Must | 5 | 0.1.0 | US-001 |
| US-005 | EP-02 | Administrar departamentos | UC-005 | RF-01 | Must | 5 | 0.1.0 | US-003 |
| US-006 | EP-01 | Gestionar identidades y membresías | UC-006 | RF-02 | Must | 8 | 0.1.0 | US-001, US-004 |
| US-007 | EP-01 | Asignar y revocar roles | UC-007 | RF-02 | Must | 5 | 0.1.0 | US-006 |
| US-008 | EP-03 | Importar y publicar catálogo e instrumento | UC-008 | RF-04, RF-17 | Must | 8 | 0.1.0 | US-001, EN-004 |
| US-009 | EP-03 | Consultar catálogo y cuestionario | UC-009 | RF-04, RF-17 | Must | 3 | 0.1.0 | US-008 |
| US-010 | EP-04 | Crear evaluación | UC-010 | RF-03, RF-04 | Must | 8 | 0.2.0 | US-003, US-005, US-009 |
| US-011 | EP-04 | Asignar participantes | UC-011 | RF-03 | Must | 5 | 0.2.0 | US-007, US-010 |
| US-012 | EP-04 | Iniciar y reanudar evaluación | UC-012 | RF-03, RF-04, RF-05 | Must | 3 | 0.2.0 | US-010, US-011 |
| US-013 | EP-04 | Calificar una unidad con criterios acumulativos | UC-013 | RF-03, RF-05 | Must | 8 | 0.2.0 | US-012, EN-006 |
| US-014 | EP-04 | Solicitar no aplicabilidad | UC-014 | RF-05 | Must | 3 | 0.2.0 | US-012 |
| US-015 | EP-04 | Resolver no aplicabilidad | UC-015 | RF-05, RF-07 | Must | 3 | 0.2.0 | US-014 |
| US-016 | EP-05 | Adjuntar evidencias de forma segura | UC-016 | RF-06 | Must | 8 | 0.2.0 | US-012, EN-005 |
| US-017 | EP-05 | Revisar evidencia individual | UC-017 | RF-06 | Must | 5 | 0.2.0 | US-016 |
| US-018 | EP-05 | Validar suficiencia por unidad | UC-018 | RF-06, RF-07 | Must | 8 | 0.2.0 | US-013, US-017 |
| US-019 | EP-04 | Definir y aprobar objetivos | UC-019 | RF-08 | Must | 5 | 0.2.0 | US-010 |
| US-020 | EP-06 | Consultar indicadores de madurez | UC-020 | RF-07 | Must | 8 | 0.2.0 | US-013, US-015, US-018, EN-006 |
| US-021 | EP-06 | Consultar brechas y prioridades | UC-021 | RF-08, RF-10 | Must | 8 | 0.3.0 | US-019, US-020 |
| US-022 | EP-07 | Generar recomendaciones básicas | UC-022 | RF-10 | Must | 5 | 0.3.0 | US-008, US-021 |
| US-023 | EP-07 | Revisar y aprobar recomendaciones | UC-023 | RF-10 | Must | 5 | 0.3.0 | US-022 |
| US-024 | EP-08 | Enviar evaluación a revisión | UC-024 | RF-03, RF-05 | Must | 3 | 0.9.0 | US-013, US-015, US-018, US-019 |
| US-025 | EP-08 | Devolver evaluación para correcciones | UC-025 | RF-03 | Must | 3 | 0.9.0 | US-024 |
| US-026 | EP-08 | Finalizar evaluación documentada | UC-026 | RF-03, RF-06, RF-07, RF-08, RF-16 | Must | 8 | 0.9.0 | US-020, US-021, US-023, US-024, US-025 |
| US-027 | EP-08 | Archivar evaluación finalizada | UC-027 | RF-03, RF-15 | Should | 2 | 0.9.0 | US-026 |
| US-028 | EP-08 | Rectificar evaluación cerrada | UC-028 | RF-03, RF-15 | Must | 8 | 0.9.0 | US-026 |
| US-029 | EP-09 | Consultar dashboard | UC-029 | RF-11 | Must | 5 | 0.3.0 | US-020, US-021, US-023 |
| US-030 | EP-09 | Visualizar radar actual y objetivo | UC-030 | RF-12 | Should | 5 | 0.3.0 | US-021, US-029 |
| US-031 | EP-10 | Solicitar informe PDF | UC-031 | RF-14 | Must | 8 | 0.9.0 | US-026, EN-005 |
| US-032 | EP-10 | Consultar y descargar informe | UC-032 | RF-14 | Must | 5 | 0.9.0 | US-031 |
| US-033 | EP-09 | Comparar evaluaciones históricas | UC-033 | RF-15 | Should | 8 | 0.9.0 | US-026, US-029 |
| US-034 | EP-11 | Consultar auditoría | UC-034 | RF-16 | Must | 5 | 0.9.0 | US-001, US-003, EN-002 |
| US-035 | EP-11 | Gestionar preferencias e idioma | UC-035 | RF-17 | Must | 5 | 0.1.0 | US-001 |
| US-036 | EP-05 | Consultar y descargar evidencias | UC-036 | RF-06 | Must | 5 | 0.2.0 | US-016 |
| US-037 | EP-12 | Registrar y evaluar riesgo | UC-037 | RF-09 | Won’t (v1.0) | - | 2.0.0 | US-021, US-026 |
| US-038 | EP-12 | Gestionar tratamiento y riesgo residual | UC-038 | RF-09 | Won’t (v1.0) | - | 2.0.0 | US-037 |
| US-039 | EP-12 | Crear plan de mejora | UC-039 | RF-13 | Won’t (v1.0) | - | 2.0.0 | US-023, US-026 |
| US-040 | EP-12 | Dar seguimiento a acciones de mejora | UC-040 | RF-13 | Won’t (v1.0) | - | 2.0.0 | US-039 |
| US-041 | EP-01 | Recuperar acceso mediante IdP | UC-002 | RF-02 | Must | 2 | 0.1.0 | US-001 |
| US-042 | EP-04 | Aportar observaciones como colaborador | UC-013 | RF-03, RF-05 | Must | 3 | 0.2.0 | US-012 |
| US-043 | EP-10 | Exportar resultados Excel | UC-031 | RF-14 | Should | 5 | 0.9.0 | US-031, US-032 |
| US-044 | EP-05 | Gestionar retención y retiro de evidencia | UC-036 | RF-06 | Must | 8 | 0.9.0 | US-036, US-026, EN-005 |

## 5. Historias de usuario y criterios de aceptación

### EP-01 — Identity & Access

#### US-001 — Iniciar sesión con OIDC y MFA

**Historia:** Como usuario autorizado, quiero autenticarme mediante el proveedor de identidad, para acceder de forma segura a mis recursos.

**Trazabilidad:** UC-001; RF-02. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** EN-001, EN-002, EN-003.

```gherkin
# language: es
Característica: Iniciar sesión con OIDC y MFA
  Escenario: AC-US001-01 — comportamiento esperado
    Dado que una identidad activa con MFA requerido completado
    Cuando finalizo el flujo OIDC válido
    Entonces se crea una sesión BFF segura y solo se muestran accesos autorizados

  Escenario: AC-US001-02 — excepción o caso límite
    Dado que una respuesta OIDC inválida o MFA insuficiente
    Cuando intento autenticarme
    Entonces se deniega la sesión y se audita sin secretos
```

#### US-002 — Cerrar sesión

**Historia:** Como usuario autenticado, quiero cerrar mi sesión, para impedir que terceros reutilicen mi acceso.

**Trazabilidad:** UC-002; RF-02. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001.

```gherkin
# language: es
Característica: Cerrar sesión
  Escenario: AC-US002-01 — comportamiento esperado
    Dado que una sesión vigente
    Cuando solicito cerrar sesión
    Entonces se revoca localmente, se limpia la cookie y la caché y se intenta logout federado si procede

  Escenario: AC-US002-02 — excepción o caso límite
    Dado que una sesión revocada o IdP indisponible
    Cuando reutilizo la cookie anterior
    Entonces se deniega el acceso aun si falló logout federado
```

#### US-003 — Seleccionar organización

**Historia:** Como usuario con membresías, quiero seleccionar mi organización activa, para trabajar sin mezclar información de clientes.

**Trazabilidad:** UC-003; RF-01, RF-02. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001, US-006.

```gherkin
# language: es
Característica: Seleccionar organización
  Escenario: AC-US003-01 — comportamiento esperado
    Dado que membresías activas en A y B
    Cuando selecciono A y después B
    Entonces cada transacción se limita al tenant autorizado y se limpia la caché anterior

  Escenario: AC-US003-02 — excepción o caso límite
    Dado que una membresía revocada o tenant ajeno
    Cuando solicito su selección o un recurso de ese tenant
    Entonces se deniega sin revelar datos
```

#### US-006 — Gestionar identidades y membresías

**Historia:** Como administrador autorizado, quiero habilitar identidades y vincular miembros, para permitir acceso controlado a cada organización.

**Trazabilidad:** UC-006; RF-02. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001, US-004.

```gherkin
# language: es
Característica: Gestionar identidades y membresías
  Escenario: AC-US006-01 — comportamiento esperado
    Dado que un administrador de ámbito adecuado y una identidad verificada por issuer y subject
    Cuando asigno una membresía autorizada
    Entonces se registra el vínculo sin almacenar contraseña local

  Escenario: AC-US006-02 — excepción o caso límite
    Dado que un correo ambiguo o actor sin delegación
    Cuando intento vincular la identidad
    Entonces no se crea vínculo ni acceso
```

#### US-007 — Asignar y revocar roles

**Historia:** Como administrador autorizado, quiero gestionar permisos delegables, para aplicar privilegio mínimo.

**Trazabilidad:** UC-007; RF-02. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-006.

```gherkin
# language: es
Característica: Asignar y revocar roles
  Escenario: AC-US007-01 — comportamiento esperado
    Dado que una membresía activa y rol delegable
    Cuando asigno o retiro el rol
    Entonces se audita el cambio y se revalida el acceso vigente

  Escenario: AC-US007-02 — excepción o caso límite
    Dado que un OA intenta asignarse SA o un rol no delegable
    Cuando confirma el cambio
    Entonces se rechaza y audita sin escalada
```

#### US-041 — Recuperar acceso mediante IdP

**Historia:** Como usuario, quiero recuperar acceso sin contraseña local, para volver a utilizar mi cuenta de forma segura.

**Trazabilidad:** UC-002; RF-02. **Prioridad:** Must. **SP:** 2. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001.

```gherkin
# language: es
Característica: Recuperar acceso mediante IdP
  Escenario: AC-US041-01 — comportamiento esperado
    Dado que un usuario que perdió acceso y proveedor disponible
    Cuando selecciono recuperación
    Entonces se redirige al IdP y se exige nuevo inicio válido tras recuperar

  Escenario: AC-US041-02 — excepción o caso límite
    Dado que una solicitud para una cuenta desconocida
    Cuando inicio recuperación
    Entonces MaP-Sec no revela existencia de cuenta ni emite credenciales locales
```

### EP-02 — Organizations

#### US-004 — Administrar organizaciones

**Historia:** Como superadministrador, quiero registrar y desactivar organizaciones, para administrar la instancia sin perder historial.

**Trazabilidad:** UC-004; RF-01. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001.

```gherkin
# language: es
Característica: Administrar organizaciones
  Escenario: AC-US004-01 — comportamiento esperado
    Dado que un permiso global válido y código único
    Cuando registro una organización
    Entonces se crea el tenant y se audita sin otorgar acceso a sus evidencias

  Escenario: AC-US004-02 — excepción o caso límite
    Dado que código duplicado o actor no autorizado
    Cuando solicito el alta
    Entonces se rechaza sin duplicar registros
```

#### US-005 — Administrar departamentos

**Historia:** Como administrador de organización, quiero configurar departamentos y jerarquías, para definir un alcance organizacional coherente.

**Trazabilidad:** UC-005; RF-01. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-003.

```gherkin
# language: es
Característica: Administrar departamentos
  Escenario: AC-US005-01 — comportamiento esperado
    Dado que una organización activa
    Cuando creo una unidad con padre del mismo tenant
    Entonces se guarda la jerarquía y se conserva el historial ante desactivación

  Escenario: AC-US005-02 — excepción o caso límite
    Dado que un padre de otra organización o ciclo jerárquico
    Cuando guardo el cambio
    Entonces se rechaza sin modificar la estructura
```

### EP-03 — Framework Management

#### US-008 — Importar y publicar catálogo e instrumento

**Historia:** Como superadministrador, quiero publicar versiones verificadas, para disponer de instrumentos reproducibles.

**Trazabilidad:** UC-008; RF-04, RF-17. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001, EN-004.

```gherkin
# language: es
Característica: Importar y publicar catálogo e instrumento
  Escenario: AC-US008-01 — comportamiento esperado
    Dado que un catálogo e instrumento completos y verificados para la versión
    Cuando solicito publicación
    Entonces se valida fuente, jerarquía y rúbricas y queda inmutable la versión publicada

  Escenario: AC-US008-02 — excepción o caso límite
    Dado que una rúbrica faltante o una edición de contenido publicado
    Cuando intento publicar o modificar
    Entonces se rechaza y se conserva el contenido previo
```

#### US-009 — Consultar catálogo y cuestionario

**Historia:** Como usuario autorizado, quiero navegar por funciones, categorías y subcategorías, para comprender qué práctica estoy evaluando.

**Trazabilidad:** UC-009; RF-04, RF-17. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-008.

```gherkin
# language: es
Característica: Consultar catálogo y cuestionario
  Escenario: AC-US009-01 — comportamiento esperado
    Dado que una versión visible publicada o fijada a una revisión autorizada
    Cuando consulto una pregunta
    Entonces se muestra su identificador, resultado, rúbrica e idioma disponible

  Escenario: AC-US009-02 — excepción o caso límite
    Dado que una revisión ajena o versión sin permiso
    Cuando solicito su contenido
    Entonces se deniega sin exponer información
```

### EP-04 — Assessment Management

#### US-010 — Crear evaluación

**Historia:** Como administrador de organización o evaluador, quiero crear una evaluación con alcance e instrumento, para preparar el diagnóstico de ciberseguridad.

**Trazabilidad:** UC-010; RF-03, RF-04. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-003, US-005, US-009.

```gherkin
# language: es
Característica: Crear evaluación
  Escenario: AC-US010-01 — comportamiento esperado
    Dado que un tenant activo, instrumento publicado y evaluador autorizado
    Cuando registro nombre, período y alcance
    Entonces se crea una revisión DRAFT con unidades materializadas y PENDING dentro del alcance

  Escenario: AC-US010-02 — excepción o caso límite
    Dado que un período inválido o instrumento retirado para nuevos usos
    Cuando intento crearla
    Entonces se rechaza de forma atómica
```

#### US-011 — Asignar participantes

**Historia:** Como administrador de organización, quiero asignar evaluadores, colaboradores y auditores, para delegar el trabajo según responsabilidades.

**Trazabilidad:** UC-011; RF-03. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-007, US-010.

```gherkin
# language: es
Característica: Asignar participantes
  Escenario: AC-US011-01 — comportamiento esperado
    Dado que una revisión editable y miembros habilitados
    Cuando asigno roles y unidades permitidos
    Entonces los participantes ven solo recursos asignados y la asignación queda auditada

  Escenario: AC-US011-02 — excepción o caso límite
    Dado que un miembro de otro tenant o rol incompatible
    Cuando intento asignarlo
    Entonces se rechaza sin modificar el equipo
```

#### US-012 — Iniciar y reanudar evaluación

**Historia:** Como evaluador, quiero iniciar y retomar una evaluación, para continuar mi trabajo sin perder avances.

**Trazabilidad:** UC-012; RF-03, RF-04, RF-05. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-010, US-011.

```gherkin
# language: es
Característica: Iniciar y reanudar evaluación
  Escenario: AC-US012-01 — comportamiento esperado
    Dado que una revisión DRAFT con alcance y asignación válidos
    Cuando inicio y posteriormente reanudo
    Entonces pasa a IN_PROGRESS, congela alcance y conserva respuestas

  Escenario: AC-US012-02 — excepción o caso límite
    Dado que una revisión cerrada o una versión obsoleta
    Cuando intento iniciar o editar
    Entonces se rechaza la mutación
```

#### US-013 — Calificar una unidad con criterios acumulativos

**Historia:** Como evaluador, quiero registrar una puntuación justificada, para obtener resultados reproducibles.

**Trazabilidad:** UC-013; RF-03, RF-05. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-012, EN-006.

```gherkin
# language: es
Característica: Calificar una unidad con criterios acumulativos
  Escenario: AC-US013-01 — comportamiento esperado
    Dado que una unidad en alcance, criterios satisfechos hasta nivel 3 y justificación
    Cuando registro score 3
    Entonces se guarda SCORED, historial y versión; se invalida la suficiencia afectada

  Escenario: AC-US013-02 — excepción o caso límite
    Dado que un colaborador intenta calificar o faltan criterios obligatorios del nivel solicitado
    Cuando envía la calificación
    Entonces se rechaza sin alterar el score previo
```

#### US-014 — Solicitar no aplicabilidad

**Historia:** Como colaborador o evaluador, quiero justificar que una unidad no aplica, para evitar distorsiones por prácticas fuera del contexto.

**Trazabilidad:** UC-014; RF-05. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-012.

```gherkin
# language: es
Característica: Solicitar no aplicabilidad
  Escenario: AC-US014-01 — comportamiento esperado
    Dado que una unidad asignada dentro del alcance
    Cuando solicito N/A con razón
    Entonces queda NA_REQUESTED sin score y sigue en denominador de cobertura

  Escenario: AC-US014-02 — excepción o caso límite
    Dado que una práctica sin implementar pero aplicable o solicitud sin razón
    Cuando intento excluirla
    Entonces no se aprueba la exclusión; se conserva o devuelve para corrección
```

#### US-015 — Resolver no aplicabilidad

**Historia:** Como evaluador, quiero aprobar o rechazar solicitudes N/A, para preservar la validez del alcance aplicable.

**Trazabilidad:** UC-015; RF-05, RF-07. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-014.

```gherkin
# language: es
Característica: Resolver no aplicabilidad
  Escenario: AC-US015-01 — comportamiento esperado
    Dado que una solicitud justificada y permiso de revisión
    Cuando apruebo N/A
    Entonces queda NA_APPROVED sin score con aprobador y fecha; sale del denominador aplicable

  Escenario: AC-US015-02 — excepción o caso límite
    Dado que una solicitud rechazada o decisión sin permiso
    Cuando se procesa la decisión
    Entonces si se rechaza por evaluador vuelve a PENDING; sin permiso no cambia
```

#### US-019 — Definir y aprobar objetivos

**Historia:** Como evaluador, quiero establecer metas justificadas por unidad, para comparar madurez con el contexto de la organización.

**Trazabilidad:** UC-019; RF-08. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-010.

```gherkin
# language: es
Característica: Definir y aprobar objetivos
  Escenario: AC-US019-01 — comportamiento esperado
    Dado que una unidad en alcance de una revisión editable
    Cuando registro objetivo entero 0–5, justificación y aprobación
    Entonces queda objetivo trazable con importancia 1–3 si corresponde

  Escenario: AC-US019-02 — excepción o caso límite
    Dado que objetivo inválido o revisión cerrada
    Cuando intento guardar
    Entonces se rechaza sin modificar el perfil
```

#### US-042 — Aportar observaciones como colaborador

**Historia:** Como colaborador, quiero registrar información de unidades asignadas, para facilitar la evaluación sin decidir el score.

**Trazabilidad:** UC-013; RF-03, RF-05. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-012.

```gherkin
# language: es
Característica: Aportar observaciones como colaborador
  Escenario: AC-US042-01 — comportamiento esperado
    Dado que una unidad asignada en IN_PROGRESS
    Cuando registro una observación
    Entonces se guarda aporte con autor e historial sin alterar score definitivo

  Escenario: AC-US042-02 — excepción o caso límite
    Dado que una unidad no asignada o revisión cerrada
    Cuando intento registrar observación
    Entonces se rechaza sin cambios
```

### EP-05 — Evidence Management

#### US-016 — Adjuntar evidencias de forma segura

**Historia:** Como colaborador o evaluador, quiero vincular evidencia documental o técnica, para sustentar las prácticas evaluadas.

**Trazabilidad:** UC-016; RF-06. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-012, EN-005.

```gherkin
# language: es
Característica: Adjuntar evidencias de forma segura
  Escenario: AC-US016-01 — comportamiento esperado
    Dado que una unidad asignada y archivo admitido dentro de cuota
    Cuando lo adjunto
    Entonces se guarda en cuarentena privada con hash, vínculo y escaneo pendiente; solo CLEAN y AVAILABLE habilitan acceso autorizado

  Escenario: AC-US016-02 — excepción o caso límite
    Dado que un archivo bloqueado, inválido o error de escaneo
    Cuando intento acceder a sus bytes
    Entonces no se habilita descarga y se conserva estado técnico trazable
```

#### US-017 — Revisar evidencia individual

**Historia:** Como evaluador, quiero validar o rechazar una evidencia, para asegurar su pertinencia y calidad.

**Trazabilidad:** UC-017; RF-06. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-016.

```gherkin
# language: es
Característica: Revisar evidencia individual
  Escenario: AC-US017-01 — comportamiento esperado
    Dado que una evidencia presentada y accesible
    Cuando registro una decisión motivada
    Entonces se conserva revisión metodológica y no cambia automáticamente el score

  Escenario: AC-US017-02 — excepción o caso límite
    Dado que una evidencia bloqueada o sin permiso
    Cuando intento validarla como archivo disponible
    Entonces se deniega la operación o se exige sustento alternativo válido
```

#### US-018 — Validar suficiencia por unidad

**Historia:** Como evaluador, quiero confirmar el respaldo del conjunto de evidencias, para distinguir puntuación de solidez del resultado.

**Trazabilidad:** UC-018; RF-06, RF-07. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-013, US-017.

```gherkin
# language: es
Característica: Validar suficiencia por unidad
  Escenario: AC-US018-01 — comportamiento esperado
    Dado que una unidad SCORED con criterios y conjunto de evidencia revisado
    Cuando registro suficiencia motivada
    Entonces se guarda la decisión ligada a la versión de entradas y cuenta para EVI

  Escenario: AC-US018-02 — excepción o caso límite
    Dado que cambia una respuesta o evidencia relevante después de validar
    Cuando consulto respaldo o intento cerrar
    Entonces la decisión previa ya no cuenta y se exige nueva validación
```

#### US-036 — Consultar y descargar evidencias

**Historia:** Como usuario con permiso específico, quiero acceder a evidencias autorizadas, para verificar el sustento de una práctica.

**Trazabilidad:** UC-036; RF-06. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-016.

```gherkin
# language: es
Característica: Consultar y descargar evidencias
  Escenario: AC-US036-01 — comportamiento esperado
    Dado que una evidencia CLEAN y AVAILABLE vinculada a una unidad autorizada
    Cuando solicito descarga
    Entonces se comprueba permiso vigente y se entrega como archivo privado auditado

  Escenario: AC-US036-02 — excepción o caso límite
    Dado que un archivo bloqueado, purgado o de otro tenant
    Cuando solicito descarga
    Entonces se deniega sin revelar ruta ni contenido
```

#### US-044 — Gestionar retención y retiro de evidencia

**Historia:** Como administrador autorizado para retención, quiero retirar vínculos o purgar archivos según política, para minimizar datos sin perder trazabilidad histórica.

**Trazabilidad:** UC-036; RF-06. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-036, US-026, EN-005.

```gherkin
# language: es
Característica: Gestionar retención y retiro de evidencia
  Escenario: AC-US044-01 — comportamiento esperado
    Dado que una evidencia con retención vencida, sin legal_hold y permiso específico
    Cuando solicito purga conforme a política
    Entonces se ejecuta de modo idempotente y se registra constancia; snapshot conserva estado histórico

  Escenario: AC-US044-02 — excepción o caso límite
    Dado que un archivo bajo legal_hold, retención vigente o permiso insuficiente
    Cuando intento purgar
    Entonces se deniega sin borrar bytes
```

### EP-06 — Maturity & Gap Analysis

#### US-020 — Consultar indicadores de madurez

**Historia:** Como usuario autorizado, quiero consultar MMI, MMP, ACI y EVI, para interpretar resultados y calidad de evaluación.

**Trazabilidad:** UC-020; RF-07. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.2.0. **Estado:** Backlog.

**Dependencias:** US-013, US-015, US-018, EN-006.

```gherkin
# language: es
Característica: Consultar indicadores de madurez
  Escenario: AC-US020-01 — comportamiento esperado
    Dado que cuatro unidades en alcance con valores 0, 4, PENDING y NA_APPROVED; solo 4 respaldada
    Cuando consulto los indicadores
    Entonces MMI=2, MMP=40%, ACI=66.67% y EVI=50%, con denominadores y etiqueta provisional

  Escenario: AC-US020-02 — excepción o caso límite
    Dado que todas las unidades son N/A aprobadas
    Cuando solicito el cálculo
    Entonces madurez y cobertura aplicable son NULL y no se inventan ceros
```

#### US-021 — Consultar brechas y prioridades

**Historia:** Como usuario autorizado, quiero comparar actual y objetivo por unidad, para identificar déficits de madurez.

**Trazabilidad:** UC-021; RF-08, RF-10. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.3.0. **Estado:** Backlog.

**Dependencias:** US-019, US-020.

```gherkin
# language: es
Característica: Consultar brechas y prioridades
  Escenario: AC-US021-01 — comportamiento esperado
    Dado que una unidad con actual 2, objetivo 4 e importancia 3
    Cuando consulto brechas
    Entonces brecha=2, GPI=6, con prioridad diferenciada del riesgo

  Escenario: AC-US021-02 — excepción o caso límite
    Dado que otra unidad tiene actual 5 y objetivo 4, y otra está pendiente con objetivo 4
    Cuando calculo las brechas
    Entonces se muestran 0 y desconocida respectivamente; no se compensan déficits
```

### EP-07 — Recommendations

#### US-022 — Generar recomendaciones básicas

**Historia:** Como evaluador, quiero obtener sugerencias según brechas y rúbricas, para identificar acciones para el siguiente nivel.

**Trazabilidad:** UC-022; RF-10. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.3.0. **Estado:** Backlog.

**Dependencias:** US-008, US-021.

```gherkin
# language: es
Característica: Generar recomendaciones básicas
  Escenario: AC-US022-01 — comportamiento esperado
    Dado que una brecha positiva y regla vigente del siguiente nivel
    Cuando genero recomendaciones
    Entonces se crea sugerencia DRAFT versionada con acción, evidencia y criterio de cierre, sin duplicar al repetir

  Escenario: AC-US022-02 — excepción o caso límite
    Dado que una regla ausente o entrada obsoleta
    Cuando solicito generación
    Entonces se informa ausencia o se exige nueva entrada; no se inventa regla
```

#### US-023 — Revisar y aprobar recomendaciones

**Historia:** Como evaluador, quiero adaptar sugerencias al contexto, para emitir recomendaciones justificadas.

**Trazabilidad:** UC-023; RF-10. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.3.0. **Estado:** Backlog.

**Dependencias:** US-022.

```gherkin
# language: es
Característica: Revisar y aprobar recomendaciones
  Escenario: AC-US023-01 — comportamiento esperado
    Dado que una sugerencia vigente vinculada a una brecha
    Cuando la reviso y apruebo con permiso
    Entonces se conserva versión, actor y justificación sin cambiar madurez

  Escenario: AC-US023-02 — excepción o caso límite
    Dado que la entrada cambió o la revisión está cerrada
    Cuando intento aprobar la sugerencia obsoleta
    Entonces se rechaza; no se altera el snapshot
```

### EP-08 — Assessment Lifecycle

#### US-024 — Enviar evaluación a revisión

**Historia:** Como evaluador, quiero someter el diagnóstico a revisión formal, para verificar condiciones previas al cierre.

**Trazabilidad:** UC-024; RF-03, RF-05. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-013, US-015, US-018, US-019.

```gherkin
# language: es
Característica: Enviar evaluación a revisión
  Escenario: AC-US024-01 — comportamiento esperado
    Dado que una revisión IN_PROGRESS sin PENDING ni NA_REQUESTED
    Cuando solicito revisión
    Entonces pasa a UNDER_REVIEW y se bloquea edición ordinaria

  Escenario: AC-US024-02 — excepción o caso límite
    Dado que existe una unidad pendiente
    Cuando intento enviar
    Entonces permanece IN_PROGRESS y se muestran pendientes
```

#### US-025 — Devolver evaluación para correcciones

**Historia:** Como evaluador con permiso de revisión, quiero registrar observaciones y devolver la revisión, para corregir inconsistencias antes de cerrar.

**Trazabilidad:** UC-025; RF-03. **Prioridad:** Must. **SP:** 3. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-024.

```gherkin
# language: es
Característica: Devolver evaluación para correcciones
  Escenario: AC-US025-01 — comportamiento esperado
    Dado que una revisión UNDER_REVIEW con observaciones
    Cuando solicito corrección motivada
    Entonces pasa a IN_PROGRESS con historial

  Escenario: AC-US025-02 — excepción o caso límite
    Dado que una revisión COMPLETED
    Cuando intento devolverla
    Entonces se rechaza; solo procede rectificación nueva
```

#### US-026 — Finalizar evaluación documentada

**Historia:** Como evaluador autorizado, quiero cerrar una revisión con resultados congelados, para conservar un diagnóstico trazable y reproducible.

**Trazabilidad:** UC-026; RF-03, RF-06, RF-07, RF-08, RF-16. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-020, US-021, US-023, US-024, US-025.

```gherkin
# language: es
Característica: Finalizar evaluación documentada
  Escenario: AC-US026-01 — comportamiento esperado
    Dado que una revisión DOCUMENTED en UNDER_REVIEW con calificaciones justificadas, respaldo vigente, objetivos aprobados y versión esperada
    Cuando confirmo cierre
    Entonces en una transacción se guarda un snapshot único, resultados y auditoría, y pasa a COMPLETED

  Escenario: AC-US026-02 — excepción o caso límite
    Dado que falta respaldo u objetivo aprobado, o cambia la revisión concurrentemente
    Cuando intento finalizar
    Entonces se rechaza o informa conflicto sin snapshot parcial ni duplicado
```

#### US-027 — Archivar evaluación finalizada

**Historia:** Como evaluador autorizado, quiero archivar una revisión cerrada, para separar trabajo activo de histórico.

**Trazabilidad:** UC-027; RF-03, RF-15. **Prioridad:** Should. **SP:** 2. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-026.

```gherkin
# language: es
Característica: Archivar evaluación finalizada
  Escenario: AC-US027-01 — comportamiento esperado
    Dado que una revisión COMPLETED
    Cuando solicito archivo con razón
    Entonces pasa a ARCHIVED y el snapshot queda intacto

  Escenario: AC-US027-02 — excepción o caso límite
    Dado que una revisión abierta
    Cuando intento archivar
    Entonces se rechaza
```

#### US-028 — Rectificar evaluación cerrada

**Historia:** Como evaluador autorizado, quiero crear una nueva revisión ante un error, para corregir sin alterar resultados originales.

**Trazabilidad:** UC-028; RF-03, RF-15. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-026.

```gherkin
# language: es
Característica: Rectificar evaluación cerrada
  Escenario: AC-US028-01 — comportamiento esperado
    Dado que una revisión cerrada y ninguna otra editable
    Cuando solicito rectificación con motivo
    Entonces se crea DRAFT vinculada con nuevos IDs y revalidación requerida; original inalterada

  Escenario: AC-US028-02 — excepción o caso límite
    Dado que ya existe una revisión editable
    Cuando intento crear otra
    Entonces se rechaza sin sobrescribir datos
```

### EP-09 — Analytics

#### US-029 — Consultar dashboard

**Historia:** Como directivo o usuario autorizado, quiero visualizar indicadores y brechas de mi evaluación, para tomar decisiones informadas.

**Trazabilidad:** UC-029; RF-11. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.3.0. **Estado:** Backlog.

**Dependencias:** US-020, US-021, US-023.

```gherkin
# language: es
Característica: Consultar dashboard
  Escenario: AC-US029-01 — comportamiento esperado
    Dado que una evaluación accesible con indicadores calculados
    Cuando abro el dashboard
    Entonces se muestran madurez, cobertura, EVI, brechas y estado provisional cuando corresponda

  Escenario: AC-US029-02 — excepción o caso límite
    Dado que una evaluación sin resultados o ajena al tenant
    Cuando solicito el panel
    Entonces se muestra estado vacío autorizado o se deniega, sin mezclar cachés
```

#### US-030 — Visualizar radar actual y objetivo

**Historia:** Como usuario autorizado, quiero comparar perfiles por función, para detectar diferencias visualmente.

**Trazabilidad:** UC-030; RF-12. **Prioridad:** Should. **SP:** 5. **Milestone:** 0.3.0. **Estado:** Backlog.

**Dependencias:** US-021, US-029.

```gherkin
# language: es
Característica: Visualizar radar actual y objetivo
  Escenario: AC-US030-01 — comportamiento esperado
    Dado que pares comparables de actual y objetivo
    Cuando abro el radar
    Entonces se muestran seis funciones con escala 0–5 y tabla accesible sobre la misma población

  Escenario: AC-US030-02 — excepción o caso límite
    Dado que una función no tiene pares válidos
    Cuando se genera la visualización
    Entonces se indica N/D y no se representa cero ficticio
```

#### US-033 — Comparar evaluaciones históricas

**Historia:** Como usuario autorizado, quiero comparar diagnósticos compatibles, para medir evolución de madurez.

**Trazabilidad:** UC-033; RF-15. **Prioridad:** Should. **SP:** 8. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-026, US-029.

```gherkin
# language: es
Característica: Comparar evaluaciones históricas
  Escenario: AC-US033-01 — comportamiento esperado
    Dado que dos snapshots compatibles y accesibles con MMI 2 y 3
    Cuando solicito comparación sobre misma población
    Entonces MEI=+1 punto con contexto, versiones y cobertura

  Escenario: AC-US033-02 — excepción o caso límite
    Dado que metodologías o poblaciones incompatibles sin intersección válida
    Cuando solicito comparación
    Entonces se presentan resultados separados sin MEI engañoso
```

### EP-10 — Reporting

#### US-031 — Solicitar informe PDF

**Historia:** Como usuario con permiso de exportación, quiero generar un informe reproducible, para comunicar resultados a responsables.

**Trazabilidad:** UC-031; RF-14. **Prioridad:** Must. **SP:** 8. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-026, EN-005.

```gherkin
# language: es
Característica: Solicitar informe PDF
  Escenario: AC-US031-01 — comportamiento esperado
    Dado que una revisión accesible y plantilla PDF autorizada
    Cuando solicito el informe
    Entonces se encola job durable con snapshot o entrada provisional congelada; READY solo con archivo completo

  Escenario: AC-US031-02 — excepción o caso límite
    Dado que permiso revocado antes de procesar o fallo de renderizado
    Cuando el worker procesa la solicitud
    Entonces no se publica archivo no autorizado o parcial; queda estado controlado
```

#### US-032 — Consultar y descargar informe

**Historia:** Como usuario autorizado, quiero consultar estado y descargar informes listos, para obtener resultados sin exponer almacenamiento.

**Trazabilidad:** UC-032; RF-14. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-031.

```gherkin
# language: es
Característica: Consultar y descargar informe
  Escenario: AC-US032-01 — comportamiento esperado
    Dado que un informe READY y permiso vigente
    Cuando solicito descarga
    Entonces se entrega el archivo privado autorizado y se audita

  Escenario: AC-US032-02 — excepción o caso límite
    Dado que permiso revocado, informe ajeno o hash inconsistente
    Cuando solicito descarga
    Entonces se deniega sin exponer ruta ni bytes
```

#### US-043 — Exportar resultados Excel

**Historia:** Como usuario con permiso de exportación, quiero obtener datos estructurados en XLSX, para realizar análisis complementarios.

**Trazabilidad:** UC-031; RF-14. **Prioridad:** Should. **SP:** 5. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-031, US-032.

```gherkin
# language: es
Característica: Exportar resultados Excel
  Escenario: AC-US043-01 — comportamiento esperado
    Dado que una revisión autorizada y exportación XLSX permitida
    Cuando solicito Excel
    Entonces se genera archivo con datos y versiones congeladas, etiquetas y texto no ejecutable como fórmula

  Escenario: AC-US043-02 — excepción o caso límite
    Dado que un campo de texto inicia con signo de fórmula o permiso revocado
    Cuando se procesa la exportación
    Entonces el texto se neutraliza o se cancela por falta de autorización
```

### EP-11 — Administration & Audit

#### US-034 — Consultar auditoría

**Historia:** Como administrador o auditor autorizado, quiero consultar eventos de mi ámbito, para verificar trazabilidad de operaciones.

**Trazabilidad:** UC-034; RF-16. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.9.0. **Estado:** Backlog.

**Dependencias:** US-001, US-003, EN-002.

```gherkin
# language: es
Característica: Consultar auditoría
  Escenario: AC-US034-01 — comportamiento esperado
    Dado que eventos organizacionales y globales registrados
    Cuando consulto con filtros autorizados
    Entonces se devuelven eventos paginados minimizados según ámbito

  Escenario: AC-US034-02 — excepción o caso límite
    Dado que intento acceder a eventos de otro tenant o alterarlos
    Cuando envío la solicitud
    Entonces se deniega y no se modifica ningún evento
```

#### US-035 — Gestionar preferencias e idioma

**Historia:** Como usuario o administrador autorizado, quiero usar español o inglés y configurar ajustes permitidos, para adaptar la plataforma a mi contexto.

**Trazabilidad:** UC-035; RF-17. **Prioridad:** Must. **SP:** 5. **Milestone:** 0.1.0. **Estado:** Backlog.

**Dependencias:** US-001.

```gherkin
# language: es
Característica: Gestionar preferencias e idioma
  Escenario: AC-US035-01 — comportamiento esperado
    Dado que una sesión y preferencias autorizadas
    Cuando cambio idioma o ajuste dentro de mi ámbito
    Entonces se conserva la preferencia y los códigos NIST no cambian

  Escenario: AC-US035-02 — excepción o caso límite
    Dado que un usuario sin permiso intenta cambiar política global
    Cuando envía ajuste
    Entonces se rechaza sin modificar configuración
```

### EP-12 — Risk & Improvement

#### US-037 — Registrar y evaluar riesgo

**Historia:** Como evaluador de riesgos autorizado, quiero documentar escenarios y evaluarlos con método independiente, para comprender exposición real al riesgo.

**Trazabilidad:** UC-037; RF-09. **Prioridad:** Won’t (v1.0). **SP:** -. **Milestone:** 2.0.0. **Estado:** Backlog.

**Dependencias:** US-021, US-026.

```gherkin
# language: es
Característica: Registrar y evaluar riesgo
  Escenario: AC-US037-01 — comportamiento esperado
    Dado que una metodología de riesgo aprobada y escenario con activos y consecuencias
    Cuando registro y evalúo el escenario
    Entonces se conserva evaluación independiente, justificación y vínculo opcional a brechas

  Escenario: AC-US037-02 — excepción o caso límite
    Dado que una brecha alta sin escenario ni datos de riesgo
    Cuando solicito clasificación definitiva
    Entonces no se infiere criticidad automáticamente
```

#### US-038 — Gestionar tratamiento y riesgo residual

**Historia:** Como responsable autorizado, quiero documentar tratamiento y aceptación, para gestionar riesgo residual de forma trazable.

**Trazabilidad:** UC-038; RF-09. **Prioridad:** Won’t (v1.0). **SP:** -. **Milestone:** 2.0.0. **Estado:** Backlog.

**Dependencias:** US-037.

```gherkin
# language: es
Característica: Gestionar tratamiento y riesgo residual
  Escenario: AC-US038-01 — comportamiento esperado
    Dado que un escenario evaluado y autoridad de aceptación definida
    Cuando registro tratamiento y decisión autorizada
    Entonces quedan medidas, responsable, plazo y evaluación residual versionados

  Escenario: AC-US038-02 — excepción o caso límite
    Dado que un actor carece de autoridad de aceptación
    Cuando intenta aceptar riesgo
    Entonces se deniega sin cambiar decisión
```

#### US-039 — Crear plan de mejora

**Historia:** Como administrador o evaluador autorizado, quiero convertir recomendaciones en tareas, para organizar acciones, responsables y plazos.

**Trazabilidad:** UC-039; RF-13. **Prioridad:** Won’t (v1.0). **SP:** -. **Milestone:** 2.0.0. **Estado:** Backlog.

**Dependencias:** US-023, US-026.

```gherkin
# language: es
Característica: Crear plan de mejora
  Escenario: AC-US039-01 — comportamiento esperado
    Dado que recomendaciones autorizadas y responsables del mismo tenant
    Cuando creo un plan con tareas
    Entonces se registran tareas y referencias versionadas sin cambiar madurez

  Escenario: AC-US039-02 — excepción o caso límite
    Dado que un responsable de otro tenant o referencia ajena
    Cuando intento asignarlo
    Entonces se rechaza
```

#### US-040 — Dar seguimiento a acciones de mejora

**Historia:** Como responsable de tarea, quiero registrar avance y evidencia de implementación, para demostrar progreso y preparar reevaluación.

**Trazabilidad:** UC-040; RF-13. **Prioridad:** Won’t (v1.0). **SP:** -. **Milestone:** 2.0.0. **Estado:** Backlog.

**Dependencias:** US-039.

```gherkin
# language: es
Característica: Dar seguimiento a acciones de mejora
  Escenario: AC-US040-01 — comportamiento esperado
    Dado que una tarea asignada con criterio de cierre y evidencia exigida
    Cuando registro avance y se aprueba cumplimiento
    Entonces se actualiza tarea con historial sin cambiar score histórico

  Escenario: AC-US040-02 — excepción o caso límite
    Dado que una tarea sin evidencia requerida o actor no asignado
    Cuando intento cerrarla
    Entonces se rechaza; la mejora de madurez requiere nueva evaluación
```

## 6. Habilitadores técnicos y metodológicos

| ID | Entregable | Milestone | SP | Dependencias | Trazabilidad |
|---|---|---|---:|---|---|
| EN-001 | Fundación del monorepo y entorno reproducible | 0.1.0 | 5 | - | RNF-16/17, SAD |
| EN-002 | Aislamiento, autorización y auditoría desde el inicio | 0.1.0 | 8 | EN-001 | RNF-01/02/06/09/14, DB-T01/02/03/11/15 |
| EN-003 | CI y controles de calidad de código | 0.1.0 | 5 | EN-001 | RNF-16/17, SAD |
| EN-004 | Instrumento MMAM 03.1: producción y revisión de contenido | 0.1.0 | - | EN-001 | RF-04, MMAM 03.1 |
| EN-005 | Almacenamiento privado y jobs durables | 0.2.0 | 8 | EN-001, EN-002 | RF-06/14, RNF-07/08/14/18, DB-T12/13 |
| EN-006 | Motor MMAM puro y pruebas de referencia | 0.2.0 | 8 | EN-001, EN-003 | RF-07/08, RNF-19, MM-T01–13 |
| EN-007 | Observabilidad y recuperación coordinada | 0.9.0 | 8 | EN-005, US-031 | RNF-12/13/14/18, DB-T14 |
| EN-008 | Verificación de seguridad integral | 1.0.0 | 8 | US-026, US-032, US-034, US-044, EN-007 | RNF-01–09/18, SAD, futuro 09 |
| EN-009 | Rendimiento, accesibilidad y capacidad | 1.0.0 | 8 | US-029, US-030, US-032, US-033, US-043, EN-007 | RNF-10–12/15/20 |
| EN-010 | Piloto y validación metodológica de MMAM | 1.0.0 | - | EN-004, EN-006, US-026, US-032 | MMAM sección 17, RNF-19 |

### EN-001 — Fundación del monorepo y entorno reproducible

**Aceptación del entregable:** Repositorio, Compose de desarrollo, configuraciones sin secretos, migración base y health checks; un clon limpio inicia entorno con datos sintéticos siguiendo instrucciones.

### EN-002 — Aislamiento, autorización y auditoría desde el inicio

**Aceptación del entregable:** Roles DB mínimos, RLS, FK compuestas, contexto por transacción, autorización de objeto y auditoría append-only. Pruebas negativas con dos tenants, contexto ausente y pool reutilizado; ninguna fuga ni mutación no autorizada. Aplicar a cada tabla nueva antes de exponerla.

### EN-003 — CI y controles de calidad de código

**Aceptación del entregable:** Pipeline con lint, tipos, unitarias, integración PostgreSQL real, pruebas de interfaz, detección de secretos y dependencias; fallos bloquean merge/release según política. Dependencias fijadas y SBOM al publicar.

### EN-004 — Instrumento MMAM 03.1: producción y revisión de contenido

**Aceptación del entregable:** Entregar catálogo oficial trazable, 106 preguntas principales, criterios 0–5, evidencias, aplicabilidad y reglas recomendadas, ES/EN y peso 1. Validación estructural y revisión metodológica por expertos antes de publicar como instrumento utilizable; dividir por función en tickets de contenido y registrar discrepancias. Esfuerzo por estimar; para desarrollo interno usar fixture sintético separado, no presentarlo como instrumento completo.

### EN-005 — Almacenamiento privado y jobs durables

**Aceptación del entregable:** Adaptador privado, cuarentena, escaneo que falla cerrado, cuotas, lease y reintentos idempotentes, reconciliación DB/archivos y pruebas de worker vencido. Sin acceso directo público.

### EN-006 — Motor MMAM puro y pruebas de referencia

**Aceptación del entregable:** Implementar funciones puras versionadas y precisión de umbrales, denominadores y agregados; tests MM-T01–13 reproducibles, sin DB ni red. GPI sin importancia y demás casos límite deben resolverse en metodología; no introducir conversión a Tiers.

### EN-007 — Observabilidad y recuperación coordinada

**Aceptación del entregable:** Métricas p95, cola, salud y respaldos; logs sin secretos; restauración aislada de DB, IdP, archivos y claves, verificación de hashes; medir RPO 24 h y RTO 4 h y registrar evidencia.

### EN-008 — Verificación de seguridad integral

**Aceptación del entregable:** Pruebas de autorización, sesión, CSRF, inyección, cuarentena, renderer, exportaciones, retención, dependencias y logs; corregir bloqueantes y documentar riesgos residuales aprobados. Alcance de verificación se define en 09 y 10; no sustituye revisión independiente.

### EN-009 — Rendimiento, accesibilidad y capacidad

**Aceptación del entregable:** Medir p95 <3 s, informe PDF <30 s incluida cola en carga habitual; escenario 20 concurrentes, 10 organizaciones y 100 evaluaciones; teclado, contraste, móvil y tabla alternativa al radar; registrar resultados y limitaciones de disponibilidad 99.5% mensual, sin garantía por nodo único.

### EN-010 — Piloto y validación metodológica de MMAM

**Aceptación del entregable:** Protocolo con expertos, evaluadores independientes, análisis de desacuerdos y piloto voluntario. Documentar revisión de rúbricas, concordancia (objetivo exploratorio kappa ponderado ≥0.70), limitaciones e incertidumbre; no afirmar validez general ni certificación NIST. Esfuerzo y calendario sujetos a disponibilidad de participantes.

## 7. Trazabilidad por requisitos y casos de uso

| RF | Historias |
|---|---|
| RF-01 | US-003, US-004, US-005 |
| RF-02 | US-001, US-002, US-003, US-006, US-007, US-041 |
| RF-03 | US-010, US-011, US-012, US-013, US-024, US-025, US-026, US-027, US-028, US-042 |
| RF-04 | US-008, US-009, US-010, US-012 |
| RF-05 | US-012, US-013, US-014, US-015, US-024, US-042 |
| RF-06 | US-016, US-017, US-018, US-026, US-036, US-044 |
| RF-07 | US-015, US-018, US-020, US-026 |
| RF-08 | US-019, US-021, US-026 |
| RF-09 | US-037, US-038 |
| RF-10 | US-021, US-022, US-023 |
| RF-11 | US-029 |
| RF-12 | US-030 |
| RF-13 | US-039, US-040 |
| RF-14 | US-031, US-032, US-043 |
| RF-15 | US-027, US-028, US-033 |
| RF-16 | US-026, US-034 |
| RF-17 | US-008, US-009, US-035 |

| UC | Historias |
|---|---|
| UC-001 | US-001 |
| UC-002 | US-002, US-041 |
| UC-003 | US-003 |
| UC-004 | US-004 |
| UC-005 | US-005 |
| UC-006 | US-006 |
| UC-007 | US-007 |
| UC-008 | US-008 |
| UC-009 | US-009 |
| UC-010 | US-010 |
| UC-011 | US-011 |
| UC-012 | US-012 |
| UC-013 | US-013, US-042 |
| UC-014 | US-014 |
| UC-015 | US-015 |
| UC-016 | US-016 |
| UC-017 | US-017 |
| UC-018 | US-018 |
| UC-019 | US-019 |
| UC-020 | US-020 |
| UC-021 | US-021 |
| UC-022 | US-022 |
| UC-023 | US-023 |
| UC-024 | US-024 |
| UC-025 | US-025 |
| UC-026 | US-026 |
| UC-027 | US-027 |
| UC-028 | US-028 |
| UC-029 | US-029 |
| UC-030 | US-030 |
| UC-031 | US-031, US-043 |
| UC-032 | US-032 |
| UC-033 | US-033 |
| UC-034 | US-034 |
| UC-035 | US-035 |
| UC-036 | US-036, US-044 |
| UC-037 | US-037 |
| UC-038 | US-038 |
| UC-039 | US-039 |
| UC-040 | US-040 |

## 8. Milestones y estimaciones

| Milestone | Historias | SP funcionales | Habilitadores | SP técnicos | Total estimado |
|---|---:|---:|---:|---:|---:|
| 0.1.0 | 11 | 57 | 4 | 18 | 75 + trabajo no estimado |
| 0.2.0 | 13 | 72 | 2 | 16 | 88 |
| 0.3.0 | 5 | 28 | 0 | 0 | 28 |
| 0.9.0 | 11 | 63 | 1 | 8 | 71 |
| 1.0.0 | 0 | 0 | 3 | 16 | 16 + trabajo no estimado |
| 2.0.0 | 4 | — | 0 | 0 | — |

Total v1.0: **220 SP funcionales + 58 SP habilitadores estimados = 278 SP**, más EN-004 y EN-010 sin estimar. No incluye v2.0. Se requiere recalibrar tras refinamiento. Las dependencias son condiciones de implementación, no secuencia obligatoria de todas las interacciones del usuario. Las dependencias marcadas entre historias de un milestone se planifican en orden topológico; mocks y fixtures permiten trabajo en paralelo sin liberar instrumentos incompletos.

| Milestone | Criterio de salida |
|---|---|
| 0.1.0 Foundation | Identidad, aislamiento, catálogo consultable, administración base; para publicar instrumento real se exige EN-004. |
| 0.2.0 Assessment Engine | Crear y ejecutar revisión documentada, respuestas y evidencias seguras, objetivos, motor MMAM y pruebas matemáticas. |
| 0.3.0 Analytics | Brechas y recomendaciones revisables, dashboard y radar previsto; resultados preliminares etiquetados. |
| 0.9.0 Beta | Cierre, rectificación, PDF, auditoría, retención, restauración; Excel, histórico y archivo son Should. Primera evaluación completa solo con instrumento válido. |
| 1.0.0 Stable | Todos los Must aceptados; Should completados o diferidos explícitamente; seguridad, capacidad, piloto y riesgos residuales revisados. |
| 2.0.0 Risk Management | Metodología de riesgo, aceptación y plan de mejora definidos y aprobados antes de estimar. |

Si se difieren Should, EN-009 verifica las funcionalidades realmente incluidas y deja explícita la exclusión; no se degrada accesibilidad del resto de la interfaz ni rendimiento. El radar, archivo, Excel e histórico no bloquean MVP, pero su exclusión de estable requiere cambio de alcance documentado.

## 9. Primeras iteraciones (propuesta, sin fechas)

| Iteración | Objetivo | Trabajo candidato |
|---|---|---|
| A | Entorno reproducible y seguridad base | EN-001, EN-002, EN-003; iniciar EN-004 en paralelo |
| B | Identidad y organizaciones | US-001, 002, 004, 006, 007, 003, 005, 035, 041; subdividir según capacidad |
| C | Catálogo de prueba y publicación | US-008, 009; EN-004 para publicación real |
| D | Recorrido de evaluación | EN-006, US-010, 011, 012, 013, 042, 014, 015, 019 |
| E | Respaldo y medición | EN-005, US-016, 017, 018, 036, 020 |

No se asume que cada iteración equivalga a un sprint fijo. El equipo elige tamaño y capacidad, mide velocidad y ajusta. El objetivo inicial es una rebanada vertical que use una organización ficticia y un subconjunto sintético, desde sesión y autorización hasta un indicador calculado; no presentar el subconjunto como diagnóstico completo NIST.

## 10. Definition of Ready (DoR)

- Rol, necesidad y valor claros; UC y RF relacionados.
- Criterios de aceptación verificables, caso límite y reglas metodológicas definidos.
- Dependencias identificadas; permisos, datos, estados y cambios de contrato discutidos; fixtures disponibles.
- Sin decisión bloqueante no resuelta; historia pequeña o dividida, estimada por el equipo. Si no puede estimarse, hacer investigación o refinamiento, no asignar puntos arbitrarios.

## 11. Definition of Done (DoD)

- Criterios positivos y negativos aceptados; pruebas unitarias/integración/E2E según riesgo; MM-T, DB-T y UCS-T relevantes ejecutados.
- Autorización de objeto, RLS, transacciones, auditoría, versionado, minimización de datos y errores controlados verificados cuando corresponda; ninguna nueva tabla de tenant sin aislamiento.
- UI con estados vacíos, carga y error; español/inglés, teclado y accesibilidad cuando corresponda. No trasladar cálculos MMAM a frontend.
- Código revisado, CI verde, dependencias evaluadas, sin secretos ni vulnerabilidades bloqueantes sin resolver; migraciones reproducibles y estrategia de rollback/compatibilidad.
- Documentación y contrato actualizados; evidencia de prueba registrada en issue; aceptación por responsable designado. Para entrega estable, gates de sección 8 y revisión metodológica cumplidos. No confundir Done de historia con validación científica de MMAM.

## 12. GitHub Projects: propuesta de organización

Un proyecto para MaP-Sec, issues con títulos `[US-013] Calificar una unidad`, `[EN-002] Aislamiento y autorización`, y épicas como issues padre o agrupaciones según configuración disponible. Campos propuestos: Status (Backlog, Ready, In Progress, In Review, Testing, Done), Epic, Priority (M/S/C/W), Story Points, Milestone, UC, RF, Blocked (sí/no), Assignee. Bloqueado es condición adicional, no reemplaza el estado. Etiquetas: `type:story`, `type:enabler`, `type:bug`, `type:spike`, `security`, `methodology`, `backend`, `frontend`, `database`, `testing`, `documentation`, `blocked`. No crear issues ni asignar responsables sin aprobación del usuario.

### Plantilla de issue (Markdown)

```markdown
## Historia
Como ..., quiero ..., para ...

## Trazabilidad
- Epic: EP-XX
- Use case: UC-XXX
- Requisito: RF-XX
- Prioridad / SP / milestone:
- Dependencias:

## Criterios de aceptación
- [ ] AC-USXXX-01: Dado / Cuando / Entonces
- [ ] AC-USXXX-02: Dado / Cuando / Entonces

## Tareas
- [ ] Dominio y aplicación
- [ ] API y persistencia
- [ ] Interfaz (si corresponde)
- [ ] Autorización, auditoría y pruebas
- [ ] Documentación y revisión
```

Ejemplo US-013: TASK-US013-01 invariantes de score y criterios; 02 caso de uso y bloqueo de revisión; 03 repositorio, historial y autorización; 04 API y UI de rúbrica; 05 pruebas de score 0 vs pendiente, score fuera de rango, actor CO y cambio concurrente; 06 invalidación de suficiencia y documentación. Subtareas no suman puntos adicionales si ya están incluidas en historia.

## 13. Decisiones abiertas, límites y siguiente paso

La división de historias, priorización, puntos y milestones son propuestas, no compromisos de duración. El instrumento 03.1 de 106 rúbricas y piloto/validación siguen pendientes y bloquean la entrega profesional completa; los estimados excluyen ese trabajo y no se ha validado MMAM científicamente. Se requiere resolver política de todas N/A, prioridad sin importancia, SELF_DECLARED, aprobación de objetivos, revisión independiente, sustitución de borradores, retención/cuotas y acceso histórico de auditores. El SRS definitivo debe reconciliar trazabilidad de subrequisitos y RNF con las historias antes de comprometer entregas. No se han creado issues ni repositorio, ejecutado pruebas o implementado funcionalidades. El siguiente documento es `docs/08-api-specification.md`, con contrato OpenAPI, rutas, modelos de datos, autenticación BFF, errores, paginación, idempotencia y concurrencia, vinculados a US/UC/RF.
