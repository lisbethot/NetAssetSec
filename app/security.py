from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def roles_required(*roles):
    """Deja pasar solo a los roles indicados. Cualquier otro recibe 403."""

    def decorador(vista):
        @wraps(vista)
        @login_required
        def envoltura(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador