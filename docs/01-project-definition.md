# MaP-Sec -Maturity Assessment Platform for Security
# Proyecto: Plataforma de Evaluación de Madurez de Ciberseguridad basada en NIST CSF 2.0
## 1. Visión y alcance del proyecto
### 1.1 Visión
Desarrollar una plataforma web que permita evaluar, medir y visualizar el nivel de madurez de ciberseguridad de una organización, utilizando como marco de referencia el NIST Cybersecurity Framework (CSF) 2.0.

La herramienta permitirá identificar brechas de seguridad, analizar riesgos, generar recomendaciones y establecer planes de mejora continua, proporcionando información objetiva para apoyar la toma de decisiones estratégicas y técnicas.

### 1.2 Problema que se busca resolver
Muchas organizaciones no cuentan con un mecanismo estructurado para conocer su nivel de madurez en ciberseguridad. Esto provoca dificultades para:

- Identificar debilidades en sus controles de seguridad.    
- Evaluar la efectividad de sus procesos de ciberseguridad.    
- Priorizar inversiones en seguridad de la información.    
- Medir el avance de sus iniciativas de seguridad.    
- Alinear sus prácticas con estándares internacionales.    

### 1.3 Público objetivo
La plataforma estará dirigida a:
- Pequeñas y medianas empresas (PYMES).    
- Instituciones gubernamentales.    
- Instituciones financieras.    
- Empresas del sector tecnológico.    
- Consultores y auditores de ciberseguridad.    
- Responsables de seguridad de la información (CISO).    

### 1.4 Alcance funcional
La evaluación se organizará según las seis funciones del NIST CSF 2.0:

## NIST Cybersecurity Framework 2.0
# 01
Govern

Gobernar: estrategia, políticas, supervisión y gestión del riesgo.

# 02
Identify

Identificar: activos, amenazas, vulnerabilidades y riesgos.

# 03
Protect

Proteger: controles de acceso, protección de datos y capacitación.

# 04
Detect

Detectar: monitoreo, alertas y análisis de eventos.

# 05
Respond

Responder: gestión de incidentes y comunicación.

# 06
Recover

Recuperar: continuidad del negocio y recuperación tecnológica.

Las seis funciones representan la estructura principal del framework NIST CSF 2.0.

### 1.5 Resultados esperados
La plataforma deberá generar:

- Nivel general de madurez de ciberseguridad.    
- Nivel de cumplimiento por cada función.    
- Identificación de brechas.    
- Matriz de riesgos.    
- Recomendaciones priorizadas.    
- Dashboard ejecutivo.    
- Gráfico radar de madurez.    
- Plan de mejora con responsables y fechas.    

## 2. Metodología de evaluación
### 2.1 Marco de referencia
Se utilizará el NIST Cybersecurity Framework 2.0 como marco principal de evaluación.

La metodología se basará en tres elementos:

1. CSF Core: categorías y subcategorías que describen resultados de ciberseguridad.    
2. Organizational Profiles: perfiles actual y objetivo de la organización.    
3. Tiers: niveles que describen el rigor de las prácticas de gestión del riesgo.    

Es importante diferenciar los niveles de madurez definidos por la herramienta de los cuatro Tiers oficiales del NIST. Se pueden utilizar ambos, pero no deben presentarse como equivalentes.

### 2.2 Modelo de puntuación
Propongo utilizar una escala de cinco niveles para medir la implementación de cada práctica.

|Nivel|Clasificación|Descripción|
|---|---|---|
|0|Inexistente|No existe evidencia de implementación.|
|1|Inicial|Actividades informales y reactivas.|
|2|En desarrollo|Procesos parcialmente implementados.|
|3|Definido|Procesos documentados y establecidos.|
|4|Gestionado|Procesos medidos y supervisados.|
|5|Optimizado|Mejora continua y automatización.|

Esta escala será un modelo propio de la plataforma, no una escala oficial del NIST.

### 2.3 Cuestionario de evaluación
Cada categoría y subcategoría del NIST tendrá preguntas específicas.

Ejemplo:

Ejemplo de evaluación

Govern

Pregunta: ¿La organización cuenta con políticas de ciberseguridad formalmente documentadas y aprobadas por la dirección?

0 - Inexistente

1 - Inicial

2 2 - En desarrollo

3 - Definido

4 - Gestionado

5 - Optimizado

Evidencia / justificación

Existe una política documentada, pero su revisión no es periódica.

Respuesta de ejemplo: nivel 2/5

Prototipo de interacción para el cuestionario.

Cada pregunta deberá incluir:

- Identificador de la categoría NIST.    
- Descripción de la práctica evaluada.    
- Respuesta seleccionada.    
- Evidencia documental.    
- Observaciones del evaluador.    
- Fecha de evaluación.    
- Responsable de la respuesta.    

### 2.4 Cálculo del nivel de madurez
Se propone utilizar un promedio ponderado.

La fórmula general será:

M=∑i=1n(Pi×Wi)∑i=1nWiM=\frac{\sum_{i=1}^{n}(P_i\times W_i)} {\sum_{i=1}^{n}W_i}

Donde:

- MM: nivel de madurez.    
- PiP_i: puntuación de cada pregunta.    
- WiW_i: peso asignado a cada pregunta.    
- nn: total de preguntas evaluadas.    

Inicialmente, se recomienda utilizar pesos iguales y permitir ponderaciones configurables en versiones posteriores.

El resultado se podrá representar mediante porcentajes:

M%=M5×100M_{\%}=\frac{M}{5}\times100

Ejemplo de clasificación interna:

|Resultado|Clasificación|
|---|---|
|0–19 %|Crítico|
|20–39 %|Bajo|
|40–59 %|Intermedio|
|60–79 %|Avanzado|
|80–100 %|Optimizado|

Consideración metodológica: las preguntas sin respuesta no deben contabilizarse automáticamente como cero. Deben identificarse como pendientes o no evaluadas para evitar distorsionar los resultados.

### 2.5 Identificación de brechas y riesgos
La plataforma comparará:

- Nivel actual de madurez.    
- Nivel objetivo deseado.    
- Evidencias disponibles.    
- Importancia de cada práctica.    
- Riesgo asociado a la brecha.    

Ejemplo:

|Área|Actual|Objetivo|Brecha|
|---|---|---|---|
|Gobernanza|2|4|2|
|Identificación|3|4|1|
|Protección|2|5|3|
|Detección|1|4|3|
|Respuesta|2|4|2|
|Recuperación|3|5|2|

La plataforma podrá priorizar las brechas considerando impacto, probabilidad, criticidad del activo y exposición al riesgo.

## 3. Modelo de datos
### 3.1 Objetivo
Diseñar una estructura de base de datos que permita almacenar información de organizaciones, usuarios, evaluaciones, preguntas, evidencias, resultados y planes de mejora.

Se recomienda utilizar PostgreSQL por su robustez, integridad relacional y capacidad para manejar información estructurada.

### 3.2 Entidades principales
El modelo estará compuesto por las siguientes entidades:

|Entidad|Descripción|
|---|---|
|Organizations|Organizaciones evaluadas.|
|Users|Usuarios de la plataforma.|
|Roles|Administradores, evaluadores y responsables.|
|Frameworks|Marcos de referencia, como NIST CSF 2.0.|
|Functions|Las seis funciones del framework.|
|Categories|Categorías del NIST.|
|Subcategories|Resultados específicos del CSF.|
|Questions|Preguntas de evaluación.|
|Assessments|Evaluaciones realizadas.|
|Responses|Respuestas a las preguntas.|
|Evidence|Documentos y evidencias.|
|Risks|Riesgos identificados.|
|Recommendations|Recomendaciones generadas.|
|ImprovementPlans|Planes de mejora.|
|ImprovementTasks|Actividades y responsables.|

### 3.3 Modelo entidad-relación
mermaid

```
erDiagram
    ORGANIZATIONS ||--o{ USERS : tiene
    ORGANIZATIONS ||--o{ ASSESSMENTS : realiza
    USERS ||--o{ ASSESSMENTS : ejecuta
    FRAMEWORKS ||--o{ FUNCTIONS : contiene
    FUNCTIONS ||--o{ CATEGORIES : agrupa
    CATEGORIES ||--o{ SUBCATEGORIES : contiene
    SUBCATEGORIES ||--o{ QUESTIONS : evalua
    ASSESSMENTS ||--o{ RESPONSES : contiene
    QUESTIONS ||--o{ RESPONSES : responde
    RESPONSES ||--o{ EVIDENCE : documenta
    ASSESSMENTS ||--o{ RISKS : identifica
    RISKS ||--o{ RECOMMENDATIONS : genera
    ASSESSMENTS ||--o{ IMPROVEMENT_PLANS : produce
    IMPROVEMENT_PLANS ||--o{ IMPROVEMENT_TASKS : incluye
    USERS ||--o{ IMPROVEMENT_TASKS : responsable
```

### 3.4 Ejemplo de estructura de tablas
Tabla: Assessments

|Campo|Tipo|Descripción|
|---|---|---|
|id|UUID|Identificador|
|organization_id|UUID|Organización|
|evaluator_id|UUID|Evaluador|
|assessment_name|VARCHAR|Nombre|
|start_date|DATE|Fecha inicial|
|end_date|DATE|Fecha final|
|status|VARCHAR|Estado|
|overall_score|DECIMAL|Resultado global|

Tabla: Responses

|Campo|Tipo|Descripción|
|---|---|---|
|id|UUID|Identificador|
|assessment_id|UUID|Evaluación|
|question_id|UUID|Pregunta|
|score|INTEGER|Puntuación 0–5|
|comments|TEXT|Observaciones|
|evaluated_at|TIMESTAMP|Fecha|

Tabla: Evidence

|Campo|Tipo|Descripción|
|---|---|---|
|id|UUID|Identificador|
|response_id|UUID|Respuesta relacionada|
|file_name|VARCHAR|Nombre del archivo|
|file_path|TEXT|Ubicación segura|
|uploaded_by|UUID|Usuario|
|uploaded_at|TIMESTAMP|Fecha de carga|

### 3.5 Consideraciones importantes
- Mantener un historial de las evaluaciones.    
- Registrar cambios en las respuestas.
- Almacenar evidencias con acceso restringido.    
- Implementar trazabilidad de acciones.    
- Separar los datos de diferentes organizaciones.    
- Versionar el catálogo NIST para conservar la consistencia histórica de las evaluaciones.    

## 4. Requerimientos funcionales y no funcionales
### 4.1 Requerimientos funcionales
Son las funcionalidades que deberá ofrecer la plataforma.

|ID|Requerimiento|Prioridad|
|---|---|---|
|RF01|Registrar organizaciones.|Alta|
|RF02|Gestionar usuarios y roles.|Alta|
|RF03|Crear evaluaciones de ciberseguridad.|Alta|
|RF04|Mostrar cuestionarios por función NIST.|Alta|
|RF05|Registrar respuestas y puntuaciones.|Alta|
|RF06|Adjuntar evidencias documentales.|Alta|
|RF07|Calcular niveles de madurez.|Alta|
|RF08|Identificar brechas.|Alta|
|RF09|Generar análisis de riesgos.|Alta|
|RF10|Crear recomendaciones.|Alta|
|RF11|Mostrar dashboard ejecutivo.|Alta|
|RF12|Generar gráfico radar.|Media|
|RF13|Crear planes de mejora.|Alta|
|RF14|Exportar informes PDF y Excel.|Media|
|RF15|Comparar evaluaciones históricas.|Media|

### 4.2 Requerimientos no funcionales

|Categoría|Requerimiento|
|---|---|
|Seguridad|Autenticación segura y control de acceso por roles.|
|Confidencialidad|Aislamiento de información entre organizaciones.|
|Disponibilidad|Disponibilidad objetivo de 99.5 %.|
|Rendimiento|Respuestas habituales inferiores a 3 segundos.|
|Escalabilidad|Soportar múltiples organizaciones y evaluaciones.|
|Usabilidad|Interfaz intuitiva y adaptable a dispositivos móviles.|
|Auditoría|Registro de acciones y modificaciones.|
|Integridad|Validación de datos y consistencia relacional.|
|Mantenibilidad|Arquitectura modular y documentación técnica.|
|Respaldo|Copias de seguridad y procedimientos de restauración.|

### 4.3 Seguridad de la propia plataforma
Como la herramienta almacenará información sensible sobre la postura de seguridad de las organizaciones, deberá contemplar:

- Autenticación multifactor (MFA).    
- Cifrado de comunicaciones mediante TLS.    
- Cifrado de información sensible almacenada.    
- Control de acceso basado en roles (RBAC).    
- Gestión segura de sesiones.    
- Protección contra ataques web comunes, considerando OWASP Top 10.    
- Registro de auditoría.    
- Políticas de retención y eliminación de evidencias.    

## 5. Arquitectura y MVP
### 5.1 Arquitectura propuesta
Para la primera versión se recomienda una arquitectura web de tres capas, modular y sencilla de mantener.

## Arquitectura lógica
Capa de presentación

Frontend: React / Next.js

Dashboard · Formularios · Gráficos · Reportes

Capa de aplicación

Backend: Python / FastAPI

Autenticación · Evaluaciones · Cálculos · Riesgos · Recomendaciones

Base de datos

PostgreSQL

Almacenamiento

Evidencias y documentos

### 5.2 Tecnologías recomendadas

|Componente|Tecnología|
|---|---|
|Frontend|React / Next.js|
|Backend|Python / FastAPI|
|Base de datos|PostgreSQL|
|ORM|SQLAlchemy|
|Gráficos|Apache ECharts / Recharts|
|Autenticación|OAuth 2.0 / OpenID Connect|
|Almacenamiento|Amazon S3 o MinIO|
|Contenedores|Docker|
|Control de versiones|Git / GitHub|
|Reportes|PDF y Excel|

### 5.3 Módulos principales del MVP
El MVP (Producto Mínimo Viable) deberá enfocarse en demostrar que es posible realizar una evaluación completa y obtener resultados útiles.

## Dashboard de ejemplo
ORGANIZACIÓN DEMOSTRATIVA

Evaluación completada

Nivel general

# 58%
Madurez intermedia

Brechas identificadas

# 18
Ejemplo ilustrativo

Riesgos altos

# 5
Ejemplo ilustrativo

Recomendaciones

# 12
Ejemplo ilustrativo

Madurez por función

Gráfico

Datos simulados para visualizar el dashboard del MVP.

Ampliar gráfico

||Madurez|
|---|---|
|Govern|65%|
|Identify|70%|
|Protect|55%|
|Detect|35%|
|Respond|60%|
|Recover|65%|

Brechas prioritarias

- Detect: mejorar monitoreo y detección de eventos.    
- Protect: fortalecer los controles de acceso.    
- Respond: formalizar los procedimientos de respuesta.    

### 5.4 Gráfico radar
El gráfico radar permitirá comparar visualmente el nivel de madurez de las seis funciones.

Comparación de madurez actual y objetivo

Valores ilustrativos en una escala de 0 a 5.

Ampliar gráfico

||Actual|Objetivo|
|---|---|---|
|Govern|3|4|
|Identify|3|4|
|Protect|2|5|
|Detect|2|4|
|Respond|3|4|
|Recover|3|5|


Nota: el gráfico anterior es una comparación preliminar; en el desarrollo se utilizará una visualización radar de seis ejes.

### 5.5 Plan de implementación del MVP
Se propone desarrollar la primera versión en ocho semanas.

| Fase | Actividad                             | Duración  |
| ---- | ------------------------------------- | --------- |
| 1    | Análisis y diseño funcional           | 1 semana  |
| 2    | Diseño de base de datos               | 1 semana  |
| 3    | Desarrollo de backend y autenticación | 2 semanas |
| 4    | Desarrollo del cuestionario NIST      | 1 semana  |
| 5    | Motor de evaluación y puntuación      | 1 semana  |
| 6    | Dashboard y visualizaciones           | 1 semana  |
| 7    | Pruebas, ajustes y despliegue         | 1 semana  |

### 5.6 Alcance mínimo de la primera versión
El MVP deberá permitir:
1. Registrar una organización.
2. Crear usuarios y asignar roles.
3. Seleccionar las seis funciones del NIST CSF 2.0.    
4. Responder cuestionarios de evaluación.    
5. Registrar evidencias.    
6. Calcular el nivel de madurez.    
7. Identificar brechas.    
8. Generar recomendaciones básicas.    
9. Visualizar resultados en un dashboard.    
10. Exportar un informe de evaluación.    

Las funcionalidades de inteligencia artificial, análisis predictivo, integración con herramientas SIEM, escaneo de vulnerabilidades y automatización avanzada pueden incorporarse en futuras versiones.

## 6. Roadmap de evolución del producto
Aunque el MVP debe ser sencillo, es conveniente diseñar la arquitectura para soportar futuras capacidades.

1. Versión 1.0 — Evaluación de madurez
    
    Cuestionarios, puntuación, evidencias, brechas y dashboard.
    
    MVP
    
2. Versión 2.0 — Gestión de riesgos
    
    Matriz de riesgos, priorización, recomendaciones y seguimiento de planes de acción.
    
3. Versión 3.0 — Inteligencia artificial
    
    Análisis de evidencias, asistencia para identificar brechas y generación de recomendaciones contextualizadas, sujetas a validación humana.
    
4. Versión 4.0 — Integraciones empresariales
    
    Integración con SIEM, GRC, herramientas de gestión de activos y plataformas de gestión de incidentes.
    

## 7. Indicadores clave de éxito del proyecto
Para evaluar el éxito de la plataforma, propongo utilizar los siguientes indicadores:

|Indicador|Objetivo inicial|
|---|---|
|Funciones NIST cubiertas|6 de 6|
|Evaluaciones completadas correctamente|100 %|
|Trazabilidad de respuestas|100 %|
|Evidencias vinculadas a respuestas|Medible|
|Tiempo de generación de informe|Menos de 30 segundos|
|Disponibilidad objetivo|99.5 %|
|Usuarios que completan una evaluación sin asistencia técnica|Medible|

## 8. Referencias técnicas oficiales
La plataforma debe utilizar como fuente principal la documentación oficial del NIST:

- NIST Cybersecurity Framework 2.0 — [Sitio oficial del NIST CSF](https://www.nist.gov/cyberframework?utm_source=chatgpt.com).
- [NIST CSWP 29: Cybersecurity Framework 2.0](https://doi.org/10.6028/NIST.CSWP.29?utm_source=chatgpt.com).
- [Recursos y herramientas del NIST CSF 2.0](https://www.nist.gov/cyberframework/resources?utm_source=chatgpt.com).    
- [Material de aprendizaje del framework](https://www.nist.gov/cyberframework/online-learning?utm_source=chatgpt.com).    

## 9. Conclusión y propuesta de valor
El proyecto consiste en desarrollar una plataforma que transforme el NIST CSF 2.0 en una herramienta práctica de evaluación y gestión de ciberseguridad.

Su principal valor será convertir los resultados de una evaluación técnica en información útil para la dirección de una organización.

La solución no se limitará a mostrar porcentajes de cumplimiento, sino que permitirá responder cinco preguntas fundamentales:

1. ¿Cuál es nuestro nivel actual de madurez en ciberseguridad?    
2. ¿En qué áreas tenemos mayores debilidades?    
3. ¿Cuáles son nuestros riesgos más importantes?    
4. ¿Qué acciones debemos implementar primero?
5. ¿Cómo podemos medir nuestra evolución a lo largo del tiempo?    
