
from argon2.exceptions import VerificationError
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError

from . import db, limiter
from .forms import LoginForm, RegisterForm
from .models import AuditLog, User, ph

bp = Blueprint("auth", __name__)

# Hash falso para gastar el mismo tiempo cuando el usuario no existe
HASH_FALSO = ph.hash("contrasena-que-nadie-usa")



def registrar(action, detail=None, user_id=None):
    db.session.add(AuditLog(
        user_id=user_id,
        action=action,
        detail=detail,
        ip=request.remote_addr
    ))
    db.session.commit()

    current_app.logger.warning(
        "Evento de auditoria: accion=%s usuario_id=%s",
        action,
        user_id
    )


def contrasena_valida(user, password):
    if user is None:
        try:
            ph.verify(HASH_FALSO, password)
        except VerificationError:
            pass
        return False
    return user.check_password(password)


# Páginas a las que se puede volver después de iniciar sesión.
# El valor de ?next= solo se usa para buscar aquí, nunca se pasa a redirect().
DESTINOS_PERMITIDOS = {
    "/": "main.index",
    "/ordenes": "main.ordenes",
    "/ordenes/nueva": "main.orden_nueva",
}


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if contrasena_valida(user, form.password.data):
            session.clear()
            login_user(user)
            session.permanent = True
            registrar("login_ok", user_id=user.id)
            destino = DESTINOS_PERMITIDOS.get(request.args.get("next"), "main.index")
            return redirect(url_for(destino))

        registrar("login_fallido", detail=form.username.data[:40])
        flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html", form=form)


@bp.route("/register", methods=["GET", "POST"])
@limiter.limit("10 per hour", methods=["POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, role="operador")
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Ese nombre de usuario no está disponible.", "error")
            return render_template("register.html", form=form)

        registrar("registro", user_id=user.id)
        flash("Cuenta creada. Ya puedes iniciar sesión.", "ok")
        return redirect(url_for("auth.login"))

    return render_template("register.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    registrar("logout", user_id=current_user.id)
    logout_user()
    session.clear()
    flash("Cerraste sesión.", "ok")
    return redirect(url_for("auth.login"))