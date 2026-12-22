import os
import secrets

import pytest

# La configuración de prueba se fija antes de importar la app: base en memoria,
# clave aleatoria en cada corrida y cookie sin Secure (el cliente usa http).
os.environ["SECRET_KEY"] = secrets.token_hex(16)
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["COOKIE_SECURE"] = "false"

from app import create_app, db, limiter  # noqa: E402
from app.models import Asset, User, WorkOrder  # noqa: E402

# Clave de los usuarios de prueba: se genera en cada corrida, no está escrita en el código.
CLAVE = secrets.token_urlsafe(16)


@pytest.fixture(scope="session")
def app():
    aplicacion = create_app()
    aplicacion.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    return aplicacion


@pytest.fixture(autouse=True)
def base_limpia(app):
    """Cada prueba empieza con la base vacía y los contadores del límite en cero."""
    with app.app_context():
        db.drop_all()
        db.create_all()
    limiter.reset()
    yield


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def crear_usuario(app):
    def _crear(nombre, rol="operador"):
        with app.app_context():
            usuario = User(username=nombre, role=rol)
            usuario.set_password(CLAVE)
            db.session.add(usuario)
            db.session.commit()
            return usuario.id

    return _crear


@pytest.fixture
def iniciar_sesion(cliente):
    def _entrar(nombre, destino=None):
        parametros = {"next": destino} if destino else None
        return cliente.post(
            "/login",
            query_string=parametros,
            data={"username": nombre, "password": CLAVE},
        )

    return _entrar


@pytest.fixture
def crear_activo(app):
    def _crear(nombre="SW-PRUEBA-01"):
        with app.app_context():
            activo = Asset(name=nombre, asset_type="switch", mgmt_ip="n/a", location="Laboratorio")
            db.session.add(activo)
            db.session.commit()
            return activo.id

    return _crear


@pytest.fixture
def crear_orden(app, crear_activo):
    def _crear(titulo, creador_id, asignado_id=None):
        activo_id = crear_activo(f"ACT-{titulo[:20]}")
        with app.app_context():
            orden = WorkOrder(
                title=titulo,
                description="Descripción de prueba",
                created_by_id=creador_id,
                assigned_to_id=asignado_id,
                asset_id=activo_id,
            )
            db.session.add(orden)
            db.session.commit()
            return orden.id

    return _crear