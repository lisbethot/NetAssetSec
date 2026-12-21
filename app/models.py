from datetime import datetime, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from flask_login import UserMixin

from . import db, login_manager

ph = PasswordHasher()

ROLES = ("operador", "ingeniero", "administrador")


def ahora():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="operador")

    def set_password(self, password):
        self.password_hash = ph.hash(password)

    def check_password(self, password):
        try:
            return ph.verify(self.password_hash, password)
        except (VerificationError, InvalidHashError):
            return False


class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    asset_type = db.Column(db.String(30), nullable=False)
    mgmt_ip = db.Column(db.String(45), nullable=False)
    location = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="activo")
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class WorkOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="abierta")
    created_by_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    asset_id = db.Column(db.Integer, db.ForeignKey("asset.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=ahora)


class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    action = db.Column(db.String(60), nullable=False)
    detail = db.Column(db.String(200), nullable=True)
    ip = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=ahora)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))