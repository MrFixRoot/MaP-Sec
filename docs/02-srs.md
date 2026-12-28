# MaP-Sec — Software Requirements Specification (SRS)

| Atributo | Valor |
|---|---|
| Proyecto | MaP-Sec — Maturity Assessment Platform for Security |
| Identificador | MAP-SEC-SRS-001 |
| Versión documental | 0.1.0 |
| Estado | Borrador para revisión |
| Fecha | 22 de diciembre de 2026 |
| Versión de producto objetivo | 1.0.0 |
| Ruta propuesta | `docs/02-srs.md` |

## 1. Introducción

### 1.1 Propósito

Definir requisitos funcionales, no funcionales, de seguridad, reglas de negocio y criterios de aceptación para una plataforma web de evaluación de madurez de ciberseguridad basada inicialmente en NIST CSF 2.0. El documento es una propuesta de requisitos, no una declaración de conformidad ni evidencia de implementación.

### 1.2 Objetivos

Evaluar madurez; centralizar respuestas y evidencias; comparar perfiles actual y objetivo; identificar brechas; generar recomendaciones e informes; mantener trazabilidad y facilitar futuras extensiones a otros marcos.

### 1.3 Alcance y versiones

- **1.0.0:** organizaciones, usuarios, roles, catálogo, evaluaciones, evidencias, cálculo, brechas, recomendaciones básicas, dashboard, radar e informe PDF. Excel e historial comparativo son objetivos secundarios de la versión.
- **2.0.0:** registro y evaluación de riesgos, matriz, tratamiento, planes de mejora y seguimiento.
- **3.0.0:** asistencia con IA, sujeta a validación humana.
- **4.0.0:** integraciones empresariales, SIEM, GRC y gestión de activos.

El MVP es el núcleo obligatorio de la versión 1.0.0; no requiere las funciones de prioridad media para demostrar su flujo básico. No incluye escaneo de vulnerabilidades, certificación automática, análisis predictivo ni decisión autónoma por IA.

## 2. Actores y permisos

| Actor | Responsabilidad |
|---|---|
| SA — Superadministrador | Administración de instancia, organizaciones y catálogo; no accede a contenido confidencial por defecto. |
| AO — Administrador de organización | Gestiona usuarios, alcance y asignaciones de su organización. |
| EV — Evaluador | Ejecuta, califica, revisa y finaliza evaluaciones autorizadas. |
| CO — Colaborador | Aporta respuestas descriptivas y evidencias asignadas; no emite calificación definitiva. |
| AU — Auditor | Consulta, revisa evidencias y registra observaciones de revisión sin editar la calificación original. |
| EJ — Ejecutivo | Consulta resultados e informes autorizados. |

| Permiso | SA | AO | EV | CO | AU | EJ |
|---|---|---|---|---|---|---|
| Administrar instancia y catálogo | Sí | — | — | — | — | — |
| Gestionar organizaciones | Sí | Propia | — | — | — | — |
| Gestionar usuarios | Instancia | Propia | — | — | — | — |
| Crear evaluaciones | — | Sí | Sí | — | — | — |
| Aportar respuestas/evidencias | — | — | Sí | Asignadas | — | — |
| Calificar/finalizar | — | — | Sí | — | — | — |
| Revisar evidencias | — | — | Sí | — | Sí | — |
| Consultar resultados/exportar | — | Sí | Sí | — | Sí | Sí |
| Consultar auditoría organizacional | — | Sí | — | — | Sí | — |

Todos los permisos se verifican en servidor, con denegación por defecto, aislamiento por organización y alcance de asignación. El acceso excepcional de soporte, si se implementa, deberá aprobarse y auditarse.

## 3. Requisitos funcionales

Identificadores RF-01 a RF-15 conservan la correspondencia con el catálogo inicial RF01 a RF15. Se añaden RF-16 y RF-17 como grupos transversales. Los sufijos identifican requisitos verificables. A = alta/obligatorio en la versión asignada; M = media/objetivo secundario. Cada fila expresa una obligación del sistema y una prueba de aceptación mínima.

### RF-01 — Organizaciones

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-01.01 | Registrar una organización con nombre e identificador único. | Se crea una organización válida; se rechaza un identificador duplicado. |
| RF-01.02 | Editar y desactivar organizaciones sin eliminar su historial. | Una organización desactivada no admite evaluaciones nuevas y conserva registros autorizados. |
| RF-01.03 | Definir unidades, departamentos y alcance organizacional. | Una evaluación puede vincularse a una unidad o alcance identificado. |

### RF-02 — Usuarios y roles

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-02.01 | Crear, activar y desactivar usuarios autorizados. | Un usuario desactivado no puede iniciar ni mantener una sesión válida. |
| RF-02.02 | Asignar roles y membresías de organización. | Un usuario solo obtiene permisos dentro de las membresías asignadas. |
| RF-02.03 | Autenticar usuarios y permitir cierre de sesión y recuperación segura de acceso. | Una sesión cerrada no permite reutilizar sus credenciales de sesión; la recuperación verifica identidad. |
| RF-02.04 | Ofrecer MFA y exigirlo a roles administrativos y evaluadores. | El acceso de un administrador o evaluador requiere un segundo factor configurado. |

### RF-03 — Evaluaciones

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-03.01 | Crear evaluaciones con nombre, organización, alcance, período, responsable y versiones de catálogo y metodología. | No se crea una evaluación si faltan los campos obligatorios. |
| RF-03.02 | Permitir asignar evaluadores y colaboradores a una evaluación. | Un colaborador solo puede acceder a los elementos asignados. |
| RF-03.03 | Gestionar estados borrador, en progreso, en revisión, finalizada y archivada. | Solo se permiten transiciones autorizadas de acuerdo con las reglas de negocio. |
| RF-03.04 | Guardar avances parciales y reanudar evaluaciones. | Las respuestas guardadas permanecen disponibles al volver a iniciar sesión. |
| RF-03.05 | Conservar una revisión inmutable de cada evaluación finalizada. | Modificar una evaluación finalizada requiere crear una revisión vinculada y no altera el original. |

### RF-04 — Catálogo y cuestionarios

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-04.01 | Incorporar las seis funciones, categorías y subcategorías del catálogo oficial NIST CSF 2.0, conservando identificadores y versiones. | El catálogo importado coincide con la fuente oficial seleccionada y no tiene identificadores duplicados. |
| RF-04.02 | Vincular cada pregunta a una subcategoría y a criterios de calificación versionados. | No se publica una pregunta sin vínculo ni criterios completos. |
| RF-04.03 | Mostrar y filtrar el cuestionario por función, categoría y estado. | Los filtros devuelven exclusivamente los elementos correspondientes. |
| RF-04.04 | Conservar el catálogo y cuestionario utilizados por cada evaluación. | Una nueva versión del catálogo no cambia preguntas ni resultados históricos. |

### RF-05 — Respuestas y puntuaciones

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-05.01 | Registrar una calificación entera entre 0 y 5 o los estados pendiente y no aplicable. | Se rechaza una puntuación fuera de rango y se distingue 0 de pendiente. |
| RF-05.02 | Registrar observaciones, justificación, responsable y fecha de cada calificación. | Cada calificación definitiva tiene autor, fecha y justificación. |
| RF-05.03 | Exigir justificación y revisión del evaluador para declarar un elemento no aplicable. | Una exclusión sin justificación o revisión no se considera aprobada. |
| RF-05.04 | Mostrar progreso y cobertura del cuestionario. | El sistema distingue elementos evaluados, pendientes, no aplicables y exclusiones pendientes de revisión. |

### RF-06 — Evidencias

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-06.01 | Adjuntar documentos y registrar referencias de evidencia a respuestas autorizadas. | Una evidencia queda vinculada a su respuesta y conserva autor y fecha. |
| RF-06.02 | Registrar tipo, tamaño, identificador, hash de archivos y estado de revisión. | Cada archivo aceptado tiene metadatos verificables; su hash permite comprobar integridad. |
| RF-06.03 | Permitir marcar evidencias como presentadas, en revisión, validadas o rechazadas. | El cambio de estado conserva responsable, fecha y observaciones. |
| RF-06.04 | Controlar consulta, descarga y eliminación conforme a permisos y retención. | Un usuario sin autorización no puede obtener el archivo ni por URL directa. |

### RF-07 — Motor de madurez

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-07.01 | Calcular madurez por subcategoría, categoría, función y evaluación global. | Un conjunto de prueba con puntuaciones conocidas devuelve los valores esperados. |
| RF-07.02 | Aplicar pesos iguales por pregunta evaluada en la versión inicial. | Las puntuaciones 2, 3 y 4 producen un promedio de 3 y 60 %. |
| RF-07.03 | Excluir pendientes y no aplicables aprobados del cálculo y mostrar cobertura. | Los valores 0, 4, pendiente y no aplicable producen 2/5, 40 % y cobertura de 2/3. |
| RF-07.04 | Identificar resultados sin datos suficientes y conservar la versión de cálculo. | Un conjunto sin respuestas calificadas devuelve sin datos, no 0; el resultado histórico es reproducible. |

### RF-08 — Perfiles y brechas

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-08.01 | Permitir registrar un objetivo de 0 a 5 para cada subcategoría aplicable. | Dos subcategorías pueden tener objetivos diferentes. |
| RF-08.02 | Calcular diferencias positivas entre puntuación actual y objetivo por subcategoría. | Actual 2 y objetivo 4 produce brecha 2; actual 5 y objetivo 4 produce brecha 0. |
| RF-08.03 | Mostrar brechas por función, categoría y subcategoría, con filtros y vínculo a respuestas. | Cada brecha puede rastrearse a su resultado y objetivo. |
| RF-08.04 | Distinguir brecha desconocida de brecha cero. | Sin objetivo o resultado actual no se informa una brecha de cero. |

### RF-09 — Gestión de riesgos

Versión: 2.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-09.01 | Registrar escenarios de riesgo y vincularlos a hallazgos, activos y responsables. | Un riesgo puede vincularse a más de una brecha. |
| RF-09.02 | Calcular nivel de riesgo mediante una metodología independiente de la madurez. | Con probabilidad 3 e impacto 4, la matriz propuesta devuelve 12. |
| RF-09.03 | Registrar tratamiento, aceptación, estado y riesgo residual. | Un cambio de tratamiento conserva responsable y fecha. |

### RF-10 — Recomendaciones

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-10.01 | Generar recomendaciones básicas mediante reglas versionadas asociadas a subcategorías y brechas. | Una brecha con regla asociada genera una sugerencia con referencia de origen. |
| RF-10.02 | Permitir al evaluador revisar, editar y aprobar recomendaciones. | La versión editada conserva trazabilidad y autor; el texto sugerido no se presenta como aprobado automáticamente. |
| RF-10.03 | Mostrar prioridad preliminar basada en criterios transparentes, sin presentarla como criticidad de riesgo. | El usuario puede consultar la regla de priorización y distinguirla del riesgo. |

### RF-11 — Dashboard

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-11.01 | Mostrar puntuación global, por función, cobertura y cantidad de brechas. | Los indicadores coinciden con el motor de evaluación para el mismo alcance. |
| RF-11.02 | Permitir filtrar por organización y evaluación autorizadas. | Los indicadores cambian según el alcance seleccionado sin exponer datos externos. |
| RF-11.03 | Permitir navegar de un indicador al detalle de resultados. | Un indicador por función permite consultar sus categorías y subcategorías. |

### RF-12 — Gráfico radar

Versión: 1.0. Prioridad: M, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-12.01 | Representar seis funciones con perfiles actual y objetivo en escala de 0 a 5. | Cada eje corresponde a una función y presenta los valores calculados. |
| RF-12.02 | Diferenciar ejes sin información y ofrecer una tabla accesible equivalente. | Un eje sin evaluación no se muestra como cero y la tabla conserva la información. |

### RF-13 — Planes de mejora

Versión: 2.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-13.01 | Crear planes de acción vinculados a brechas, riesgos o recomendaciones. | Cada plan identifica el origen de las acciones. |
| RF-13.02 | Asignar responsables, fechas, prioridades y estados a las tareas. | No se publica una tarea sin responsable ni fecha objetivo. |
| RF-13.03 | Registrar evidencias de implementación y seguimiento de tareas. | Completar una tarea conserva evidencia o justificación y no modifica automáticamente una evaluación histórica. |

### RF-14 — Informes

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-14.01 | Generar informes PDF con alcance, versiones, cobertura, madurez, brechas y recomendaciones aprobadas. | El PDF coincide con la evaluación seleccionada e identifica resultados parciales si corresponde. |
| RF-14.02 | Exportar resultados a Excel conforme a los permisos. [Prioridad M] | El archivo contiene datos del alcance seleccionado y no incluye evidencia restringida. |
| RF-14.03 | Registrar la generación y descarga de informes en la auditoría. | Se conserva usuario, fecha, evaluación y tipo de exportación. |

### RF-15 — Historial comparativo

Versión: 1.0. Prioridad: M, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-15.01 | Consultar evaluaciones finalizadas anteriores de la organización. | Se recuperan resultados históricos sin recalcularlos con reglas nuevas. |
| RF-15.02 | Comparar evaluaciones de alcance y metodología compatibles. | Se muestran variaciones; si hay incompatibilidad se advierte y se evita una comparación global engañosa. |

### RF-16 — Auditoría y trazabilidad

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-16.01 | Registrar accesos, cambios de permisos, calificaciones, revisiones, evidencias, cierre y exportaciones. | Un evento de prueba contiene actor, fecha, acción, objeto y organización. |
| RF-16.02 | Permitir a usuarios autorizados consultar y filtrar eventos de auditoría. | Se recuperan únicamente eventos permitidos sin revelar secretos ni otras organizaciones. |

### RF-17 — Configuración e internacionalización

Versión: 1.0. Prioridad: A, salvo indicación.

| ID | El sistema deberá… | Criterio de aceptación |
|---|---|---|
| RF-17.01 | Permitir seleccionar español o inglés en la interfaz. | Las etiquetas principales cambian de idioma sin alterar identificadores NIST ni resultados. |
| RF-17.02 | Conservar texto original del framework y distinguir traducciones y contenido propio. | La interfaz identifica el origen y versión de cada contenido publicado. |

## 4. Requisitos no funcionales

Los objetivos cuantitativos son provisionales hasta acordar infraestructura, carga y condiciones de prueba. Todos se aplican a la versión 1.0.0. Los controles de seguridad son obligatorios desde el primer despliegue con datos reales.

| ID | Categoría | Requisito | Verificación |
|---|---|---|---|
| RNF-01 | Seguridad | Autenticación segura, MFA para roles privilegiados y control de acceso en servidor. | Pruebas de autenticación, MFA y permisos positivos y negativos. |
| RNF-02 | Aislamiento | Ningún usuario accede a datos de una organización ajena sin membresía y permiso explícitos. | Pruebas cruzadas de API, UI, archivos, informes y auditoría. |
| RNF-03 | Comunicaciones | TLS 1.2 o superior para comunicaciones de producción; preferir TLS 1.3. | Verificación de configuración y rechazo de protocolos inferiores. |
| RNF-04 | Datos en reposo | Cifrar información sensible, evidencias y respaldos; separar y proteger claves. | Inspección de almacenamiento, configuración de claves y procedimiento de restauración. |
| RNF-05 | Credenciales | Si existen contraseñas locales, almacenar únicamente hashes robustos con sal, no contraseñas reversibles. No guardar secretos en código o logs. | Revisión de base de datos, repositorio y configuración. |
| RNF-06 | Sesiones | Expiración, revocación y protección contra secuestro de sesión; limitación de intentos de acceso. | Pruebas de expiración, revocación y abuso. |
| RNF-07 | Archivos | Validar tipos y tamaños permitidos, usar cuarentena/inspección de archivos y almacenamiento privado, sin ejecutar contenido cargado. | Rechazo o cuarentena de archivos de prueba no permitidos y verificación de acceso directo. |
| RNF-08 | Seguridad web | Prevenir vulnerabilidades web relevantes mediante validación, parametrización, controles de autorización y gestión de dependencias. | Revisión de amenazas, pruebas de seguridad y escaneo de dependencias; ninguna vulnerabilidad crítica conocida sin resolver antes de producción. |
| RNF-09 | Auditoría | Proteger logs contra modificación o eliminación por usuarios ordinarios; excluir contraseñas, tokens y contenido sensible innecesario. | Pruebas de acceso, integridad y revisión de registros. |
| RNF-10 | Rendimiento | Tiempo de respuesta p95 inferior a 3 s para operaciones habituales, excluyendo exportación y cargas de archivos. | Prueba de carga provisional con 20 usuarios concurrentes y entorno de referencia documentado. |
| RNF-11 | Informes | Generación de un PDF habitual inferior a 30 s. | Medición sobre una evaluación completa, sin anexar archivos de evidencia. |
| RNF-12 | Disponibilidad | Objetivo mensual de 99.5 % para el servicio desplegado en infraestructura acordada. | Monitoreo de disponibilidad de extremo a extremo; no constituye garantía del software en cualquier infraestructura. |
| RNF-13 | Respaldo | Respaldos automáticos y restauración verificable de datos y evidencias. RPO provisional 24 h y RTO 4 h. | Restauración de prueba, comprobación de integridad y medición de tiempos. |
| RNF-14 | Integridad | Validar relaciones, rangos, estados y operaciones concurrentes para evitar pérdida silenciosa de datos. | Pruebas de transacciones, restricciones y edición concurrente. |
| RNF-15 | Usabilidad | Interfaz adaptable a escritorio y móvil; navegación por teclado, etiquetas, contraste y alternativas textuales. | Pruebas de tareas principales y accesibilidad en navegadores acordados. |
| RNF-16 | Mantenibilidad | Arquitectura modular, documentación de API y metodología, migraciones y pruebas automatizadas. | Revisión del repositorio, ejecución de pruebas y migraciones en entorno limpio. |
| RNF-17 | Portabilidad | Despliegue en infraestructura propia sin servicio comercial obligatorio, con configuración externa al código. | Instalación reproducible en entorno de referencia usando documentación. |
| RNF-18 | Privacidad y retención | Política configurable de conservación, eliminación autorizada y tratamiento de evidencias; documentar efecto sobre respaldos. | Pruebas de expiración/eliminación, permisos y trazabilidad; aprobación de política por organización. |
| RNF-19 | Reproducibilidad | Mismos datos, alcance y versión de metodología producen los mismos resultados, sin dependencia de IA. | Pruebas deterministas de puntuación y brechas. |
| RNF-20 | Escalabilidad | Soportar múltiples organizaciones y evaluaciones sin rediseño del modelo de datos. | Prueba de referencia provisional con 10 organizaciones y 100 evaluaciones, sin incumplir el objetivo RNF-10 bajo su carga acordada. |

## 5. Reglas de negocio

| ID | Regla |
|---|---|
| RN-01 | La escala propia MaP-Sec contiene seis valores enteros: 0 Inexistente, 1 Inicial, 2 En desarrollo, 3 Definido, 4 Gestionado, 5 Optimizado. No equivale a los Tiers de NIST. |
| RN-02 | Pendiente y no aplicable son estados independientes de la escala. Un cero explícito sí participa en la puntuación. |
| RN-03 | Solo se excluye del denominador de cobertura un elemento no aplicable aprobado y justificado; una exclusión pendiente cuenta como pendiente. |
| RN-04 | El perfil actual se calcula con las calificaciones definitivas; el objetivo se establece por subcategoría aplicable y puede variar entre ellas. |
| RN-05 | El MVP usa pesos iguales por pregunta dentro de cualquier agrupación. Un grupo sin preguntas calificadas no tiene puntuación. Los pesos configurables quedan pendientes para una versión posterior. |
| RN-06 | Madurez = suma de puntuaciones válidas / número de preguntas calificadas; porcentaje = madurez / 5 × 100. Conservar precisión y redondear únicamente para mostrar. |
| RN-07 | Cobertura = preguntas calificadas / (preguntas del alcance − no aplicables aprobadas) × 100. Si el denominador es cero, mostrar no aplicable/sin datos, no 100 %. Reportar también exclusiones. |
| RN-08 | La brecha por subcategoría = máximo entre 0 y objetivo menos madurez actual. Sin dato actual u objetivo no se puede calcular. |
| RN-09 | La brecha no constituye por sí sola un riesgo. Los riesgos se calculan mediante una metodología independiente en v2.0. |
| RN-10 | La evidencia no asigna puntos por sí sola. El evaluador justifica cada calificación y su sustento o ausencia de evidencia; los niveles deben satisfacer criterios versionados. |
| RN-11 | Una evaluación finalizada conserva respuestas, objetivos, criterios, versiones de catálogo y metodología, resultados y referencias de evidencia. La rectificación crea una revisión nueva. La eliminación autorizada por retención preserva metadatos y deja constancia. |
| RN-12 | Solo el evaluador autorizado finaliza la evaluación; se requiere resolución de los elementos pendientes, aprobación de exclusiones, objetivos definidos para subcategorías aplicables y justificaciones de puntuaciones. |
| RN-13 | Si la cobertura no es completa, el resultado se etiqueta como provisional y no se presenta como diagnóstico definitivo. Los informes parciales quedan marcados como tales. |
| RN-14 | La prioridad de una recomendación básica es orientativa y se basa en reglas documentadas. No se presenta como nivel de riesgo calculado. |
| RN-15 | Ninguna recomendación o acción completada aumenta automáticamente la calificación: requiere reevaluación y registro de evidencia. |
| RN-16 | Los resultados indican alcance, versiones, cobertura y exclusiones, y no acreditan certificación, cumplimiento legal ni aprobación oficial de NIST. |

### 5.1 Escala y clasificación preliminar

| Valor | Nivel |
|---|---|
| 0 | Inexistente |
| 1 | Inicial |
| 2 | En desarrollo |
| 3 | Definido |
| 4 | Gestionado |
| 5 | Optimizado |

Clasificación porcentual interna propuesta, usando intervalos continuos para evitar huecos decimales: [0,20) Crítico; [20,40) Bajo; [40,60) Intermedio; [60,80) Avanzado; [80,100] Optimizado. Esta etiqueta describe un rango de madurez, no una severidad de riesgo ni implica que cada práctica alcance nivel 5. Tanto escala como clasificación requieren validación metodológica; se sugiere reconsiderar la etiqueta «Crítico» para evitar confusión.

### 5.2 Ejemplo de cálculo

Preguntas del alcance: 4. Calificaciones: 0 y 4; una pendiente; una no aplicable aprobada. Madurez = (0+4)/2 = 2/5 = 40 %. Cobertura = 2/(4−1) = 66.67 %. El resultado es provisional. Si todas las preguntas fueran pendientes o no aplicables, no se emite una puntuación numérica.

### 5.3 Estados de la evaluación

```mermaid
stateDiagram-v2
    [*] --> Borrador
    Borrador --> En_progreso
    En_progreso --> En_revision
    En_revision --> En_progreso: Solicitar correcciones
    En_revision --> Finalizada: Validar y cerrar
    Finalizada --> Archivada
```

Las rectificaciones de evaluaciones finalizadas se realizan en una revisión nueva vinculada a la anterior. Archivar no significa borrar.

## 6. Interfaces y datos

- Interfaz web adaptable: administración, cuestionarios, evidencias, dashboards, resultados y exportaciones.
- API de aplicación autenticada, con errores claros y autorización en cada operación. La especificación de endpoints queda para el diseño de API.
- Entidades conceptuales: organizaciones, usuarios, roles/membresías, frameworks/versiones, funciones, categorías, subcategorías, preguntas/criterios, evaluaciones/revisiones, respuestas, perfiles objetivo, evidencias, brechas, recomendaciones, informes y eventos de auditoría. Riesgos y planes de acción se amplían en v2.0.
- Los identificadores de NIST se preservan sin traducir. Las traducciones, preguntas propias, criterios, pesos y reglas quedan versionados y diferenciados del texto oficial.
- Arquitectura candidata: aplicación web de tres capas, monolito modular, frontend React, backend Python/FastAPI, PostgreSQL y almacenamiento privado de evidencias. La selección definitiva de librerías y servicios se documentará en la arquitectura; no se exige una versión concreta aquí.

## 7. Criterios de aceptación del MVP

| ID | Escenario | Resultado exigido |
|---|---|---|
| CA-01 | Registrar organización y usuarios con roles diferentes. | Cada actor dispone exclusivamente de sus permisos. |
| CA-02 | Intentar acceder a una evaluación o archivo de otra organización mediante URL o API. | Acceso denegado; no se filtran metadatos confidenciales. |
| CA-03 | Crear evaluación y recorrer las seis funciones NIST. | Se dispone del catálogo completo y se conservan sus versiones. |
| CA-04 | Guardar respuestas, cerrar sesión y reanudar. | No se pierden respuestas confirmadas. |
| CA-05 | Registrar 0, 4, pendiente y no aplicable aprobado. | Madurez 2/5, porcentaje 40 %, cobertura 66.67 %, estado provisional. |
| CA-06 | Introducir objetivo 4 con puntuación 2. | Brecha 2 y recomendación básica vinculada si hay regla definida. |
| CA-07 | Adjuntar, revisar y descargar una evidencia. | Metadatos, autorización y trazabilidad comprobables. |
| CA-08 | Intentar cerrar una evaluación incompleta; corregir y cerrar. | El primer cierre se rechaza; el segundo conserva una revisión inmutable. |
| CA-09 | Visualizar resultados y exportar PDF. | Los indicadores e informe coinciden con puntuación, cobertura y alcance. |
| CA-10 | Actualizar catálogo o metodología y consultar evaluación finalizada. | La revisión anterior conserva sus resultados y versiones. |
| CA-11 | Restaurar respaldo y ejecutar pruebas de seguridad. | Restauración correcta y controles de acceso comprobados; sin defectos críticos pendientes de resolución. |

El MVP se acepta cuando se superen los criterios anteriores, todos los requisitos de prioridad alta de v1.0 que correspondan al flujo obligatorio estén verificados y no existan defectos críticos abiertos. Las funciones de prioridad media se prueban si se incluyen en la entrega. La liberación estable requiere también validación metodológica con evaluadores humanos.

## 8. Trazabilidad y decisiones pendientes

Los RF-01 a RF-15 mantienen correspondencia directa con los quince requisitos de la definición inicial. RF-16 y RF-17 formalizan requisitos transversales ya propuestos. El mapa de pruebas debe vincular los IDs a historias de usuario y casos de prueba en documentos posteriores.

| Decisión | Propuesta de este borrador / estado |
|---|---|
| Alcance de v1.0 | Recomendaciones básicas e informe PDF obligatorios; riesgo y planes de mejora integrales en v2.0; Excel, radar e historial comparativo secundarios. Requiere aprobación. |
| Roles | Seis roles predefinidos; matriz preliminar. Definir si un auditor independiente debe aprobar el cierre. |
| Escala | Se conserva la nomenclatura de la definición base: 2 En desarrollo, 4 Gestionado, distinta de una propuesta anterior. Requiere validación. |
| Ponderación | Pesos iguales por pregunta; confirmar si se prefiere ponderar uniformemente subcategorías o funciones y cómo evitar sobrerrepresentación por número de preguntas. |
| Tiers oficiales | Diferenciados conceptualmente de la madurez; registro y evaluación específica de Tiers no incluidos en el MVP de este borrador; decidir versión. |
| Evidencias | Definir formatos, tamaños máximos, cuotas, plazo de retención, reglas por nivel y requisitos de revisión independiente. |
| Autenticación | Confirmar identidad local, proveedor OIDC o ambos; definir políticas de sesiones y MFA. |
| Operación | Confirmar usuarios concurrentes, volúmenes, infraestructura, RPO, RTO, método de medición y condiciones de disponibilidad. |
| Idiomas | Español e inglés; revisar disponibilidad de traducciones del catálogo y criterios. |
| Licencia | Formalizar licencia de código, atribución y exclusión de responsabilidad por separado, en LICENSE y NOTICE; este SRS no la establece. |

## 9. Referencias de partida

- Definición del proyecto MaP-Sec, documento de trabajo aportado por el usuario, secciones 1–8.
- NIST CSF 2.0: https://www.nist.gov/cyberframework
- NIST CSWP 29: https://doi.org/10.6028/NIST.CSWP.29

Este documento no certifica conformidad con una norma de ingeniería de requisitos. Las referencias oficiales deberán utilizarse para verificar el catálogo y los perfiles al diseñar la metodología y las pruebas.
