# Evidencia #58 (S3-10): verificación final

## Qué se hizo
- Guion de demo §14.7 (versión D26/D27) recorrido contra la URL pública `https://34-122-210-49.sslip.io/api` con `python scripts/demo_d27.py https://34-122-210-49.sslip.io/api`: 14/14 pasos OK (los 10 del guion, con los pasos 5 y 10 en subpasos). La interfaz responde 200 en `/` y `/api/salud` devuelve `ok`.
- Matriz §21 con enlaces a archivos y pruebas verificados con `ls`: `docs/TRAZABILIDAD.md`. `README.md` §4 ahora la enlaza.

## Salida del recorrido (22-12-2026)
```
[OK] 1-2 Carolina y reloj 16-12 12:00 
[OK] 2 agenda 17-12 visible 
[OK] 3 cancelar CIT-0068 libera cupo cupo={'cupo_id': 1, 'estado': 'disponible'}
[OK] 4 candidatos con motivo 
[OK] 5a oferta a PAC-022 (primero=PAC-022)
[OK] 5b PAC-022 rechaza y pasa a PAC-014 
[OK] 5c PAC-014 acepta y se crea REC REC-000001
[OK] 5d REC visible en agenda 
[OK] 6 CIT-0069 a <60 min no libera MENOS_DE_60_MIN
[OK] 7 atendida -> no_asistio = 409 CIT-0001
[OK] 8 CIT-0049 (PAC-052) en riesgo 
[OK] 9 recordatorios 17-12 (18 citas)
[OK] 10 Patricia ve el panel 
[OK] 10 Patricia ve la auditoría 

Resultado: TODO OK
```

## Decisiones
D120.

## Pendiente (requiere al usuario)
- Capturas o GIF para el PR del sprint: este agente no tiene navegador en la sesión; adjuntar a mano (o grabar el tour guiado en la URL pública).
- La BD de producción quedó mutada por la demo (CIT-0068/0069 canceladas, REC-000001). Para dejarla limpia: reimportar con `--reset` (`deploy/DESPLIEGUE.md` §6.3, requiere `gcloud`).
- La prueba es manual (el issue pide recorrido con evidencia); no se ejecutó la suite local en esta sesión (solo se tocó documentación).

Resumen para cierre: Guion de demo §14.7 recorrido en 14/14 pasos contra la URL pública, y matriz de trazabilidad en docs/TRAZABILIDAD.md. Faltan las capturas para el PR y reimportar la BD de producción.
