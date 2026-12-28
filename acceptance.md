# Acceptance matrix — RES

| ID | Given / When / Then | Estado |
|---|---|---|
| RES-AC01 | Actual 2 objetivo 4; generar; solo L3, gap 2, GPI 6 con I=3 | Unit PASS |
| RES-AC02 | Cero confirmado; generar; transición L1 | Unit PASS (hechos sintéticos) |
| RES-AC03 | Igual/superior al objetivo; generar; sin recomendación correctiva | Unit PASS |
| RES-AC04 | Pending/N/A solicitado; generar; diagnóstico sin imputación | Unit PASS |
| RES-AC05 | Fuera alcance/N/A aprobado; generar; excluir | Unit PASS |
| RES-AC06 | Objetivo borrador; generar; diagnóstico | Unit PASS |
| RES-AC07 | Regla faltante; generar; diagnóstico y abortar persistencia en producción | Diagnóstico PASS; integración pendiente |
| RES-AC08 | Score sin respaldo; generar; provisional, aprobación bloqueada | Provisional PASS; revisión pendiente |
| RES-AC09 | Importancia desconocida; generar; GPI null y ordenar al final | Unit PASS |
| RES-AC10 | Regla duplicada, traducción vacía, sin criterios; validar; rechazar | Unit PASS (estructura parcial) |
| RES-AC11 | Dependencia no satisfecha o sin respaldo; generar; advertir | Unit PASS parcial |
| RES-AC12 | Mismos datos en otro orden; generar; mismo resultado | Unit PASS |
| RES-AC13 | Misma clave y base; regenerar; KEEP | Unit PASS (plan puro) |
| RES-AC14 | Base cambia; reconciliar; REVIEW_REQUIRED | Unit PASS (plan puro) |
| RES-AC15 | Brecha desaparece; reconciliar; SUPERSEDE sin borrar | Plan PASS; persistencia pendiente |
| RES-AC16 | Elevación justificada; aplicar; conservar GPI y base | Función PASS; persistencia pendiente |
| RES-AC17 | Cambio de hechos antes de regenerar; GET; mostrar STALE | Pendiente integración |
| RES-AC18 | Clave vuelve tras supersesión; regenerar; nueva revisión sin aprobación | Pendiente integración |
| RES-AC19 | Manual o edición humana; regenerar; historial intacto | Pendiente integración |
| RES-AC20 | Actor de otro tenant; GET/PUT/decision; denegar sin revelar datos | Pendiente seguridad |
| RES-AC21 | Dos comandos concurrentes; generar y editar; conflicto sin pérdida | Pendiente integración |
| RES-AC22 | Reintento misma clave idempotente; generar; no duplicados | Pendiente integración |
| RES-AC23 | Error técnico parcial; generar; rollback sin supersesión | Pendiente integración |
| RES-AC24 | Propuestas sin revisar; finalizar; bloquear | Pendiente integración |
| RES-AC25 | Snapshot cerrado; cambiar regla/evidencia; recuperar historia intacta | Pendiente integración |
| RES-AC26 | Catálogo completo; publicar; exactamente 530 reglas trazables a criterios reales | Bloqueado por consolidación |
| RES-AC27 | Evaluador aprueba acción; consultar MMI; valor intacto | Pendiente integración |
| RES-AC28 | Informe ejecutivo; exportar; no presentar rechazadas como aprobadas | Pendiente integración |
| RES-AC29 | Ciclo de dependencias; validar catálogo; advertir sin bucle | Pendiente implementación |
