# Evidencia — #42 [UI-5] Agenda y Cupo

## Cambios
- `frontend/src/app/agenda/agenda.page.ts`: controles en grilla (una fila en ≥ 992 px), 3 indicadores con ícono (Total de citas, Pacientes en riesgo, Cupos abiertos), chips de estado con conteo («Atendida 39») y `aria-pressed`, búsqueda «Buscar por código de paciente», filas compactas de cita con acciones bajo los datos en móvil.
- `frontend/src/app/cupo/cupo.page.ts`: cabecera en tarjeta, «Ofrecer a …» como único botón primario con texto, candidatos como tarjetas bajo 768 px con la primera destacada, respuestas apiladas bajo 768 px.
- Pruebas: `agenda.spec.ts` y `cupo.spec.ts` ajustados.

## Pruebas
- Frontend: 126/126 pasan; eslint y prettier del área sin errores.
- Pendiente: verificación visual en 390/820/1440 px y «4 citas en 1366×768» (UI-8, Playwright).

## Decisiones
- D96 (ver `docs/DECISIONES.md`).

Resumen para cierre: Agenda y Cupo con 3 indicadores, conteos en chips y tarjetas móviles; la acción primaria de Cupo es «Ofrecer a …». Frontend 126/126 en ese momento.
