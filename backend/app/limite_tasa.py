"""Límite de tasa por IP en memoria (D121). Ligero: sin dependencias ni módulos de Caddy."""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

VENTANA_SEG = 60.0
EXENTAS = ("/api/salud",)
MAX_CLIENTES = 5000  # tope de memoria: se purgan los inactivos al superarlo


class LimiteTasa:
    """Máximo `maximo` solicitudes `/api/*` por IP en 60 s; 0 desactiva. Responde 429."""

    def __init__(
        self, app: ASGIApp, maximo: int, reloj: Callable[[], float] = time.monotonic
    ) -> None:
        self.app, self.maximo, self.reloj = app, maximo, reloj
        self._hist: dict[str, deque[float]] = {}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or self.maximo <= 0 or scope["path"] in EXENTAS:
            await self.app(scope, receive, send)
            return
        if not scope["path"].startswith("/api/") or scope["method"] == "OPTIONS":
            await self.app(scope, receive, send)
            return
        ahora = self.reloj()
        cliente = (scope.get("client") or ("desconocido", 0))[0]
        cola = self._hist.setdefault(cliente, deque())
        while cola and ahora - cola[0] > VENTANA_SEG:
            cola.popleft()
        if len(cola) >= self.maximo:
            espera = max(1, int(VENTANA_SEG - (ahora - cola[0])) + 1)
            respuesta = JSONResponse(
                {
                    "error": {
                        "codigo": "DEMASIADAS_SOLICITUDES",
                        "mensaje": "Demasiadas solicitudes; intenta de nuevo en un momento.",
                    }
                },
                status_code=429,
                headers={"Retry-After": str(espera)},
            )
            await respuesta(scope, receive, send)
            return
        cola.append(ahora)
        if len(self._hist) > MAX_CLIENTES:
            self._purgar(ahora)
        await self.app(scope, receive, send)

    def _purgar(self, ahora: float) -> None:
        for ip in [i for i, c in self._hist.items() if not c or ahora - c[-1] > VENTANA_SEG]:
            del self._hist[ip]
