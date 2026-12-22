import json
from getpass import getpass
from pathlib import Path

from app import create_app, db
from app.models import Asset, User

app = create_app()


def pedir_clave(nombre):
    while True:
        clave = getpass(f"Contraseña para {nombre} (mínimo 12 caracteres): ")
        if len(clave) < 12:
            print("Es muy corta, intenta de nuevo.")
            continue
        if clave != getpass("Repite la contraseña: "):
            print("No coinciden, intenta de nuevo.")
            continue
        return clave


with app.app_context():
    for nombre, rol in (("admin", "administrador"), ("ingeniero1", "ingeniero")):
        if User.query.filter_by(username=nombre).first():
            print(f"{nombre} ya existe, se omite.")
            continue
        usuario = User(username=nombre, role=rol)
        usuario.set_password(pedir_clave(nombre))
        db.session.add(usuario)
        db.session.commit()
        print(f"Creado {nombre} ({rol})")

    if Asset.query.count() == 0:
        ingeniero = User.query.filter_by(username="ingeniero1").first()
        datos = json.loads(Path(__file__).with_name("datos_ejemplo.json").read_text(encoding="utf-8"))
        for d in datos:
            db.session.add(Asset(name=d["nombre"], asset_type=d["tipo"], mgmt_ip=d["ip"], location=d["lugar"], assigned_to_id=ingeniero.id))
        db.session.commit()
        print("Activos de ejemplo creados (datos ficticios).")
