## 12. Panel de la jefa (definición de métricas)

`GET /api/panel/resumen?desde=YYYY-MM-DD&hasta=YYYY-MM-DD&centro_id=&especialidad_codigo=`

Defaults: `desde`/`hasta` = mínima y máxima fecha con citas. Todas las fechas se filtran por **fecha local de `fecha_hora` de la cita o del cupo** (no por la fecha de la acción).

| Métrica | Definición exacta |
|---|---|
| `citas_programadas` | citas con `origen='importada'` en el rango |
| `citas_recuperadas` | citas con `origen='recuperada'` en el rango |
| `atendidas` | citas en estado `atendida` |
| `cancelaciones` | citas en estado `cancelada` (cualquier origen) |
| `cancelaciones_con_cupo` | cancelaciones que generaron fila en `cupo` |
| `cancelaciones_tardias` | `cancelaciones − cancelaciones_con_cupo` |
| `no_asistio` | citas en estado `no_asistio` |
| `cupos_liberados` | filas de `cupo` en el rango |
| `cupos_recuperados` | cupos con `estado='recuperado'` |
| `cupos_perdidos` | cupos con `estado ∈ {sin_candidatos, expirado}` |
| `cupos_en_curso` | cupos con `estado ∈ {disponible, ofreciendo}` |
| `tasa_recuperacion` | `cupos_recuperados / cupos_liberados` (null si 0) |
| `horas_perdidas` | `no_asistio + cancelaciones_tardias + cupos_perdidos` (cantidad) y `minutos_perdidos` (suma de `duracion_min` de esas citas/cupos) |
| `tasa_perdida` | `horas_perdidas / citas_programadas` (null si 0) — comparable con la línea base «1 de cada 5» |

Respuesta:

```json
{
  "filtros": {"desde": "2026-12-15", "hasta": "2026-12-17", "centro_id": null, "especialidad_codigo": null},
  "kpis": {"citas_programadas": 150, "citas_recuperadas": 4, "atendidas": 60, "cancelaciones": 12,
           "cancelaciones_con_cupo": 7, "cancelaciones_tardias": 5, "no_asistio": 14,
           "cupos_liberados": 7, "cupos_recuperados": 4, "cupos_perdidos": 2, "cupos_en_curso": 1,
           "tasa_recuperacion": 0.571, "horas_perdidas": 21, "minutos_perdidos": 630, "tasa_perdida": 0.14},
  "causas_perdida": [
    {"causa": "no_asistio", "etiqueta": "No asistió", "cantidad": 14, "minutos": 420},
    {"causa": "cancelacion_tardia", "etiqueta": "Cancelación con menos de 60 min", "cantidad": 5, "minutos": 150},
    {"causa": "cupo_sin_candidatos", "etiqueta": "Cupo sin candidatos elegibles", "cantidad": 1, "minutos": 30},
    {"causa": "cupo_expirado", "etiqueta": "Cupo vencido sin aceptación", "cantidad": 1, "minutos": 30}
  ],
  "motivos_cancelacion": [{"motivo": "enfermedad", "etiqueta": "Enfermedad", "cantidad": 4}],
  "ofertas": {"total": 15, "acepta": 4, "rechaza": 6, "no_contesta": 4, "expirada": 0, "pendiente": 1,
              "promedio_ofertas_por_cupo_recuperado": 2.25},
  "por_especialidad": [{"especialidad": {"codigo": "...", "glosa": "Cardiología"},
                         "citas_programadas": 30, "no_asistio": 3, "cupos_liberados": 2, "cupos_recuperados": 1, "tasa_recuperacion": 0.5}]
}
```

`promedio_ofertas_por_cupo_recuperado` = ofertas de cupos recuperados / cupos recuperados.

`GET /api/panel/serie-diaria?desde&hasta&centro_id&especialidad_codigo` → `[{"fecha": "2026-12-16", "liberados": 3, "recuperados": 2, "perdidos": 1, "no_asistio": 5}]` (una fila por día del rango, con ceros).

UI del panel:
- Filtros (rango, centro, especialidad).
- Fila de `kpi-card`: Cupos liberados, Cupos recuperados, Tasa de recuperación (%), Horas perdidas, Tasa de pérdida (%) con referencia «línea base ~20 %».
- Gráfico de barras agrupadas por día (liberados / recuperados / perdidos) — `ng2-charts`.
- Gráfico de barras horizontales «¿Por qué se pierden?» (`causas_perdida`) + tabla de motivos de cancelación.
- Tabla por especialidad.
- Embudo de ofertas (total → acepta / rechaza / no_contesta / expirada).
- Tabla de últimas 20 ofertas con enlace «Ver historial completo» → `/ofertas`.

---

