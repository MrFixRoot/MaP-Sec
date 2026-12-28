# MaP-Sec — Deployment Acceptance Checklist

MAP-SEC-DGM-001 / Anexo A · v0.1.0 · Propuesta

Ambiente: ___ | Release/digests: ___ | Fecha: ___ | Operador: ___ | Revisor: ___

Todos los controles están pendientes. Para cada ítem registrar PASS/FAIL/BLOCKED/N/A justificado, evidencia sanitizada, responsable y fecha. No usar un checkbox sin evidencia como autorización de producción.

## Infraestructura
- [ ] DEP-01 — Linux soportado, parches, NTP y cuenta administrativa nominal (SEC-T19).
- [ ] DEP-02 — Docker/Compose aprobados, imágenes por digest, SBOM/procedencia verificada (SEC-T20).
- [ ] DEP-03 — Discos cifrados montados, capacidad y permisos validados (SEC-T10, QA-T13).
- [ ] DEP-04 — Redes segmentadas y egress controlado, sin puertos internos expuestos IPv4/IPv6 (SEC-T19).
- [ ] DEP-05 — SSH/administración por VPN/ACL, acceso de recuperación probado (SEC-T19).
- [ ] DEP-06 — DNS, TLS, renovación y headers probados; hosts desconocidos rechazados (SEC-T09).
- [ ] DEP-07 — Secretos por servicio, sin credenciales por defecto ni exposición a logs/repo (SEC-T10).

## Identidad y persistencia
- [ ] DEP-08 — Dos bases, roles y privilegios mínimos; runtime no owner/superuser/BYPASSRLS (SEC-T06).
- [ ] DEP-09 — Migraciones únicas, esquema compatible y prueba de upgrade/recuperación (QA-T12).
- [ ] DEP-10 — Keycloak modo producción, bootstrap temporal eliminado, administración restringida (SEC-T01/05).
- [ ] DEP-11 — OIDC issuer HTTPS, callback exacto, PKCE, MFA, logout y recuperación (SEC-T01/02).
- [ ] DEP-12 — Cookie segura, CSRF, autorización contextual y revocación (SEC-T02/03/05).
- [ ] DEP-13 — RLS y API probadas con dos tenants y pool real (SEC-T04/06).

## Aplicación y datos
- [ ] DEP-14 — SPA y API con rutas/errores correctos; readiness/management privados (API-T22).
- [ ] DEP-15 — Contenedores sin privilegios excesivos y permisos de volúmenes efectivos (SEC-T19).
- [ ] DEP-16 — Scanner actualizado, límites y errores probados; cuarentena inaccesible (SEC-T11).
- [ ] DEP-17 — Descarga autorizada y revocación, cuota 25 MiB por archivo y límites tenant (SEC-T12/18).
- [ ] DEP-18 — Worker durable, lease/fencing, idempotencia y conciliación (SEC-T15).
- [ ] DEP-19 — PDF/XLSX seguros, generación y descarga verificadas (SEC-T16).
- [ ] DEP-20 — Catálogo 6/22/106 y versión del instrumento revisados; sin instrumento incompleto publicado (SEC-T23).
- [ ] DEP-21 — Vectores MMAM, cierre e integridad de snapshots comprobados (MM-T01–13, SEC-T14).
- [ ] DEP-22 — Auditoría obligatoria y retención/hold/purga verificados (SEC-T13/17).

## Operación y liberación
- [ ] DEP-23 — Monitorización, alertas, logs sanitizados y responsables asignados (SEC-T21).
- [ ] DEP-24 — Backup coordinado externo cifrado, credenciales y copia inmutable/aislada (SEC-T22).
- [ ] DEP-25 — Restore completo aislado, RPO ≤24h, RTO ≤4h, integridad y revocación (SEC-T22).
- [ ] DEP-26 — Perfil nominal de rendimiento y prueba de saturación (QA-T13–15).
- [ ] DEP-27 — Accesibilidad e idiomas (QA-T16/17).
- [ ] DEP-28 — Actualización y rollback/roll-forward ensayados (QA-T12).
- [ ] DEP-29 — ASVS aplicable, revisión independiente y ausencia de bloqueantes (SEC-T24; STP).
- [ ] DEP-30 — Rúbricas, piloto, concordancia y limitaciones metodológicas aprobados (QA-T18–20).
- [ ] DEP-31 — Gates 09/10 y aprobación de release/operación documentados.
- [ ] DEP-32 — Smoke posterior a despliegue y plan de respuesta a incidentes aprobados.

Resultado: PENDIENTE | Evidencias: ___ | Excepciones no críticas autorizadas: ___

No se permite excepción de calendario para aislamiento, autenticación, integridad, seguridad de archivos o validación metodológica necesaria para uso profesional. Los entornos de desarrollo pueden usar fixtures sintéticas sin afirmar conformidad profesional.
