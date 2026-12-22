# Evidencia — #40 [UI-3] Layout, menú colapsable y barra superior

## Cambios
- `frontend/src/app/layout/menu.ts`: helpers `leerPreferenciaMenu`, `guardarPreferenciaMenu` (con `try/catch`) y `menuColapsadoInicial` (clave `noshow.menu`; por defecto colapsado bajo 992 px).
- `frontend/src/app/layout/layout.component.{ts,html,scss}`: botón «Colapsar menú»/«Expandir menú» con `aria-expanded` al pie del menú (oculto bajo 768 px); barra superior con reloj, tour y usuario desde 768 px y, bajo 768 px, avatar con `ion-popover` (usuario, rol, reloj «(simulado)», «Ver tour»); contenido con ancho máximo de 1.280 px centrado; foco visible.
- `frontend/src/app/layout/layout.spec.ts`: alternar, persistencia, recarga, `localStorage` que falla (lectura y escritura), `aria-expanded` y avatar.

## Pruebas
- Primero fallaron 5 de 12; luego frontend 139/139 pasan; eslint y prettier sin errores en `layout/`.
- Pendiente: verificación visual en 390/820/1440 px (UI-8).

## Decisiones
- D99 (ver `docs/DECISIONES.md`).

Resumen para cierre: Menú lateral colapsable con preferencia guardada en `noshow.menu`, barra superior responsive y ancho máximo de 1.280 px; las pruebas del layout pasaron (139/139 frontend en ese momento).
