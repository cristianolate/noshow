# Evidencia #56 (S3-08): verificación normativa (H13) y checklist §22.8

## Qué se hizo
- Verificadas con fuentes oficiales las afirmaciones de §22.1 y escritas en `README.md` (secciones «Estándares y normativa» y «Privacidad y seguridad»), con enlaces.
- Checklist P1–P10 con evidencia (archivo, prueba o comando). D108 reflejado en P2.

## Hallazgos de la verificación
- Ley 21.668: publicada 28-05-2024 (Diario Oficial 43.861). Plazo de 18 meses solo en resumen de ACHS: no se afirma.
- Ley 21.855: publicada 23-11-2026; Ley 21.719 rige desde 15-10-2027. Confirmado.
- CL Core: la versión **publicada vigente es 1.9.3** (2025-06-02); 2.0.0 sigue en ballot. Corrige el supuesto de H13/§22.1 de «2.0.0 vigente»: se redacta como ballot.
- No se pudo abrir leychile (sitio migrado); se usó Diario Oficial, BCN y MINSAL vía búsqueda.

## Pruebas (curl contra https://34-122-210-49.sslip.io)
- `curl -I http://…/` → `308 Permanent Redirect`, `Location: https://34-122-210-49.sslip.io/` (P4).
- `curl -I https://…/` → `200`; cabeceras HSTS (max-age=31536000), nosniff, no-referrer, X-Frame-Options DENY, CSP restrictiva (P4, P8).
- `curl https://…/api/salud` → `{"estado":"ok","bd":"ok"}`. (`HEAD /api/salud` da 405: la ruta solo admite GET.)

## Decisiones
Ninguna nueva (D108 aplicada).

## Commits
Ver `git log` (docs(readme) Refs #56).

Resumen para cierre: Verificación normativa con fuentes oficiales: Ley 21.668 y Ley 21.855 confirmadas, CL Core publicada 1.9.3 (2.0.0 en ballot), y curl -I confirma 308 y cabeceras P8. Checklist P1 a P10 en el README.
