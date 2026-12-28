# 10 — MaP-Sec: Estrategia de pruebas y aseguramiento de calidad

| Atributo | Valor |
|---|---|
| ID | MAP-SEC-STP-001 |
| Versión | 0.1.0 |
| Fecha | 2026-12-22 |
| Estado | Propuesta para revisión |
| Producto | MaP-Sec 1.0.0 |
| Ruta | `docs/10-testing-strategy.md` |
| Anexos | `docs/testing/10-test-catalog.json`, `tests/fixtures/mmam-golden-vectors.json` |
| Referencias internas | 01–09; 03.1-assessment-instrument |

## 1. Objetivos y alcance

Verificar software, seguridad y validez metodológica por separado. Alcance v1: 40 US (36 Must, 4 Should), 36 UC, 97 operaciones HTTP propuestas, 47 tablas previstas y 26 controles SEC; 106 unidades MMAM. Riesgos, planes de mejora, IA e integraciones avanzadas fuera de v1. UCS-T21 verifica que GPI no se presenta como riesgo en v1; UCS-T22 queda diferido a v2. Los Should se prueban si se incluyen; una exclusión requiere decisión explícita de alcance y documentación. No declarar cumplimiento NIST, ASVS ni WCAG sin evidencia verificable. No usar datos reales en CI.

## 2. Estrategia y niveles

Pruebas basadas en riesgo, automatización desde primera iteración, revisión humana independiente en operaciones críticas. Pirámide orientativa unit/component 60%, integración 25%, contrato 10%, E2E 5%, no cuotas. Unitarias para dominio puro MMAM, estados, permisos y validaciones; property-based con Hypothesis para invariantes; integración con PostgreSQL real (no SQLite como sustituto RLS), Keycloak real en flujos de identidad, worker/ClamAV/storage real en rutas críticas. Mocks para fallos controlados y tests rápidos, no como única evidencia de autenticación, RLS o escaneo. Contratos OpenAPI 3.1.1: validar documento y referencias, comparar API generada con contrato aprobado y detectar breaking changes; validar request/response, errores RFC 9457, headers, seguridad y códigos por operación. Schemathesis candidato para generación de casos con sesión/CSRF válidos en entorno aislado; no reemplaza matriz de permisos. Frontend Vitest/React Testing Library, E2E Playwright con contextos separados y selectores por rol/label. Rendimiento k6, accesibilidad axe-core + revisión manual, seguridad SAST/SCA/DAST y revisión de lógica. Versiones se fijan en 0.1.0.

## 3. Entornos y datos

| Entorno | Uso | Datos |
|---|---|---|
| Local | unitarias, componentes, integración opt-in | fixtures sintéticas |
| CI efímero | PR, contratos, DB real, E2E esenciales | seed reproducible, volúmenes por job |
| Staging aislado | flujo completo, seguridad, carga, recuperación | datos sintéticos representativos; sin conexión a producción |
| Piloto autorizado | validación humana de instrumento | mínimo necesario, consentimiento/acuerdo, acceso y retención definidos |
| Producción | smoke no destructivo y monitoreo | datos reales protegidos; no DAST/carga destructiva |

Usar migraciones Alembic con cuenta de migración separada, crear datos con cuenta de fixture limitada; pruebas con rol runtime sin BYPASSRLS/owner. Fixtures: dos tenants A/B, cuentas de cada rol SA/OA/EV/CO/AU/EX, usuario con doble membresía, usuario revocado, unidades asignadas/no asignadas, 106 unidades por evaluación representativa, estados completos, evidencias sintéticas válidas y bloqueadas, catálogo publicado y borrador, reportes y snapshots. Fecha/semillas fijas para dominio; usar reloj inyectable, no sleeps arbitrarios. Cada prueba independiente; DB/almacenamiento efímero por worker o limpieza verificada; concurrencia con conexiones/transacciones independientes y barrera. No guardar cookies/tokens ni adjuntos sensibles en trazas CI. EICAR solo fixture estándar en entorno autorizado, no malware real.

## 4. MMAM: oráculo y verificación

Sea S conjunto de unidades SCORED dentro de alcance, T total dentro de alcance, NA aprobadas, B unidades calificadas con suficiencia vigente y P pares con score actual y objetivo válidos. En v1 peso 1 por unidad. MMI=sum(score)/|S|; MMP=20×MMI; ACI=100×|S|/(T−NA); EVI=100×|B|/|S|; G_i=max(0,target−score); MGI=mean(G_i sobre P); GPI=G_i×importancia (1–3); MEI=diferencia de MMI sobre población compatible. Si denominador cero, NULL. No tratar UNKNOWN/PENDING como 0; NA_REQUESTED permanece en denominador; fuera de alcance excluido. No inferir Tier ni riesgo desde score/GPI. Clasificación sobre valor exacto (MMI [0,1),[1,2),[2,3),[3,4),[4,5]). Conservar sumas y denominadores; usar Decimal o racional exacto para referencia, redondear solo presentación. Regla de empate de redondeo pendiente de aprobación. GPI sin importancia con brecha positiva es null, caso brecha cero sin importancia pendiente. MM-T13 3.9999 es vector directo del clasificador, no una media realizable con 106 unidades de peso 1. Añadir límite alcanzable: 423/106 = 3.990566... avanzado, 424/106=4 alto. Verificar invariantes: permutación, partición con agregación por conteos, rango, monotonicidad ante aumento de score con población fija, objetivo incrementado no reduce brecha, excluir pendientes solo cambia cobertura, duplicar evidencia no cambia madurez. Validar criterios acumulativos, no conceder nivel superior sin inferiores; cero requiere ausencia confirmada. Los vectores adjuntos son datos sintéticos esperados independientes del futuro motor, no código de producción. No reutilizar implementación como oráculo.

Ejemplo: 0,4,PENDING,NA_APPROVED; solo 4 respaldado. MMI=2, MMP=40%, ACI=200/3% (66.67%), EVI=50%. Si ambos scores tienen objetivos 3 y 4, brechas 3 y 0, MGI=1.5; importancia 3 de primera unidad da GPI=9 (alta). Repetir cálculo en motor, API, DB y PDF/XLSX para detectar discrepancias.

## 5. Integración y seguridad

Probar todas las operaciones tenant con matriz actor/rol/membresía/asignación/estado/propiedad, lectura/escritura/listado/exportación/descarga. Verificar ausencia de efecto y datos ajenos (también conteos, cursores, caché, errores). RLS con rol real, transacción y pool; FK compuestas, uniqueness, snapshots, atomicidad, rollback y auditoría obligatoria. Revisar privilegios de SA/OA, CO no califica, EX resumen. Validar MFA, OIDC, cookie, revocación y CSRF. Probar todas las transiciones válidas e inválidas, versionado 400/409 y clave idempotente, reintentos, caída entre escritura de archivo/DB, worker vencido, cancelación y reconciliación. Pruebas de seguridad solo contra instancias propias/autorizadas, con alcance escrito y límites; revisión independiente de controles críticos. No ejecutar DAST sobre producción. Mapear cada requisito ASVS aplicable por ID oficial versionado, prueba/evidencia/resultado/revisor/motivo de N/A. Los 24 SEC-T son familias, no matriz ASVS completa. Bloquear hallazgo crítico/alto explotable y fallos de aislamiento, autenticación, integridad o archivos; no aceptar excepción para esos controles. SAST/SCA/secret scan, imagen y SBOM antes de release.

## 6. E2E y calidad de interfaz

Cinco flujos QA-T07 a QA-T11 cubren identidad, catálogo, colaboración, análisis/cierre e informes. Descomponer cada uno en pruebas independientes por AC, no una sola prueba gigante. Incluir cambio entre pestañas A/B, revocación durante job, retroceso del navegador, cierre concurrente, descarga autorizada y vista provisional. Chromium en PR, Firefox/WebKit en nightly/release, móvil representativo y escritorio. Testear idioma ES/EN, formatos locales, navegación por teclado, foco visible, etiquetas, contraste, lector de pantalla, zoom y alternativas tabulares a gráficos. WCAG 2.2 AA objetivo propuesto; análisis automático no basta, revisión humana de criterios aplicables. No probar cuentas reales ni guardar storageState fuera de entorno efímero.

## 7. Rendimiento y recuperación

Objetivos SAD: 20 usuarios concurrentes, 10 organizaciones, 100 evaluaciones, p95 de solicitudes habituales <3 s, generación PDF <30 s incluida cola, disponibilidad mensual 99.5%, RPO ≤24h, RTO ≤4h. Perfil nominal propuesto: 10 tenants × 10 evaluaciones ×106 unidades (10 600 unidades); 20 VU autenticados distribuidos, 5 min warmup, 30 min estable, 5 min cooldown; mezcla de solicitudes normales 60% lectura, 30% guardados válidos y 10% analítica; tiempos de espera realistas 1–3 s y no confundir VU con RPS. PDF en escenario paralelo 2 solicitudes por minuto en tenants distintos, verificar al menos 50 trabajos aceptados, medir desde 202 hasta READY, incluir espera de cola, reportar fallos y percentiles (p95 <30 s como criterio propuesto, registrar máximo; confirmar si requisito exige todos). Carga de archivos de 1,5,25 MiB en escenario separado dentro de cuotas. Documentar CPU/RAM/disco/red, versiones, datos y configuración; repetir 3 veces y comparar, medir p50/p95/p99 por tipo de operación, throughput, tasa de errores inesperados <1%, CPU/RAM/DB/cola/disco. No mezclar rechazos deliberados con fallos inesperados ni ocultar timeouts; bajo carga nominal no se esperan 429 por usuario legítimo. Estrés escalonado 20→40→60 VU en staging con límites de parada, y soak 2h a 20 VU; objetivo detectar saturación y retorno estable, no prometer 60 VU. Detener ante pérdida de datos/fuga/disco crítico. Disponibilidad 99.5% se observa durante ventana mensual (30 días: 216 min presupuesto), no se prueba con 30 minutos de carga. Un RTO 4h puede exceder ese presupuesto.

Recuperación: respaldos coordinados DB MaP-Sec + DB/config IdP + storage + manifiesto y claves separadas; simular pérdida del host en laboratorio, recuperar entorno aislado, invalidar sesiones, reconciliar jobs, verificar hashes/snapshots/tenant, reaplicar holds y purgas. RPO=instante de incidente menos último punto consistente recuperado; RTO=desde interrupción hasta servicio validado y disponible. Medir ambos; no considerar restore correcto solo porque arranca PostgreSQL. Prueba trimestral propuesta y previa a release estable. Probar migración desde release anterior y plan de reversión seguro; no prometer downgrade destructivo.

## 8. Validación científica y metodológica

Separada de software QA. EN-004: catálogo 6 funciones, 22 categorías, 106 subcategorías; exactamente una rúbrica puntuable por subcategoría, preguntas auxiliares sin peso adicional; comparar códigos/textos oficiales, traducciones y referencias. EN-010: juicio de 3–5 especialistas (propuesta exploratoria), rúbricas evaluadas independientemente por claridad, pertinencia, coherencia acumulativa y evidencia; registrar observaciones, adjudicar cambios y versionar. Pilotear 3–5 organizaciones voluntarias de contextos distintos, no muestra representativa. Dos evaluadores independientes puntúan mismos casos/evidencias sin conocer calificaciones ajenas, registrar N/A y pendiente por separado; analizar concordancia de aplicabilidad aparte. Para pares ordinales válidos, kappa ponderado de Cohen con pesos lineales propuestos (preespecificar); reportar n de pares, acuerdo exacto, acuerdo ±1, matriz de desacuerdo, kappa e IC95%, por función si tamaño permite; considerar dependencia por organización en el IC (bootstrap por cluster si tamaño suficiente, con pocos clusters interpretar cautelosamente). Meta exploratoria ≥0.70, no certificación. Si kappa no definido (distribución degenerada) reportar N/D, no 1. Revisar discrepancias sin modificar registros independientes; si ajustan rúbricas, repetir en conjunto independiente. Analizar sensibilidad a exclusiones y pesos alternativos solo en estudio, no cambiar peso oficial v1. Justificar uso de media de escala ordinal; evaluar utilidad y comprensibilidad de resultados y limitaciones. Antes de uso profesional, revisión/aprobación del protocolo, consentimiento, protección de datos y evidencia; si piloto pendiente, distribuir solo como versión experimental etiquetada.

## 9. Catálogo consolidado de pruebas

103 escenarios heredados y 20 adicionales (123 identificadores, 122 candidatos v1 incluyendo Should, 1 diferido); no equivalen a 123 tests ejecutables: cada familia puede expandirse y varios IDs compartir implementación. Los títulos heredados se mantienen sustancialmente y las expectativas de DB/API/SEC se concretan a partir de las reglas conocidas. Toda fila está NOT_RUN salvo diferida.

| ID | Escenario | Resultado esperado | Nivel | Alcance |
|---|---|---|---|---|
| MM-T01 | Puntuaciones 2,3,4 | MMI=3; MMP=60% | domain/integration | v1.0 |
| MM-T02 | 0,4,PENDING,NA_APPROVED | MMI=2; MMP=40%; ACI=2/3×100 | domain/integration | v1.0 |
| MM-T03 | Todas pendientes | MMI/MMP/EVI nulos; ACI=0 si existe alcance aplicable | domain/integration | v1.0 |
| MM-T04 | Todas N/A aprobadas | MMI/MMP/ACI/EVI nulos; no cierre documentado hasta resolver política | domain/integration | v1.0 |
| MM-T05 | 0 y N/A solicitado | MMI=0; ACI=50% | domain/integration | v1.0 |
| MM-T06 | Puntuación -1 o 6 | Rechazo sin alterar respuesta | domain/integration | v1.0 |
| MM-T07 | Actual 2, objetivo 4 | Brecha 2 | domain/integration | v1.0 |
| MM-T08 | Actual 5, objetivo 4 | Brecha 0 | domain/integration | v1.0 |
| MM-T09 | Actual pendiente, objetivo 4 | Brecha nula | domain/integration | v1.0 |
| MM-T10 | Brechas 0 y 3 | MGI=1.5 | domain/integration | v1.0 |
| MM-T11 | Grupo A:5; grupo B:0,0,0 | MMI global=1.25, no media de grupos | domain/integration | v1.0 |
| MM-T12 | Actualización de metodología | Snapshot anterior intacto y asociado a versión original | domain/integration | v1.0 |
| MM-T13 | Clasificación de MMI 3.9999 | ADVANCED antes de redondear; prueba directa del clasificador, no evaluación de 106 unidades | domain/integration | v1.0 |
| DB-T01 | Aislamiento de organizaciones | Rol runtime no lee/escribe filas ajenas | integration | v1.0 |
| DB-T02 | Acceso sin contexto organizacional | No devuelve filas tenant; escritura denegada | integration | v1.0 |
| DB-T03 | Integridad de claves foráneas compuestas | Referencia cruzada rechazada | integration | v1.0 |
| DB-T04 | Validación de puntuaciones | Restricción 0–5 y estado/score coherente | integration | v1.0 |
| DB-T05 | Prevención de respuestas duplicadas | Un registro por unidad y revisión | integration | v1.0 |
| DB-T06 | Inmutabilidad de catálogos publicados | UPDATE/DELETE de contenido publicado denegados | integration | v1.0 |
| DB-T07 | Concurrencia durante el cierre | Un snapshot; transacción perdedora sin efecto parcial | integration | v1.0 |
| DB-T08 | Protección de evaluaciones finalizadas | Runtime no altera contenido histórico | integration | v1.0 |
| DB-T09 | Validación de suficiencia de evidencias | Cambio relevante invalida huella vigente | integration | v1.0 |
| DB-T10 | Persistencia de resultados MMAM | Numeradores/denominadores y versión reproducibles | integration | v1.0 |
| DB-T11 | Aislamiento en pool de conexiones | Contexto no persiste tras commit/rollback | integration | v1.0 |
| DB-T12 | Concurrencia de workers | Lease vencido no publica; un efecto lógico | integration | v1.0 |
| DB-T13 | Protección de archivos en cuarentena | No disponible ni descargable | integration | v1.0 |
| DB-T14 | Restauración coordinada de respaldos | DB, IdP, storage y manifiesto coinciden; RPO/RTO medidos | integration | v1.0 |
| DB-T15 | Protección de auditoría | Runtime no modifica ni borra eventos | integration | v1.0 |
| DB-T16 | Rechazo de cierres incompletos | Sin snapshot parcial ni transición | integration | v1.0 |
| DB-T17 | Revocación de permisos de exportación | Worker y descarga verifican permiso actual | integration | v1.0 |
| DB-T18 | Integridad de catálogo e instrumento | Códigos únicos; referencias válidas; 106 unidades al publicar | integration | v1.0 |
| DB-T19 | Consistencia de informes provisionales | Entrada congelada no cambia tras editar revisión | integration | v1.0 |
| DB-T20 | Retención y eliminación de evidencias | Hold bloquea purga; conservar historial autorizado | integration | v1.0 |
| UCS-T01 | Acceso sin MFA requerido | Denegado | acceptance | v1.0 |
| UCS-T02 | Consultar organización ajena | Denegado sin fuga | acceptance | v1.0 |
| UCS-T03 | Asignar rol no autorizado | Denegado y auditado | acceptance | v1.0 |
| UCS-T04 | Publicar instrumento incompleto | Rechazado | acceptance | v1.0 |
| UCS-T05 | Colaborador asigna puntuación definitiva | Denegado | acceptance | v1.0 |
| UCS-T06 | Evaluador confirma puntuación cero | Registro válido con justificación | acceptance | v1.0 |
| UCS-T07 | N/A sin aprobación | Permanece en denominador aplicable | acceptance | v1.0 |
| UCS-T08 | Evidencia bloqueada | Descarga no permitida | acceptance | v1.0 |
| UCS-T09 | Evidencia individual válida pero insuficiente | Unidad no respaldada | acceptance | v1.0 |
| UCS-T10 | Cambiar respuesta validada | Invalidar suficiencia anterior | acceptance | v1.0 |
| UCS-T11 | Calcular madurez con pendientes | Resultado provisional | acceptance | v1.0 |
| UCS-T12 | Calcular brecha sin datos | Desconocida, no cero | acceptance | v1.0 |
| UCS-T13 | Finalizar evaluación incompleta | Rechazado | acceptance | v1.0 |
| UCS-T14 | Dos cierres concurrentes | Un único snapshot coherente | acceptance | v1.0 |
| UCS-T15 | Rectificar evaluación finalizada | Nueva revisión DRAFT; anterior intacta | acceptance | v1.0 |
| UCS-T16 | Radar con datos faltantes | Mostrar N/D | acceptance | v1.0 |
| UCS-T17 | Exportar evaluación provisional | Informe identificado como provisional | acceptance | v1.0 |
| UCS-T18 | Descargar informe tras revocar permiso | Denegado | acceptance | v1.0 |
| UCS-T19 | Comparar metodologías incompatibles | No generar evolución engañosa | acceptance | v1.0 |
| UCS-T20 | Eliminar evidencia bajo retención obligatoria | Denegado | acceptance | v1.0 |
| UCS-T21 | Inferir riesgo únicamente desde brecha | v1 no presenta GPI como riesgo ni módulo de riesgo; verificar regla completa en v2 | acceptance | v1.0 |
| UCS-T22 | Completar acción de mejora | No modifica madurez histórica | acceptance | v2.0 |
| API-T01 | Validación de callback OIDC | State/nonce inválido o replay no crea sesión | contract/integration | v1.0 |
| API-T02 | Protección CSRF | Mutación sin token/origen válido devuelve 403 | contract/integration | v1.0 |
| API-T03 | Aislamiento multi-tenant | Objeto ajeno 404 sin fuga | contract/integration | v1.0 |
| API-T04 | Restricciones de calificación por rol | CO con recurso visible obtiene 403 | contract/integration | v1.0 |
| API-T05 | Validación de puntuaciones | 0 válido, pendiente null; 6/string rechazados | contract/integration | v1.0 |
| API-T06 | Tratamiento de N/A | Solicitada permanece aplicable; aprobada se excluye | contract/integration | v1.0 |
| API-T07 | Control de concurrencia | Versión ausente 400; obsoleta 409 sin mutación | contract/integration | v1.0 |
| API-T08 | Idempotencia | Misma clave e intención una operación; contenido distinto 409 | contract/integration | v1.0 |
| API-T09 | Protección de archivos | Bloqueado o error sin descarga; exceso 413 | contract/integration | v1.0 |
| API-T10 | Invalidación de suficiencia | Cambio relevante invalida respaldo | contract/integration | v1.0 |
| API-T11 | Exactitud de indicadores MMAM | 0,4,pendiente,N/A; un respaldado: MMI 2 MMP 40 ACI 66.67 EVI 50 | contract/integration | v1.0 |
| API-T12 | Cierre transaccional | Cierre inválido 409; concurrente un snapshot | contract/integration | v1.0 |
| API-T13 | Rectificación histórica | Nuevo DRAFT, histórico intacto | contract/integration | v1.0 |
| API-T14 | Informes provisionales | Input congelado y etiqueta PROVISIONAL | contract/integration | v1.0 |
| API-T15 | Revocación de permisos | Denegar en worker y descarga | contract/integration | v1.0 |
| API-T16 | Seguridad de cursores | Cursor de otro tenant/filtro rechazado | contract/integration | v1.0 |
| API-T17 | Comparaciones y radar | Sin pares o incompatibilidad: null, no cero | contract/integration | v1.0 |
| API-T18 | Retención y legal hold | Purga con hold 409 y bytes intactos | contract/integration | v1.0 |
| API-T19 | Prevención de mass assignment | Campos no editables rechazados | contract/integration | v1.0 |
| API-T20 | Restricciones del superadministrador | SA sin membresía no lee evidencias | contract/integration | v1.0 |
| API-T21 | Publicación de instrumentos | Incompleto rechazado; versión publicada inmutable | contract/integration | v1.0 |
| API-T22 | Formato seguro de errores | RFC 9457, status coherente, sin secretos | contract/integration | v1.0 |
| API-T23 | Prevención de fórmulas maliciosas en Excel | Texto no se ejecuta como fórmula | contract/integration | v1.0 |
| API-T24 | Protección frente a workers con lease expirado | Worker vencido no publica ni sobrescribe | contract/integration | v1.0 |
| SEC-T01 | Autenticación OIDC y MFA | Issuer/state/nonce inválidos o MFA insuficiente sin sesión | security | v1.0 |
| SEC-T02 | Expiración y revocación de sesiones | Sesión anterior, vencida o revocada no se acepta | security | v1.0 |
| SEC-T03 | Protección CSRF | Origen/token inválidos sin cambio | security | v1.0 |
| SEC-T04 | Aislamiento de objetos entre tenants | Ningún recurso ni metadato ajeno visible | security | v1.0 |
| SEC-T05 | Restricciones de roles y privilegios | SA/OA/CO/EX no exceden autorización contextual | security | v1.0 |
| SEC-T06 | PostgreSQL RLS y pool de conexiones | Rol real, sin contexto, rollback y pool sin fuga | security | v1.0 |
| SEC-T07 | Validación estricta de entradas | Tipos y campos inválidos rechazados | security | v1.0 |
| SEC-T08 | Protección XSS y CSP | Texto no ejecutable, CSP verificada | security | v1.0 |
| SEC-T09 | TLS y encabezados HTTP | HTTPS y headers conforme diseño, host validado | security | v1.0 |
| SEC-T10 | Protección de secretos y cifrado | Sin secretos en repo/logs; rotación y alteración AEAD verificadas | security | v1.0 |
| SEC-T11 | Inspección y cuarentena de archivos | Archivo de prueba y scanner no disponible no habilitan descarga | security | v1.0 |
| SEC-T12 | Descarga segura de evidencias | Vínculo retirado, usuario no autorizado o archivo no disponible denegados | security | v1.0 |
| SEC-T13 | Retención, purga y legal hold | Hold impide purga; restore reaplica tombstones | security | v1.0 |
| SEC-T14 | Integridad y cierre concurrente | Snapshot único e inmutable para runtime | security | v1.0 |
| SEC-T15 | Idempotencia y seguridad del worker | Repetición y lease vencido sin duplicación | security | v1.0 |
| SEC-T16 | Generación segura de PDF y Excel | Renderer aislado, sin recursos arbitrarios; texto XLSX no fórmula | security | v1.0 |
| SEC-T17 | Protección de auditoría | Sin UPDATE/DELETE runtime; evento obligatorio atómico | security | v1.0 |
| SEC-T18 | Cuotas y limitación de recursos | Límites efectivos y equidad entre tenants | security | v1.0 |
| SEC-T19 | Hardening de contenedores | Puertos, privilegios y egress restringidos | security | v1.0 |
| SEC-T20 | Seguridad del pipeline CI/CD | Hallazgo bloqueante o artefacto no verificado impide release | security | v1.0 |
| SEC-T21 | Detección y respuesta a incidentes | Alerta y ejercicio documentados | security | v1.0 |
| SEC-T22 | Restauración coordinada | RPO ≤24h y RTO ≤4h medidos; integridad y aislamiento | security | v1.0 |
| SEC-T23 | Integridad del catálogo MMAM | Rechazo de alteración/incompletitud; publicado inmutable | security | v1.0 |
| SEC-T24 | Verificación OWASP ASVS | Matriz L1/L2 aplicable con evidencia por requisito | security | v1.0 |
| QA-T01 | Criterios acumulativos con salto | No conceder nivel 4 si falta criterio obligatorio de nivel 2 | unit | v1.0 |
| QA-T02 | Niveles 0–5 y clasificación exacta | Verificar límites 0,1,2,3,4,5 y justo debajo/encima de umbrales; sin redondeo previo | unit | v1.0 |
| QA-T03 | Permutación y partición de unidades | MMI/MGI y conteos invariantes; ponderar por unidades, no grupos | property | v1.0 |
| QA-T04 | EVI y evidencia redundante | Duplicar archivo no incrementa EVI ni score; respaldo vigente por unidad | unit/integration | v1.0 |
| QA-T05 | GPI y objetivos faltantes | Brecha 3, importancia 3 da 9 (alta); sin importancia positiva, GPI null; sin objetivo brecha null | unit | v1.0 |
| QA-T06 | MEI sobre cohortes comparables | Misma población y versión, 2→3 = +1; incompatibles MEI null | unit/integration | v1.0 |
| QA-T07 | Flujo de identidad y organizaciones | Login real con MFA, administración de membresía y cambio A/B sin cache ajena; logout y recuperación por IdP | e2e | v1.0 |
| QA-T08 | Catálogo y evaluación E2E | Publicar instrumento válido, consultar, crear y asignar, iniciar, reanudar con estado persistido | e2e | v1.0 |
| QA-T09 | Flujo de colaboración y evaluación E2E | CO observa/adjunta/solicita N/A; EV decide, califica, valida y aprueba objetivo | e2e | v1.0 |
| QA-T10 | Flujo de análisis y cierre E2E | Dashboard y radar consistentes, brechas y recomendaciones aprobadas; devolver, corregir, cerrar, archivar, rectificar | e2e | v1.0 |
| QA-T11 | Flujo de informes y auditoría E2E | Solicitar/descargar PDF/XLSX autorizado, comparar histórico compatible, consultar eventos, idioma y preferencias; retención autorizada | e2e | v1.0 |
| QA-T12 | Migraciones y actualización | Instalación vacía y actualización desde release anterior; preservar snapshots; recuperación ensayada | integration | v1.0 |
| QA-T13 | Carga nominal | 20 usuarios, 10 tenants, 100 evaluaciones; p95 API habitual <3 s y errores inesperados <1% bajo perfil definido | performance | v1.0 |
| QA-T14 | Tiempo de PDF | p95 desde aceptación hasta READY <30 s incluida cola bajo perfil nominal; registrar fallos y máximo | performance | v1.0 |
| QA-T15 | Estrés y prueba prolongada | Encontrar punto de saturación, 429/503 controlados, sin fuga ni pérdida; recuperación al retirar carga | resilience | v1.0 |
| QA-T16 | Accesibilidad | WCAG 2.2 AA aplicable, teclado/foco/lector/pantalla pequeña y alternativa tabular de radar | accessibility | v1.0 |
| QA-T17 | Internacionalización | ES/EN sin claves visibles, formatos locales sin alterar valores exactos de API, errores legibles | ui | v1.0 |
| QA-T18 | Juicio de expertos | Revisar las 106 rúbricas por claridad, relevancia, coherencia y evidencia; resolver observaciones críticas | methodology | v1.0 |
| QA-T19 | Concordancia de evaluadores | Doble evaluación independiente, kappa ponderado objetivo exploratorio ≥0.70, IC y desacuerdos documentados | methodology | v1.0 |
| QA-T20 | Piloto y sensibilidad | 3–5 organizaciones voluntarias, resultados comprensibles, sensibilidad a exclusiones/ponderaciones; documentar límites y revisión | methodology | v1.0 |

## 10. Matriz de trazabilidad inicial por historia

Las asociaciones son un punto de partida; no prueban todos los criterios AC ni todos los subrequisitos RF/RNF. Por cada AC registrar ID, escenario positivo/negativo, precondición, datos, pasos, resultado esperado, suite, commit y evidencia; incluir permisos y estados. El siguiente mapeo conserva 40 US de v1.

| Historia | Escenarios candidatos |
|---|---|
| US-001 | UCS-T01, API-T01, SEC-T01, QA-T07 |
| US-002 | SEC-T02, QA-T07 |
| US-003 | UCS-T02, DB-T01, DB-T11, QA-T07 |
| US-004 | QA-T07, DB-T01 |
| US-005 | QA-T07, DB-T03 |
| US-006 | QA-T07, SEC-T05 |
| US-007 | UCS-T03, SEC-T05, QA-T07 |
| US-008 | UCS-T04, DB-T18, API-T21, SEC-T23, QA-T08 |
| US-009 | QA-T08, DB-T06 |
| US-010 | QA-T08, DB-T05 |
| US-011 | QA-T08, SEC-T05 |
| US-012 | QA-T08, UCS-T11 |
| US-013 | MM-T05, MM-T06, UCS-T05, UCS-T06, QA-T01, QA-T09 |
| US-014 | UCS-T07, API-T06, QA-T09 |
| US-015 | API-T06, QA-T09 |
| US-016 | UCS-T08, SEC-T11, QA-T09 |
| US-017 | UCS-T09, QA-T09 |
| US-018 | UCS-T09, UCS-T10, API-T10, QA-T04 |
| US-019 | QA-T09, UCS-T12 |
| US-020 | MM-T01, MM-T02, MM-T03, MM-T04, MM-T11, MM-T13, API-T11, QA-T02, QA-T03 |
| US-021 | MM-T07, MM-T08, MM-T09, MM-T10, QA-T05, QA-T10 |
| US-022 | QA-T10 |
| US-023 | QA-T10 |
| US-024 | QA-T10, UCS-T13 |
| US-025 | QA-T10 |
| US-026 | UCS-T13, UCS-T14, DB-T07, DB-T16, SEC-T14 |
| US-027 | QA-T10, DB-T08 |
| US-028 | UCS-T15, API-T13, MM-T12, QA-T10 |
| US-029 | QA-T10, API-T11 |
| US-030 | UCS-T16, QA-T10, QA-T16 |
| US-031 | UCS-T17, DB-T19, QA-T11, QA-T14 |
| US-032 | UCS-T18, API-T15, QA-T11 |
| US-033 | UCS-T19, QA-T06, QA-T11 |
| US-034 | DB-T15, SEC-T17, QA-T11 |
| US-035 | QA-T17, QA-T11 |
| US-036 | SEC-T12, DB-T13, QA-T09 |
| US-041 | QA-T07, SEC-T02 |
| US-042 | QA-T09, SEC-T08 |
| US-043 | API-T23, SEC-T16, QA-T11 |
| US-044 | UCS-T20, DB-T20, API-T18, SEC-T13, QA-T11 |

### Matriz por grupo RF

| RF | Familias de prueba |
|---|---|
| RF-01 | QA-T07, DB-T01/03 |
| RF-02 | SEC-T01–06, QA-T07 |
| RF-03 | QA-T08–10, DB-T07/08/16 |
| RF-04 | DB-T06/18, SEC-T23, QA-T08 |
| RF-05 | MM-T01–06, QA-T01/09, UCS-T05–07 |
| RF-06 | SEC-T11–13, UCS-T08–10, QA-T04/09 |
| RF-07 | MM-T01–06/11–13, API-T11, QA-T02–04 |
| RF-08 | MM-T07–10, QA-T05 |
| RF-09 | v2; UCS-T21 guardrail v1 |
| RF-10 | QA-T10, pruebas de reglas y aprobación por AC |
| RF-11 | QA-T10/13 |
| RF-12 | UCS-T16, QA-T10/16 |
| RF-13 | v2; UCS-T22 diferido |
| RF-14 | API-T14/15/23, QA-T11/14 |
| RF-15 | MM-T12, UCS-T15/19, QA-T06/10/11 |
| RF-16 | DB-T15, SEC-T17, QA-T11 |
| RF-17 | QA-T11/17, SEC-T05/18 |

## 11. Repositorio y ejecución prevista

```text
backend/tests/{unit,integration,contract,security}/
frontend/src/**/__tests__/
frontend/e2e/
tests/fixtures/mmam-golden-vectors.json
tests/performance/
tests/recovery/
docs/testing/10-test-catalog.json
docs/testing/asvs-matrix.* (pendiente)
.github/workflows/{ci,nightly,release}.yml
```

Comandos orientativos una vez implementado: `pytest -m unit --cov=app --cov-report=xml`; `pytest -m integration`; `pytest -m contract`; `npm run test -- --run`; `npx playwright test`. No son comandos actualmente ejecutables para MaP-Sec sin repositorio, dependencias, fixtures y configuración. Marcadores: unit, integration, contract, security, slow; e2e y perf en sus runners. CI PR: lint/tipos, unit/component, DB/contrato, smoke E2E, SAST/SCA/secret scan, cobertura y JUnit. Nightly: suites completas, navegadores, property testing más amplio, escaneo y pruebas de resiliencia acotadas. Release: staging mismo digest, DAST autorizado, carga, restore, accesibilidad/manual, ASVS, piloto, evidencia firmada/revisada. Nunca subir secretos en artefactos; restringir acceso y retención. PR con fallo obligatorio bloquea merge; reintento no convierte flaky en PASS silencioso; registrar y corregir, cuarentena solo no crítica con dueño y fecha. No marcar skip como PASS.

## 12. Indicadores y criterios de salida

| Métrica | Objetivo inicial |
|---|---|
| Cobertura de líneas backend | ≥80% del código de aplicación incluido |
| Cobertura de ramas MMAM | ≥90%, más 100% de escenarios de referencia y reglas críticas aplicables aprobadas |
| Cobertura de líneas frontend | ≥70% inicial (no sustituye UX ni accesibilidad) |
| Trazabilidad | 100% AC Must aplicables con prueba y evidencia; Should entregadas también |
| Resultado obligatorio | 100% PASS de pruebas obligatorias aplicables; sin BLOCKED/SKIPPED/NOT_RUN en gates |
| Contrato | Todas operaciones publicadas con verificación de esquema y autorización aplicable |
| Seguridad | ASVS L1/L2 aplicable verificado; sin hallazgos críticos/altos explotables abiertos |
| Rendimiento | Objetivos nominales sección 7; documentar infraestructura |
| Metodología | Instrumento completo, revisión, piloto y concordancia reportada |

Cobertura = líneas ejecutadas / líneas instrumentadas; cobertura de ramas separada. No excluir módulos críticos ni confundir porcentaje de código con cobertura de requisitos. Tasa de ejecución = ejecutadas/aplicables; tasa de aprobación = PASS/ejecutadas (mostrar bloqueadas, fallidas, no ejecutadas, diferidas por separado). Para release, PASS/aplicables obligatorias = 100%. Defecto S1: fuga tenant, compromiso, pérdida/corrupción, cálculo erróneo crítico; bloquear. S2: funcionalidad esencial no operativa o fallo grave de seguridad; bloquear. S3: impacto limitado con alternativa; tratamiento y aceptación formal. S4: cosmético menor. Severidad (impacto) distinta de prioridad (urgencia); riesgo de seguridad evaluado en SDD. Reporte BUG incluye ambiente, commit, datos sintéticos, reproducibilidad, esperado/observado, evidencia sanitizada, severidad, dueño, corrección y regresión. Revisar cada cambio; release no autorizado por un porcentaje aislado.

## 13. Hitos y responsables

| Hito | Gates |
|---|---|
| 0.1.0 Foundation | IAM/RLS, catálogo y migraciones, CI, smoke, fixtures |
| 0.2.0 Assessment Engine | MMAM unit/property, evidencias, autorización, concurrencia |
| 0.3.0 Analytics | brechas, recomendaciones, coherencia API/UI, radar |
| 0.9.0 Beta | cierre, exportación, regresión integral, carga/restore, retención |
| 1.0.0 Stable | gates de salida, revisión independiente, 106 rúbricas y validación piloto |

Desarrollador implementa pruebas y corrige; QA/revisor verifica evidencia; responsable de seguridad aprueba controles y riesgos; experto metodológico revisa MMAM; operador ejecuta restore/capacidad; dueño de producto acepta alcance. En proyecto individual, separar revisión independiente de la autoría para controles críticos y método. No contar un test como implementado por estar listado.

## 14. Decisiones pendientes y limitaciones

Umbrales 80/90/70, perfil de carga, p95 PDF (confirmar interpretación), kappa lineal, WCAG AA, niveles de defectos y cadencia de CI son propuestas. SRS formal no disponible como archivo independiente; el documento inicial y referencias RF/RNF permiten solo trazabilidad de grupos. No se recuperó el YAML OpenAPI ni archivos Markdown originales generados previamente; se usaron exportaciones de conversaciones y las reglas conocidas, por lo que los detalles de expectativas se deben reconciliar contra contratos aprobados. Falta matriz AC por subrequisito, ASVS por ID, 03.1 completo y resolución de reglas pendientes (redondeo, todo N/A, GPI sin importancia, permisos de aprobación y comparación). El registro JSON y vectores se validaron estructuralmente; las 12 entradas agregadas de referencia fueron comprobadas con cálculo racional independiente, no se ejecutó software MaP-Sec ni pruebas de seguridad, carga, piloto, ni se publicó en GitHub. Siguiente documento 11-roadmap.md.

## 15. Referencias técnicas

- FastAPI testing: https://fastapi.tiangolo.com/tutorial/testing/
- Playwright: https://playwright.dev/docs/best-practices
- Hypothesis: https://hypothesis.readthedocs.io/
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- OWASP ASVS: https://asvs.owasp.org/
- OWASP WSTG: https://owasp.org/www-project-web-security-testing-guide/
- NIST SSDF: https://csrc.nist.gov/pubs/sp/800/218/final
