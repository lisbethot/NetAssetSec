from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from . import db
from .auth import registrar
from .forms import OrdenForm
from .models import Asset, User, WorkOrder
from .security import roles_required

bp = Blueprint("main", __name__)


def ordenes_visibles():
    """Solo las órdenes que este usuario tiene derecho a ver."""
    consulta = WorkOrder.query
    if current_user.role == "operador":
        consulta = consulta.filter_by(created_by_id=current_user.id)
    elif current_user.role == "ingeniero":
        consulta = consulta.filter_by(assigned_to_id=current_user.id)
    return consulta


def orden_o_404(orden_id):
    orden = ordenes_visibles().filter_by(id=orden_id).first()
    if orden is None:
        abort(404)
    return orden


@bp.route("/")
@login_required
def index():
    return render_template("index.html")


@bp.route("/ordenes")
@login_required
def ordenes():
    lista = ordenes_visibles().order_by(WorkOrder.id.desc()).all()
    activos = {a.id: a.name for a in Asset.query.all()}
    return render_template("ordenes.html", ordenes=lista, activos=activos)


@bp.route("/ordenes/nueva", methods=["GET", "POST"])
@roles_required("operador", "administrador")
def orden_nueva():
    form = OrdenForm()
    form.asset_id.choices = [(a.id, f"{a.name} ({a.location})") for a in Asset.query.order_by(Asset.name)]
    if form.validate_on_submit():
        orden = WorkOrder(
            title=form.title.data,
            description=form.description.data,
            asset_id=form.asset_id.data,
            created_by_id=current_user.id,
        )
        db.session.add(orden)
        db.session.commit()
        registrar("orden_creada", detail=f"orden {orden.id}", user_id=current_user.id)
        flash("Orden creada.", "ok")
        return redirect(url_for("main.orden_detalle", orden_id=orden.id))
    return render_template("orden_nueva.html", form=form)


@bp.route("/ordenes/<int:orden_id>")
@login_required
def orden_detalle(orden_id):
    orden = orden_o_404(orden_id)
    activo = db.session.get(Asset, orden.asset_id) if orden.asset_id else None
    creador = db.session.get(User, orden.created_by_id)
    return render_template("orden_detalle.html", orden=orden, activo=activo, creador=creador)


@bp.app_errorhandler(403)
def prohibido(e):
    return render_template("error.html", codigo=403, mensaje="No tienes permiso para ver esta página."), 403


@bp.app_errorhandler(404)
def no_encontrado(e):
    return render_template("error.html", codigo=404, mensaje="No encontramos lo que buscas."), 404


@bp.app_errorhandler(429)
def demasiados(e):
    return render_template("error.html", codigo=429, mensaje="Demasiados intentos. Espera un minuto e inténtalo de nuevo."), 429


@bp.app_errorhandler(500)
def error_interno(e):
    db.session.rollback()
    return render_template("error.html", codigo=500, mensaje="Ocurrió un error. Inténtalo más tarde."), 500