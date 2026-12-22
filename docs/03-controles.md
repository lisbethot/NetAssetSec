# Check 3 — Controles de seguridad implementados

Cada control tiene un enlace permanente (permalink) a las líneas de código que lo implementan.

| Control | Amenaza que cubre | Qué se ve en el código | Enlace |
|---|---|---|---|
| Contraseñas con Argon2id y sal | T12 | `models.py`: `ph = PasswordHasher()` y los métodos `set_password` y `check_password` | ENLACE |
| Cookie de sesión HttpOnly, Secure y SameSite, con caducidad de 30 min | T2 | `__init__.py`: el bloque `app.config.update(...)` | ENLACE |
| Secreto solo en variable de entorno; la app no arranca sin él | T10 | `__init__.py`: `secret = os.environ.get("SECRET_KEY")` y el `raise` | ENLACE |
| Límite de 5 intentos por minuto en el login | T1, H5 | `auth.py`: `@limiter.limit("5 per minute", ...)` sobre `login` | ENLACE |
| Mensaje genérico, sin revelar si el usuario existe | T3 | `auth.py`: `contrasena_valida` y el `flash("Usuario o contraseña incorrectos.")` | ENLACE |
| Sesión nueva al entrar y cierre de sesión real | T2 | `auth.py`: `session.clear()` en `login` y la función `logout` | ENLACE |
| Protección CSRF en formularios | T5, H7 | `__init__.py`: `csrf = CSRFProtect()`; `base.html`: token en el cierre de sesión | ENLACE |
| Validación de entradas | T4 | `forms.py`: los validadores de `LoginForm`, `RegisterForm` y `OrdenForm` | ENLACE |
| Consultas con ORM, sin SQL armado a mano | T4, H2 | `routes.py`: `ordenes_visibles` y `orden_o_404` | ENLACE |
| Control de acceso por rol | T15 | `security.py`: `roles_required` | ENLACE |
| Control de acceso por objeto (un operador no ve órdenes ajenas) | T6, H4 | `routes.py`: `ordenes_visibles` y `orden_o_404` | ENLACE |
| Sin mass assignment: el rol no viene del formulario | T16, H3 | `auth.py`: `User(username=..., role="operador")` en `register` | ENLACE |
| Errores genéricos, sin detalles internos | T9, H8 | `routes.py`: los `@bp.app_errorhandler` | ENLACE |
| Bitácora de auditoría | T7 | `auth.py`: función `registrar`; `models.py`: clase `AuditLog` | ENLACE |

## Pruebas realizadas

- Bloqueo tras 5 intentos fallidos (error 429): ![429](evidencias/429.png)
- Un operador no puede ver una orden ajena (error 404): ![404](evidencias/404.png)
- Un ingeniero no puede crear órdenes (error 403): ![403](evidencias/403.png)