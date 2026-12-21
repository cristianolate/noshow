"""Esquema inicial (spec §7): catálogos, maestros, citas, lista de espera, cupos, ofertas,
historial, recordatorios, auditoría y configuración, con sus triggers append-only.

Revision ID: 0001
Revises:
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

# Cada elemento es UNA sentencia (se ejecutan con exec_driver_sql, sin interpretar ':' ni '%').
SENTENCIAS: list[str] = [
    "CREATE EXTENSION IF NOT EXISTS btree_gist",
    # ===== Catálogos NT N°231 =====
    """CREATE TABLE especialidad (
  codigo  VARCHAR(20) PRIMARY KEY,
  glosa   TEXT NOT NULL
)""",
    """CREATE TABLE catalogo_n231 (
  tipo    VARCHAR(30) NOT NULL CHECK (tipo IN ('tipo_consulta','tipo_identificador','region','comuna')),
  codigo  VARCHAR(20) NOT NULL,
  glosa   TEXT NOT NULL,
  codigo_padre VARCHAR(20) NULL,
  PRIMARY KEY (tipo, codigo)
)""",
    # ===== Maestros =====
    """CREATE TABLE centro (
  centro_id      VARCHAR(30) PRIMARY KEY,
  nombre         TEXT NOT NULL,
  codigo_deis    VARCHAR(20) NOT NULL UNIQUE,
  region_codigo  VARCHAR(20) NOT NULL,
  comuna_codigo  VARCHAR(20) NOT NULL
)""",
    """CREATE TABLE usuario (
  usuario_id  SERIAL PRIMARY KEY,
  nombre      TEXT NOT NULL,
  rol         VARCHAR(20) NOT NULL CHECK (rol IN ('secretaria','jefa')),
  centro_id   VARCHAR(30) NULL REFERENCES centro(centro_id),
  activo      BOOLEAN NOT NULL DEFAULT TRUE
)""",
    """CREATE TABLE paciente (
  paciente_id                VARCHAR(30) PRIMARY KEY,
  tipo_identificador_codigo  VARCHAR(20) NULL
)""",
    """CREATE TABLE profesional (
  profesional_id  VARCHAR(30) PRIMARY KEY,
  centro_id       VARCHAR(30) NULL REFERENCES centro(centro_id)
)""",
    # ===== Citas =====
    """CREATE TABLE cita (
  cita_id               VARCHAR(30) PRIMARY KEY,
  centro_id             VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  profesional_id        VARCHAR(30) NOT NULL REFERENCES profesional(profesional_id),
  box                   VARCHAR(30) NOT NULL,
  especialidad_codigo   VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  tipo_consulta_codigo  VARCHAR(20) NULL,
  paciente_id           VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  fecha_hora            TIMESTAMPTZ NOT NULL,
  duracion_min          INTEGER NOT NULL CHECK (duracion_min > 0),
  fecha_hora_fin        TIMESTAMPTZ NOT NULL,
  estado                VARCHAR(20) NOT NULL CHECK (estado IN
                          ('agendada','confirmada','llego','atendida','cancelada','no_asistio')),
  origen                VARCHAR(20) NOT NULL DEFAULT 'importada' CHECK (origen IN ('importada','recuperada')),
  cupo_origen_id        BIGINT NULL,
  motivo_cancelacion    VARCHAR(30) NULL CHECK (motivo_cancelacion IN
                          ('paciente_avisa','enfermedad','trabajo','transporte','otro','sin_informacion')),
  cancelada_en          TIMESTAMPTZ NULL,
  actualizada_en        TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (fecha_hora_fin > fecha_hora),
  CONSTRAINT cita_box_sin_solape EXCLUDE USING gist (
    centro_id WITH =,
    box WITH =,
    tstzrange(fecha_hora, fecha_hora_fin, '[)') WITH &&
  ) WHERE (estado IN ('agendada','confirmada','llego','atendida'))
)""",
    "CREATE INDEX idx_cita_fecha_centro ON cita (centro_id, fecha_hora)",
    "CREATE INDEX idx_cita_paciente_fecha ON cita (paciente_id, fecha_hora)",
    "CREATE SEQUENCE seq_cita_recuperada START 1",
    """CREATE TABLE historial_estado_cita (
  id              BIGSERIAL PRIMARY KEY,
  cita_id         VARCHAR(30) NOT NULL REFERENCES cita(cita_id),
  estado_origen   VARCHAR(20) NULL,
  estado_destino  VARCHAR(20) NOT NULL,
  momento         TIMESTAMPTZ NOT NULL,
  usuario_id      INTEGER NOT NULL REFERENCES usuario(usuario_id),
  observacion     TEXT NULL
)""",
    # ===== Lista de espera =====
    """CREATE TABLE lista_espera (
  lista_espera_id      BIGSERIAL PRIMARY KEY,
  paciente_id          VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  especialidad_codigo  VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  centro_id            VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  prioridad            VARCHAR(5) NOT NULL CHECK (prioridad IN ('Alta','Media','Baja')),
  prioridad_orden      SMALLINT GENERATED ALWAYS AS
                         (CASE prioridad WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END) STORED,
  fecha_ingreso        DATE NOT NULL,
  estado               VARCHAR(10) NOT NULL DEFAULT 'activa' CHECK (estado IN ('activa','asignada')),
  asignada_cupo_id     BIGINT NULL
)""",
    """CREATE UNIQUE INDEX uq_lista_espera_activa
  ON lista_espera (paciente_id, especialidad_codigo, centro_id) WHERE estado = 'activa'""",
    """CREATE INDEX idx_lista_espera_orden
  ON lista_espera (especialidad_codigo, centro_id, prioridad_orden, fecha_ingreso, paciente_id)
  WHERE estado = 'activa'""",
    # ===== Cupos =====
    """CREATE TABLE cupo (
  cupo_id               BIGSERIAL PRIMARY KEY,
  cita_origen_id        VARCHAR(30) NOT NULL UNIQUE REFERENCES cita(cita_id),
  centro_id             VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  profesional_id        VARCHAR(30) NOT NULL REFERENCES profesional(profesional_id),
  box                   VARCHAR(30) NOT NULL,
  especialidad_codigo   VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  tipo_consulta_codigo  VARCHAR(20) NULL,
  fecha_hora            TIMESTAMPTZ NOT NULL,
  fecha_hora_fin        TIMESTAMPTZ NOT NULL,
  duracion_min          INTEGER NOT NULL,
  estado                VARCHAR(20) NOT NULL CHECK (estado IN
                          ('disponible','ofreciendo','recuperado','sin_candidatos','expirado')),
  liberado_en           TIMESTAMPTZ NOT NULL,
  cerrado_en            TIMESTAMPTZ NULL,
  cita_recuperada_id    VARCHAR(30) NULL REFERENCES cita(cita_id)
)""",
    "CREATE INDEX idx_cupo_fecha_estado ON cupo (centro_id, fecha_hora, estado)",
    """ALTER TABLE cita ADD CONSTRAINT fk_cita_cupo_origen
  FOREIGN KEY (cupo_origen_id) REFERENCES cupo(cupo_id)""",
    """ALTER TABLE lista_espera ADD CONSTRAINT fk_le_cupo
  FOREIGN KEY (asignada_cupo_id) REFERENCES cupo(cupo_id)""",
    # ===== Ofertas (R5) =====
    """CREATE TABLE oferta (
  oferta_id            BIGSERIAL PRIMARY KEY,
  cupo_id              BIGINT NOT NULL REFERENCES cupo(cupo_id),
  lista_espera_id      BIGINT NOT NULL REFERENCES lista_espera(lista_espera_id),
  paciente_id          VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  orden_en_cupo        INTEGER NOT NULL,
  posicion_en_lista    INTEGER NOT NULL,
  prioridad            VARCHAR(5) NOT NULL,
  fecha_ingreso        DATE NOT NULL,
  motivo               TEXT NOT NULL,
  ofrecida_en          TIMESTAMPTZ NOT NULL,
  ofrecida_por         INTEGER NOT NULL REFERENCES usuario(usuario_id),
  respuesta            VARCHAR(15) NOT NULL DEFAULT 'pendiente' CHECK (respuesta IN
                          ('pendiente','acepta','rechaza','no_contesta','expirada')),
  respondida_en        TIMESTAMPTZ NULL,
  respondida_por       INTEGER NULL REFERENCES usuario(usuario_id),
  observacion          TEXT NULL,
  UNIQUE (cupo_id, paciente_id),
  UNIQUE (cupo_id, orden_en_cupo)
)""",
    "CREATE UNIQUE INDEX uq_oferta_pendiente_por_cupo ON oferta (cupo_id) WHERE respuesta = 'pendiente'",
    "CREATE INDEX idx_oferta_paciente_pendiente ON oferta (paciente_id) WHERE respuesta = 'pendiente'",
    "CREATE INDEX idx_oferta_fecha ON oferta (ofrecida_en)",
    """CREATE FUNCTION oferta_inmutable() RETURNS trigger AS $$
BEGIN
  IF TG_OP = 'DELETE' THEN
    RAISE EXCEPTION 'OFERTA_INMUTABLE: las ofertas no se pueden borrar' USING ERRCODE = 'P0001';
  END IF;
  IF OLD.respuesta <> 'pendiente' OR NEW.respuesta = 'pendiente'
     OR NEW.oferta_id <> OLD.oferta_id OR NEW.cupo_id <> OLD.cupo_id
     OR NEW.lista_espera_id <> OLD.lista_espera_id OR NEW.paciente_id <> OLD.paciente_id
     OR NEW.orden_en_cupo <> OLD.orden_en_cupo OR NEW.posicion_en_lista <> OLD.posicion_en_lista
     OR NEW.prioridad <> OLD.prioridad OR NEW.fecha_ingreso <> OLD.fecha_ingreso
     OR NEW.motivo <> OLD.motivo OR NEW.ofrecida_en <> OLD.ofrecida_en
     OR NEW.ofrecida_por <> OLD.ofrecida_por THEN
    RAISE EXCEPTION 'OFERTA_INMUTABLE: solo se puede registrar una vez la respuesta de una oferta pendiente'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN NEW;
END $$ LANGUAGE plpgsql""",
    """CREATE TRIGGER trg_oferta_inmutable
  BEFORE UPDATE OR DELETE ON oferta FOR EACH ROW EXECUTE FUNCTION oferta_inmutable()""",
    """CREATE FUNCTION oferta_no_truncate() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'OFERTA_INMUTABLE: las ofertas no se pueden borrar' USING ERRCODE = 'P0001';
END $$ LANGUAGE plpgsql""",
    """CREATE TRIGGER trg_oferta_no_truncate
  BEFORE TRUNCATE ON oferta FOR EACH STATEMENT EXECUTE FUNCTION oferta_no_truncate()""",
    # ===== Append-only genérico (historial_estado_cita, evento_auditoria) =====
    """CREATE FUNCTION tabla_append_only() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION USING ERRCODE = 'P0001',
    MESSAGE = 'APPEND_ONLY: la tabla ' || TG_TABLE_NAME || ' solo admite inserciones';
END $$ LANGUAGE plpgsql""",
    """CREATE TRIGGER trg_historial_estado_cita_append_only
  BEFORE UPDATE OR DELETE ON historial_estado_cita
  FOR EACH ROW EXECUTE FUNCTION tabla_append_only()""",
    """CREATE TRIGGER trg_historial_estado_cita_no_truncate
  BEFORE TRUNCATE ON historial_estado_cita
  FOR EACH STATEMENT EXECUTE FUNCTION tabla_append_only()""",
    # ===== Historial de asistencia =====
    """CREATE TABLE historial_asistencia (
  id            BIGSERIAL PRIMARY KEY,
  paciente_id   VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  fecha         DATE NOT NULL,
  estado_final  VARCHAR(20) NOT NULL
)""",
    """CREATE INDEX idx_hist_asist_paciente ON historial_asistencia (paciente_id, fecha)
  WHERE estado_final = 'no_asistio'""",
    # ===== Recordatorios =====
    """CREATE TABLE recordatorio (
  recordatorio_id  BIGSERIAL PRIMARY KEY,
  cita_id          VARCHAR(30) NOT NULL REFERENCES cita(cita_id),
  registrado_en    TIMESTAMPTZ NOT NULL,
  usuario_id       INTEGER NOT NULL REFERENCES usuario(usuario_id),
  resultado        VARCHAR(20) NOT NULL CHECK (resultado IN ('confirma','no_contesta','mensaje_dejado')),
  observacion      TEXT NULL
)""",
    # ===== Auditoría =====
    """CREATE TABLE evento_auditoria (
  id               BIGSERIAL PRIMARY KEY,
  registrado_en    TIMESTAMPTZ NOT NULL DEFAULT now(),
  momento_sistema  TIMESTAMPTZ NOT NULL,
  usuario_id       INTEGER NULL REFERENCES usuario(usuario_id),
  accion           CHAR(1) NOT NULL CHECK (accion IN ('C','R','U','D','E')),
  interaccion      VARCHAR(30) NOT NULL,
  metodo_http      VARCHAR(10) NOT NULL,
  ruta             TEXT NOT NULL,
  http_status      SMALLINT NOT NULL,
  resultado        SMALLINT NOT NULL CHECK (resultado IN (0,4,8,12)),
  entidades        JSONB NOT NULL DEFAULT '[]'::jsonb,
  entidades_truncadas BOOLEAN NOT NULL DEFAULT FALSE,
  ip_origen        INET NULL
)""",
    "CREATE INDEX idx_auditoria_fecha ON evento_auditoria (registrado_en)",
    "CREATE INDEX idx_auditoria_entidades ON evento_auditoria USING gin (entidades jsonb_path_ops)",
    """CREATE TRIGGER trg_evento_auditoria_append_only
  BEFORE UPDATE OR DELETE ON evento_auditoria
  FOR EACH ROW EXECUTE FUNCTION tabla_append_only()""",
    """CREATE TRIGGER trg_evento_auditoria_no_truncate
  BEFORE TRUNCATE ON evento_auditoria
  FOR EACH STATEMENT EXECUTE FUNCTION tabla_append_only()""",
    # ===== Configuración =====
    """CREATE TABLE configuracion (
  clave  VARCHAR(50) PRIMARY KEY,
  valor  TEXT NOT NULL
)""",
]

TABLAS_BAJA = [
    "configuracion",
    "evento_auditoria",
    "recordatorio",
    "historial_asistencia",
    "oferta",
    "historial_estado_cita",
    "cupo",
    "lista_espera",
    "cita",
    "profesional",
    "paciente",
    "usuario",
    "centro",
    "catalogo_n231",
    "especialidad",
]


def upgrade() -> None:
    bind = op.get_bind()
    for sql in SENTENCIAS:
        bind.exec_driver_sql(sql)


def downgrade() -> None:
    bind = op.get_bind()
    for tabla in TABLAS_BAJA:
        bind.exec_driver_sql(f"DROP TABLE IF EXISTS {tabla} CASCADE")
    bind.exec_driver_sql("DROP SEQUENCE IF EXISTS seq_cita_recuperada")
    for fn in ("oferta_inmutable", "oferta_no_truncate", "tabla_append_only"):
        bind.exec_driver_sql(f"DROP FUNCTION IF EXISTS {fn}() CASCADE")
    # La extensión btree_gist se conserva: la crea `db-crear` y puede requerir superusuario.
