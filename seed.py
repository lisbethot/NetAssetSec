import getpass

from app import create_app, db
from app.models import Asset, User

app = create_app()


def pedir_clave(usuario):
    while True:
        clave = getpass.getpass(f"Contraseña para {usuario} (mínimo 12 caracteres): ")
        if len(clave) >= 12:
            return clave
        print("Muy corta, intenta de nuevo.")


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
        datos = [
            ("SW-CORE-01", "switch", "10.10.0.2", "Sala de servidores"),
            ("RT-BORDE-01", "router", "10.10.0.1", "Sala de servidores"),
            ("FW-PERIM-01", "firewall", "10.10.0.254", "Sala de servidores"),
            ("AP-PISO2-01", "access point", "10.10.2.10", "Piso 2"),
            ("SW-ACC-03", "switch", "10.10.3.2", "Piso 3"),
        ]
        for nombre, tipo, ip, lugar in datos:
            db.session.add(Asset(name=nombre, asset_type=tipo, mgmt_ip=ip, location=lugar, assigned_to_id=ingeniero.id))
        db.session.commit()
        print("Activos de ejemplo creados (datos ficticios).")