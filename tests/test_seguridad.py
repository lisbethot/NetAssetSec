import secrets

import pytest

from app import create_app
from app.models import AuditLog, User, WorkOrder

MENSAJE_LOGIN = "Usuario o contraseña incorrectos."


def texto(respuesta):
    return respuesta.get_data(as_text=True)


def datos_registro(nombre, clave=None, **extra):
    clave = clave or secrets.token_urlsafe(16)
    return {"username": nombre, "password": clave, "confirm": clave, **extra}


# ---------- Autenticación y sesión ----------


def test_sin_sesion_redirige_al_login(cliente):
    respuesta = cliente.get("/ordenes")
    assert respuesta.status_code == 302
    assert "/login" in respuesta.headers["Location"]


def test_login_correcto_queda_en_auditoria(app, cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    respuesta = iniciar_sesion("ana")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"
    assert cliente.get("/").status_code == 200
    with app.app_context():
        assert AuditLog.query.filter_by(action="login_ok").count() == 1


def test_login_con_sesion_iniciada_vuelve_al_inicio(cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    iniciar_sesion("ana")
    respuesta = cliente.get("/login")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"


def test_error_de_login_no_revela_si_el_usuario_existe(app, cliente, crear_usuario):
    crear_usuario("ana")
    mala = secrets.token_urlsafe(12)
    con_usuario_real = cliente.post("/login", data={"username": "ana", "password": mala})
    con_usuario_falso = cliente.post("/login", data={"username": "nadie", "password": mala})
    assert con_usuario_real.status_code == 200
    assert con_usuario_falso.status_code == 200
    assert MENSAJE_LOGIN in texto(con_usuario_real)
    assert MENSAJE_LOGIN in texto(con_usuario_falso)
    with app.app_context():
        assert AuditLog.query.filter_by(action="login_fallido").count() == 2


def test_limite_de_intentos_devuelve_429(cliente):
    datos = {"username": "ana", "password": secrets.token_urlsafe(12)}
    for _ in range(5):
        assert cliente.post("/login", data=datos).status_code == 200
    respuesta = cliente.post("/login", data=datos)
    assert respuesta.status_code == 429
    assert "Demasiados intentos" in texto(respuesta)


@pytest.mark.parametrize(
    "destino",
    ["https://ejemplo.com", "//ejemplo.com", "/\\ejemplo.com", "javascript:alert(1)", "ordenes"],
)
def test_next_externo_o_desconocido_se_ignora(crear_usuario, iniciar_sesion, destino):
    crear_usuario("ana")
    respuesta = iniciar_sesion("ana", destino)
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"


def test_next_permitido_vuelve_a_esa_pagina(crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    respuesta = iniciar_sesion("ana", "/ordenes/nueva")
    assert respuesta.headers["Location"] == "/ordenes/nueva"


def test_logout_solo_por_post(cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    iniciar_sesion("ana")
    assert cliente.get("/logout").status_code == 405
    assert cliente.post("/logout").status_code == 302
    assert cliente.get("/ordenes").status_code == 302


def test_cookie_de_sesion_con_banderas_de_seguridad(app, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    respuesta = iniciar_sesion("ana")
    cookies = " ".join(respuesta.headers.getlist("Set-Cookie"))
    assert "HttpOnly" in cookies
    assert "SameSite=Lax" in cookies
    assert app.config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 1800


def test_sin_token_csrf_se_rechaza(app, cliente):
    app.config["WTF_CSRF_ENABLED"] = True
    try:
        respuesta = cliente.post("/login", data={"username": "ana", "password": secrets.token_urlsafe(8)})
    finally:
        app.config["WTF_CSRF_ENABLED"] = False
    assert respuesta.status_code == 400


def test_la_app_no_arranca_sin_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY")
    with pytest.raises(RuntimeError):
        create_app()


# ---------- Registro ----------


def test_registro_crea_operador_aunque_envien_otro_rol(app, cliente):
    respuesta = cliente.post("/register", data=datos_registro("nueva_persona", role="administrador"))
    assert respuesta.status_code == 302
    assert "/login" in respuesta.headers["Location"]
    with app.app_context():
        usuario = User.query.filter_by(username="nueva_persona").one()
        assert usuario.role == "operador"
        assert usuario.password_hash.startswith("$argon2id$")


def test_registro_rechaza_clave_corta(app, cliente):
    respuesta = cliente.post("/register", data=datos_registro("corta", "abc123"))
    assert respuesta.status_code == 200
    with app.app_context():
        assert User.query.filter_by(username="corta").first() is None


def test_registro_con_usuario_repetido(cliente, crear_usuario):
    crear_usuario("ana")
    respuesta = cliente.post("/register", data=datos_registro("ana"))
    assert respuesta.status_code == 200
    assert "Ese nombre de usuario no está disponible." in texto(respuesta)


def test_registro_con_sesion_iniciada_vuelve_al_inicio(cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    iniciar_sesion("ana")
    respuesta = cliente.get("/register")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"


# ---------- Control de acceso por rol y por objeto ----------


def test_ingeniero_no_puede_crear_ordenes(cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ing", "ingeniero")
    iniciar_sesion("ing")
    respuesta = cliente.get("/ordenes/nueva")
    assert respuesta.status_code == 403
    assert "No tienes permiso" in texto(respuesta)


def test_operador_crea_y_ve_su_orden(app, cliente, crear_usuario, crear_activo, iniciar_sesion):
    crear_usuario("ana")
    activo_id = crear_activo()
    iniciar_sesion("ana")
    assert cliente.get("/ordenes/nueva").status_code == 200
    respuesta = cliente.post(
        "/ordenes/nueva",
        data={"title": "Cambiar patch panel", "description": "Revisar puerto 12", "asset_id": activo_id},
    )
    assert respuesta.status_code == 302
    with app.app_context():
        orden_id = WorkOrder.query.one().id
    assert respuesta.headers["Location"] == f"/ordenes/{orden_id}"
    detalle = cliente.get(f"/ordenes/{orden_id}")
    assert detalle.status_code == 200
    assert "Cambiar patch panel" in texto(detalle)


def test_orden_con_datos_invalidos_no_se_crea(app, cliente, crear_usuario, crear_activo, iniciar_sesion):
    crear_usuario("ana")
    activo_id = crear_activo()
    iniciar_sesion("ana")
    respuesta = cliente.post(
        "/ordenes/nueva",
        data={"title": "", "description": "Sin título", "asset_id": activo_id},
    )
    assert respuesta.status_code == 200
    with app.app_context():
        assert WorkOrder.query.count() == 0


def test_operador_no_ve_ordenes_de_otro(cliente, crear_usuario, crear_orden, iniciar_sesion):
    ana = crear_usuario("ana")
    crear_usuario("beto")
    orden_id = crear_orden("Orden privada de ana", ana)
    iniciar_sesion("beto")
    assert cliente.get(f"/ordenes/{orden_id}").status_code == 404
    assert "Orden privada de ana" not in texto(cliente.get("/ordenes"))


def test_ingeniero_ve_solo_las_ordenes_asignadas(cliente, crear_usuario, crear_orden, iniciar_sesion):
    ana = crear_usuario("ana")
    ing1 = crear_usuario("ing1", "ingeniero")
    crear_usuario("ing2", "ingeniero")
    orden_id = crear_orden("Orden para ing1", ana, ing1)
    iniciar_sesion("ing2")
    assert cliente.get(f"/ordenes/{orden_id}").status_code == 404


def test_ingeniero_asignado_si_la_ve(cliente, crear_usuario, crear_orden, iniciar_sesion):
    ana = crear_usuario("ana")
    ing1 = crear_usuario("ing1", "ingeniero")
    orden_id = crear_orden("Orden para ing1", ana, ing1)
    iniciar_sesion("ing1")
    assert cliente.get(f"/ordenes/{orden_id}").status_code == 200


def test_administrador_ve_todas_las_ordenes(cliente, crear_usuario, crear_orden, iniciar_sesion):
    ana = crear_usuario("ana")
    crear_usuario("admin", "administrador")
    orden_id = crear_orden("Orden de ana", ana)
    iniciar_sesion("admin")
    assert cliente.get(f"/ordenes/{orden_id}").status_code == 200
    assert "Orden de ana" in texto(cliente.get("/ordenes"))


# ---------- Errores sin detalles ----------


def test_pagina_inexistente_muestra_error_generico(cliente, crear_usuario, iniciar_sesion):
    crear_usuario("ana")
    iniciar_sesion("ana")
    respuesta = cliente.get("/no-existe")
    assert respuesta.status_code == 404
    assert "Traceback" not in texto(respuesta)