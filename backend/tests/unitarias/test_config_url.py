"""D124: la contraseña de la BD se codifica al armar la URL por partes."""

from sqlalchemy.engine import make_url

from app.config import Settings


def test_url_por_partes_codifica_la_contrasena():
    s = Settings(db_user="app", db_password="p@ss:/#%x", db_host="db", db_name="noshow")
    u = make_url(s.database_url)
    assert u.password == "p@ss:/#%x" and u.host == "db" and u.database == "noshow"
    assert "@ss" not in s.database_url.split("@db")[0].split(":", 2)[2]  # '@' codificado


def test_sin_partes_conserva_database_url():
    s = Settings(database_url="postgresql+psycopg://a:b@h:5432/x", db_user=None, db_password=None)
    assert s.database_url == "postgresql+psycopg://a:b@h:5432/x"
