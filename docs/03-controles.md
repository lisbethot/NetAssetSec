# Check 3 — Controles de seguridad implementados

Cada control tiene un enlace permanente (permalink) a las líneas de código que lo implementan.

| Control | Amenaza que cubre | Qué se ve en el código | Enlace |
|---|---|---|---|
| Contraseñas con Argon2id y sal | T12 | `models.py`: métodos `set_password` y `check_password` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/models.py#L24-L31) |
| Cookie de sesión HttpOnly, Secure y SameSite, con caducidad de 30 min | T2 | `__init__.py`: bloque `app.config.update(...)` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/__init__.py#L31-L39) |
| Secreto solo en variable de entorno; la app no arranca sin él | T10 | `__init__.py`: lectura de `SECRET_KEY` y el `raise` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/__init__.py#L27-L29) |
| Límite de 5 intentos por minuto en el login | T1, H5 | `auth.py`: `@limiter.limit("5 per minute", ...)` sobre `login` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/auth.py#L40-L42) |
| Mensaje genérico, sin revelar si el usuario existe | T3 | `auth.py`: función `contrasena_valida` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/auth.py#L23-L30) |
| Sesión nueva al entrar y cierre de sesión real | T2 | `auth.py`: función `logout` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/auth.py#L88-L95) |
| Protección CSRF en formularios | T5, H7 | `__init__.py`: `csrf.init_app(app)` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/__init__.py#L45) |
| Validación de entradas | T4 | `forms.py`: validadores de los tres formularios | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/forms.py#L6-L33) |
| Consultas con ORM, sin SQL armado a mano | T4, H2 | `routes.py`: `ordenes_visibles` y `orden_o_404` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/routes.py#L13-L27) |
| Control de acceso por rol | T15 | `security.py`: `roles_required` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/security.py#L7-L20) |
| Control de acceso por objeto (un operador no ve órdenes ajenas) | T6, H4 | `routes.py`: `ordenes_visibles` y `orden_o_404` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/routes.py#L13-L27) |
| Sin mass assignment: el rol no viene del formulario | T16, H3 | `auth.py`: creación del usuario con `role="operador"` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/auth.py#L71) |
| Errores genéricos, sin detalles internos | T9, H8 | `routes.py`: los `@bp.app_errorhandler` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/routes.py#L73-L91) |
| Bitácora de auditoría | T7 | `auth.py`: función `registrar` | [ver código](https://github.com/lisbethot/NetAssetSec/blob/6c636a0/app/auth.py#L18-L20) |

## Pruebas realizadas

- Bloqueo tras 5 intentos fallidos (error 429): ![429](evidencias/429.png)
- Un operador no puede ver una orden ajena (error 404): ![404](evidencias/404.png)
- Un ingeniero no puede crear órdenes (error 403): ![403](evidencias/403.png)