# MaP-Sec — Metodología de evaluación de madurez

| Campo | Valor |
|---|---|
| Modelo | MaP-Sec Maturity Assessment Model (MMAM) |
| Identificador | MAP-SEC-METH-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión y validación |
| Marco inicial | NIST CSF 2.0 |
| Ruta propuesta | `docs/03-assessment-methodology.md` |
| Dependencia | MAP-SEC-SRS-001, RF-04 a RF-08, RF-10 a RF-12, RF-14 a RF-16 |

## 1. Propósito y límites

MMAM es un índice propio de madurez de prácticas de ciberseguridad basado en los resultados del CSF Core, los perfiles organizacionales y evidencias. No es una escala oficial NIST, una certificación, un porcentaje de cumplimiento legal ni una medida de riesgo. Los Tiers oficiales se interpretan por separado. El modelo combina datos cuantitativos (puntuaciones) y cualitativos (evidencia, contexto y justificaciones). Los cálculos son deterministas, pero la asignación de puntuaciones requiere juicio humano calibrado.

## 2. Alcance y estructura

El catálogo inicial de NIST CSF 2.0 comprende seis funciones (GV, ID, PR, DE, RS, RC), 22 categorías y 106 subcategorías. Se propone una unidad puntuable principal por subcategoría. Las preguntas auxiliares sirven para verificar criterios y no añaden peso. En el MVP todas las unidades tienen peso 1; las funciones con más unidades tienen mayor contribución global. El catálogo oficial y las preguntas, traducciones, criterios y recomendaciones propias se mantienen separados y versionados. Debe verificarse la cobertura y correspondencia del instrumento con cada resultado oficial antes de liberarlo.

## 3. Escala acumulativa

| Nivel | Nombre | Criterio general | Evidencia esperada |
|---:|---|---|---|
| 0 | Inexistente | Ausencia de implementación sustentada por la evaluación | Entrevista y comprobación de ausencia en el alcance; justificación |
| 1 | Inicial | Actividad informal, reactiva o aislada | Observaciones, registros puntuales, demostraciones |
| 2 | En desarrollo | Práctica parcialmente implantada, con responsabilidades o procedimientos básicos | Registros de ejecución parcial, responsables y alcance |
| 3 | Definido | Práctica establecida, comunicada y operativa en el alcance definido | Procedimiento o equivalente, registros representativos de ejecución |
| 4 | Gestionado | Desempeño y eficacia supervisados, desviaciones gestionadas | Indicadores, revisiones, resultados de pruebas y correcciones |
| 5 | Optimizado | Mejora continua demostrada, adaptación a cambios y evaluación de eficacia | Historial de mejoras, resultados comparables, lecciones aprendidas |

Cada rúbrica específica define requisitos necesarios para los niveles 1 a 5, observaciones mínimas para confirmar 0, fuentes alternativas, alcance, período y criterios de muestreo. Se asigna el nivel más alto para el que se satisfacen todos los criterios necesarios de ese nivel y los inferiores. La automatización puede constituir evidencia, pero no es universalmente obligatoria. Un criterio de implementación parcial en nivel 2 no impide alcanzar niveles superiores si la implementación se amplía: los criterios se formulan como umbrales mínimos. Un documento por sí solo no demuestra funcionamiento. Una falta de información no demuestra inexistencia. No se asigna un cero por falta de evidencia. Si no hay base suficiente para una calificación defendible, la unidad queda pendiente; si se demuestra un nivel inferior, se registra ese nivel y se documenta la limitación.

## 4. Estados de unidades y evidencias

Cada unidad del alcance tiene un estado: pendiente (sin calificación definitiva), calificada (entero 0–5), no aplicable solicitada (pendiente), no aplicable aprobada (excluida). Las exclusiones requieren razón contextual y aprobación del evaluador; costo, falta de implementación o desconocimiento no justifican N/A. Una práctica fuera del alcance se registra separadamente, no se confunde con N/A. Debe conservarse la lista del alcance y las exclusiones, incluidos los cambios aprobados.

La calidad de evidencia se evalúa por pertinencia, procedencia/autenticidad, vigencia respecto del período, integridad, representatividad y suficiencia respecto de la rúbrica. Métodos: examen documental, entrevista, observación, demostración y prueba técnica autorizada; se admite evidencia alternativa equivalente. Se conservan autor, fecha, origen, vínculo, alcance, estado de revisión, observaciones y hash de archivos cuando corresponda. Estados de evidencia: presentada, en revisión, validada, rechazada. Validar un archivo no implica que todos los criterios de un nivel se satisfagan. Evidencia contradictoria se investiga y registra; si no permite sostener un nivel, se deja pendiente o se confirma únicamente el nivel respaldado.

Indicador separado de respaldo: V = 100 × unidades calificadas con evidencia revisada y aceptada suficiente / unidades calificadas. Denominador cero → sin datos. No se multiplica por madurez. En evaluaciones documentadas, todas las calificaciones definitivas deben tener sustento suficiente; si se permite autoevaluación declarativa, identificarla como modalidad provisional y distinguir lo declarado de lo verificado. El indicador V no reemplaza la revisión de representatividad. Una calificación 0 puede estar sustentada por evidencia de ausencia. El cierre exige resolver todas las pendientes, justificar exclusiones, documentar sustento y objetivos; se recomienda revisión por segundo evaluador para resultados de alto impacto.

## 5. Ficha de evaluación: ejemplo ID.AM-01

Resultado CSF: mantener inventarios de hardware administrado por la organización (paráfrasis). Pregunta MMAM-ID.AM-01-01: ¿En qué medida la organización mantiene y verifica el inventario de hardware bajo su gestión en el alcance definido?

| Nivel | Criterio mínimo incremental | Evidencias orientativas |
|---|---|---|
| 0 | Se confirma que no se mantiene inventario | Entrevistas y revisión de fuentes pertinentes |
| 1 | Hay registros aislados de hardware | Listados o registros informales |
| 2 | Existe inventario parcial y gestión básica de actualizaciones | Inventario, responsables, muestras |
| 3 | Inventario cubre el alcance definido, se actualiza mediante proceso establecido y se verifica con muestras | Inventario, reglas y registros de cambios |
| 4 | Se mide cobertura, exactitud y actualidad; se corrigen discrepancias | Métricas, conciliaciones, correcciones |
| 5 | Se demuestra mejora continua del proceso y su eficacia ante cambios | Tendencias, ajustes, resultados de revisiones |

Las pruebas se adaptan al contexto (IT, OT, IoT, móviles, etc., cuando correspondan). Ejemplo: inventario parcial y registros de actualización, sin revisión sistemática, justifican nivel 2 si se satisfacen los criterios anteriores. Objetivo 4; brecha 2. Recomendación inicial: cubrir el alcance y establecer actualización y verificación; después medir y corregir discrepancias. La rúbrica es ilustrativa, no es una rúbrica oficial de NIST.

## 6. Cálculos

Sea T el conjunto de unidades del alcance de una agrupación, N el número de N/A aprobadas, E el conjunto de unidades con calificación definitiva p_i entre 0 y 5 y w_i > 0 su peso. Para subcategoría, categoría, función o evaluación global:

- M = sum(p_i × w_i para i en E) / sum(w_i para i en E).
- M_pct = 100 × M / 5.
- Cobertura C = 100 × |E| / (|T| − N).
- MVP: w_i = 1. Se agrega directamente desde las unidades puntuables; no se promedian medias de funciones o categorías sin ponderar sus denominadores.
- Si E está vacío, M y M_pct son null (sin datos). Si |T|−N = 0, C es null, no 100 %. Los ceros válidos cuentan; pendientes y N/A aprobados no entran en M. Una exclusión solicitada pero no aprobada permanece en el denominador de cobertura.
- El redondeo a dos decimales es de presentación; no se redondean valores intermedios ni se clasifican a partir de valores redondeados. El motor debe conservar numerador, denominador, conjunto de unidades, versiones y valor con precisión suficiente.
- Cobertura inferior a 100 %: índice provisional. Cobertura completa no implica que la evaluación se encuentre finalizada ni validada. Una evaluación sin unidades aplicables no produce un diagnóstico numérico.
- Publicar junto al índice: cobertura, unidades incluidas, exclusiones, pendientes, respaldo de evidencia, distribución por nivel y lista de prácticas con nivel 0/1. Mostrar también cobertura de cada función. Un índice alto puede ocultar deficiencias individuales.

### 6.1 Interpretación de rangos propuesta

| Porcentaje sin redondear | Etiqueta |
|---|---|
| [0,20) | Muy bajo |
| [20,40) | Bajo |
| [40,60) | Intermedio |
| [60,80) | Avanzado |
| [80,100] | Alto |

Se propone sustituir «Crítico» y «Optimizado» de la clasificación inicial para evitar confundir madurez con severidad de riesgo o nivel 5. Se mantienen los umbrales originales. El rango Alto no significa que todas las prácticas sean de nivel 5. La escala es ordinal; su agregación aritmética supone intervalos iguales como convención operativa, no como propiedad empírica demostrada. Los rangos son convencionales y necesitan validación. El porcentaje normaliza el índice, no mide porcentaje de controles cumplidos ni probabilidad de seguridad.

### 6.2 Ejemplo

Cuatro unidades: 0, 4, pendiente, N/A aprobada. M = 2/5; M_pct = 40 %; C = 2/3 × 100 = 66.67 %. Provisional. Si las dos puntuaciones se sustentan mediante evidencia validada suficiente, V = 100 %, pero la cobertura permanece incompleta.

## 7. Perfiles y brechas

Definir alcance, período, misión, obligaciones, activos y servicios, contexto de amenazas, recursos y apetito de riesgo. El perfil actual contiene resultado observado, grado de logro (descripción y puntuación MMAM), evidencia y limitaciones; el perfil objetivo contiene resultados seleccionados, metas 0–5 por subcategoría aplicable, plazo, justificación y responsable/aprobador. La meta no es necesariamente 5. Los perfiles se versionan. Se pueden formular metas antes de evaluar para reducir sesgo; revisiones posteriores requieren justificación y aprobación.

Por subcategoría aplicable con calificación y objetivo: G_i = max(0, O_i − M_i). Si falta uno, brecha desconocida (null). No aplica: excluida. Si actual supera objetivo, brecha cero; se puede mostrar excedente separadamente. La brecha media = sum(G_i × w_i)/sum(w_i) únicamente sobre pares válidos, mostrando cobertura de pares y su alcance. No se resta simplemente la media actual de la media objetivo: excedentes no compensan déficits. Para comparación visual usar el mismo conjunto de pares y pesos. Reportar número de brechas positivas, desconocidas y exclusiones.

## 8. Priorización y recomendaciones

MVP: prioridad orientativa de brechas, no riesgo calculado. Evaluador asigna importancia contextual I de 1 (baja) a 3 (alta) con justificación basada en misión, activos y obligaciones. Propuesta de índice P_i = G_i × I_i, de 0 a 15. Sin G o I no hay prioridad calculada. G=0: sin brecha. Para P>0: baja si P<4; media si 4≤P<8; alta si 8≤P≤15. Si hay una obligación urgente, dependencia indispensable o exposición grave documentada, el evaluador puede elevar prioridad dejando razón, autor y fecha; no se altera la puntuación. Estos umbrales no han sido validados. Las recomendaciones se derivan del siguiente nivel no satisfecho, se vinculan al resultado y evidencia, y se revisan por humanos. Identificar dependencias y plazos acordados, no asignarlos por fórmula sin contexto.

Versión 2.0: análisis separado de escenarios de riesgo, probabilidad, impacto, tratamiento, riesgo residual y planes de acción. No se infiere riesgo crítico únicamente de una brecha. Las acciones pueden marcarse completadas sin alterar la evaluación cerrada; una reevaluación verifica su eficacia.

## 9. CSF Tiers

Partial (1), Risk Informed (2), Repeatable (3), Adaptive (4). Caracterizan rigor de gobernanza y gestión de riesgos. No se convierten desde M ni se promedian con MMAM. Evaluación independiente y cualitativa basada en NIST SP 1302, con contexto, descripciones de gobernanza/gestión, evidencias, justificación, discrepancias y Tier actual/objetivo si procede. No es obligatorio perseguir Tier 4. MVP: distinguir y documentar el concepto; módulo completo posterior sujeto a aprobación.

## 10. Procedimiento de evaluación

1. Preparar: aprobar alcance, período, responsables, catálogo, versión MMAM, modalidad y criterios de evidencia; definir exclusiones y metas preliminares.
2. Recopilar: solicitar información, entrevistar, observar, revisar documentos y realizar pruebas autorizadas, con criterios de muestreo documentados.
3. Calificar: aplicar rúbricas acumulativas, registrar justificaciones y estados de evidencia; distinguir ausencia confirmada de falta de datos.
4. Revisar: resolver inconsistencias y pendientes, aprobar exclusiones, revisar objetivos y, cuando corresponda, solicitar revisión independiente.
5. Analizar: calcular madurez, cobertura, respaldo, perfiles y brechas; elaborar recomendaciones contextualizadas.
6. Cerrar: comprobar integridad de los registros y aprobar informe; conservar revisión inmutable y versiones. Informes parciales se identifican como provisionales.
7. Mejorar y reevaluar: realizar acciones y generar nueva evaluación. Comparar unidades, alcance, pesos, rúbricas y período compatibles; informar diferencias de cobertura y evitar comparaciones globales engañosas.

## 11. Contrato del motor y pruebas de referencia

Entradas: identificador de unidad, agrupación, versión de catálogo/rúbrica/metodología, estado, puntuación, peso, objetivo, justificación y evidencia; valores enteros 0–5, pesos positivos. Rechazar duplicados en una revisión, puntuaciones incompatibles con estado, pesos inválidos y objetivos fuera del rango. No aceptar N/A sin aprobación y justificación. Salidas: numerador, denominador, índice, porcentaje, cobertura, distribución, brechas, pares comparables, respaldo, estados y versiones. Los permisos y validación de datos se aplican en servidor.

| Prueba | Entrada | Esperado |
|---|---|---|
| MM-T01 | 2, 3, 4 | M=3, 60 %, C=100 % |
| MM-T02 | 0, 4, pendiente, N/A aprobada | M=2, 40 %, C=66.67 % |
| MM-T03 | Todas pendientes | M=null, C=0 % |
| MM-T04 | Todas N/A aprobadas | M=null, C=null |
| MM-T05 | 0 y N/A solicitada | M=0, C=50 % |
| MM-T06 | Puntuación −1, 6 o duplicado | Rechazar |
| MM-T07 | Actual 2, objetivo 4 | G=2 |
| MM-T08 | Actual 5, objetivo 4 | G=0 |
| MM-T09 | Actual pendiente, objetivo 4 | G=null |
| MM-T10 | Pares (5,2) y (1,4) | G medio=1.5, no 0 |
| MM-T11 | Grupo A: 5; grupo B: 0,0,0 | M global=1.25, no 2.5 |
| MM-T12 | Nuevo catálogo/metodología | Revisión cerrada sin cambios |
| MM-T13 | M=3.9999 | M_pct=79.998; Avanzado aun si visualmente se redondea a 80.00 % |

## 12. Validación metodológica

Propuesta de protocolo, no resultados ejecutados: (a) revisión de correspondencia de 106 unidades y rúbricas con el CSF Core; (b) panel inicial de 3–5 expertos para valorar pertinencia, claridad, suficiencia y coherencia de cada criterio y revisar desacuerdos; (c) pilotaje en 3–5 organizaciones voluntarias de contextos distintos, con datos protegidos; (d) dos evaluadores independientes aplican las mismas rúbricas a un subconjunto común de casos de todos los niveles; calcular acuerdo exacto y kappa ponderado para pares de evaluadores, informando distribución, tamaño muestral e incertidumbre; objetivo exploratorio kappa ≥0.70, sin presentarlo como prueba de validez; (e) análisis de sensibilidad comparando pesos iguales por unidad y por función, objetivos y exclusiones; (f) pruebas automatizadas del motor, revisión de interpretabilidad por usuarios, revisión de resultados atípicos y ajuste de rúbricas; (g) congelar versión aprobada, publicar limitaciones y repetir validación tras cambios sustanciales. La muestra piloto no acredita representatividad poblacional ni validez externa. No se presupone que las seis funciones midan una única variable latente; no usar alfa de Cronbach global como prueba suficiente de validez.

## 13. Decisiones pendientes y limitaciones

Aprobar la regla acumulativa, una unidad puntuable por subcategoría, etiquetas revisadas, calidad de respaldo, umbrales de prioridad, criterios de cierre, política de revisión independiente y estrategia de validación. Mantener consistencia con RN-01 a RN-16 del SRS; las etiquetas revisadas y el indicador de respaldo requieren formalizar cambios. Falta redactar y validar las 106 rúbricas específicas, el catálogo de evidencias, las reglas de recomendación y la futura metodología de riesgo/Tiers. No se ha validado ni implementado el motor. Este documento no implica aval NIST.

## 14. Referencias

- NIST CSF 2.0: https://www.nist.gov/cyberframework
- NIST CSWP 29: https://doi.org/10.6028/NIST.CSWP.29
- NIST SP 1301, perfiles: https://csrc.nist.gov/pubs/sp/1301/final
- NIST SP 1302, Tiers: https://csrc.nist.gov/pubs/sp/1302/final
- CSF 2.0 Reference Tool: https://csrc.nist.gov/projects/cybersecurity-framework/filters
- Definición del proyecto MaP-Sec y SRS MAP-SEC-SRS-001, borradores de trabajo.
