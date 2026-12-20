# Check 1 — Propuesta y modelo de amenazas: NetAssetSec

## 1. Descripción de la aplicación

**NetAssetSec** es una aplicación web para gestionar el inventario de activos de red (switches, routers, firewalls, access points) y sus órdenes de mantenimiento. Permite registrar activos, abrir y dar seguimiento a órdenes, y auditar quién hizo qué. Todos los datos son **ficticios**.

**Stack:** Python + Flask, SQLAlchemy, base de datos relacional, contenedor Docker, desplegado en Render.

### Roles

| Rol | Permisos |
|---|---|
| Operador | Ve activos y crea órdenes de mantenimiento propias. Solo ve y edita sus propias órdenes. |
| Ingeniero de red | Ve todos los activos, edita activos asignados a él, atiende y cierra las órdenes que le asignan. No ve órdenes ni activos de otros ingenieros que no le fueron asignados. |
| Administrador | Gestiona usuarios y roles, asigna activos y órdenes, consulta la bitácora de auditoría. |

### Datos que maneja

- Credenciales de usuarios (hash de contraseña, rol).
- Inventario: nombre, tipo, IP de gestión, ubicación, estado.
- Credenciales de gestión de equipos (campo sensible, solo ficticio).
- Órdenes de mantenimiento y comentarios.
- Bitácora de auditoría.

## 2. Activos y criticidad

| ID | Activo | Tipo | Criticidad | Justificación |
|---|---|---|---|---|
| A1 | Hashes de contraseñas | Dato | Alta | Su exposición permite ataques offline y toma de cuentas. |
| A2 | Cookie de sesión | Credencial | Alta | Su robo equivale a suplantar al usuario. |
| A3 | Credenciales de gestión de equipos | Dato | Alta | Dan acceso al equipamiento de red. |
| A4 | Inventario de activos (IPs, ubicación) | Dato | Media | Facilita el reconocimiento previo a un ataque. |
| A5 | Órdenes de mantenimiento | Dato | Media | Su alteración afecta la operación. |
| A6 | Bitácora de auditoría | Dato | Alta | Es la evidencia para detectar y responder a incidentes. |
| A7 | Variables de entorno (SECRET_KEY, DB URL) | Secreto | Alta | Comprometen toda la aplicación. |
| A8 | Servidor de aplicación (contenedor) | Componente | Alta | Ejecuta toda la lógica de negocio. |
| A9 | Base de datos | Componente | Alta | Almacena todos los datos anteriores. |
| A10 | Repositorio y pipeline CI/CD | Componente | Alta | Un cambio malicioso llega directo a producción. |

## 3. Diagrama de flujo de datos (DFD)
![DFD](dfd.png)

Fronteras de confianza: **TB1** entre Internet y la aplicación (HTTPS), **TB2** entre la aplicación y la base de datos, **TB3** entre el repositorio/CI y el entorno de producción.

```mermaid
flowchart LR
    subgraph Internet["Zona no confiable"]
        U1[Operador]
        U2[Ingeniero de red]
        U3[Administrador]
    end

    subgraph Render["Zona de la aplicación (Render, HTTPS)"]
        APP((Aplicación Flask<br/>auth, roles, lógica))
        LOG[(Bitácora / logs)]
    end

    subgraph Datos["Zona de datos"]
        DB[(Base de datos)]
    end

    subgraph CI["Zona de entrega"]
        REPO[Repositorio GitHub]
        PIPE[Pipeline CI/CD]
    end

    U1 -- "1. login / órdenes (TB1)" --> APP
    U2 -- "2. activos / órdenes (TB1)" --> APP
    U3 -- "3. usuarios / roles (TB1)" --> APP
    APP -- "4. consultas parametrizadas (TB2)" --> DB
    APP -- "5. eventos de seguridad" --> LOG
    REPO -- "6. commit / PR" --> PIPE
    PIPE -- "7. imagen aprobada (TB3)" --> APP
```

> **Para la entrega:** exporta este diagrama como imagen (PNG) a `docs/evidencias/dfd.png` y enlázala aquí con `![DFD](evidencias/dfd.png)`. Puedes renderizarlo en mermaid.live.

## 4. Matriz STRIDE

| # | Categoría | Amenaza | Activo | Mitigación |
|---|---|---|---|---|
| T1 | Spoofing | Fuerza bruta o credential stuffing contra el login. | A1, A2 | Límite de 5 intentos por minuto, bloqueo temporal, registro de intentos fallidos. |
| T2 | Spoofing | Robo o fijación de la cookie de sesión. | A2 | Cookie HttpOnly, Secure y SameSite=Lax; regenerar sesión al iniciar; expiración corta. |
| T3 | Spoofing | Enumeración de usuarios por mensajes de error distintos. | A1 | Mensaje genérico idéntico ante usuario o contraseña inválidos. |
| T4 | Tampering | Inyección SQL en búsquedas y formularios. | A4, A5, A9 | ORM / consultas parametrizadas; validación de entradas. |
| T5 | Tampering | CSRF para ejecutar acciones en nombre de un usuario autenticado. | A5 | Tokens CSRF en todos los formularios y SameSite en la cookie. |
| T6 | Tampering | Un operador cambia un ID en la URL y modifica una orden ajena (IDOR). | A5 | Control de acceso en el servidor, por rol y por objeto. |
| T7 | Repudiation | Un usuario niega haber cerrado o modificado una orden. | A6 | Bitácora de auditoría con usuario, acción y fecha, sin permiso de edición ni borrado. |
| T8 | Repudiation | Alteración de logs para borrar rastros. | A6 | Logs de solo escritura, fuera del alcance de los roles de la app. |
| T9 | Information Disclosure | Trazas de error y detalles internos expuestos al usuario. | A7, A8 | Debug apagado; páginas de error genéricas; detalles solo en logs internos. |
| T10 | Information Disclosure | Secretos publicados en el repositorio. | A7, A10 | Secretos solo en variables de entorno; Gitleaks en el pipeline; `.env` en `.gitignore`. |
| T11 | Information Disclosure | Exposición de credenciales de gestión de equipos. | A3 | Solo visibles al ingeniero asignado y al administrador; nunca registradas en logs. |
| T12 | Information Disclosure | Contraseñas con hash débil expuestas por fuga de la base. | A1 | Argon2id (o bcrypt) con sal por usuario. |
| T13 | Denial of Service | Inundación de peticiones al login o a la API. | A8 | Rate limiting, límites de tamaño de petición, `/health` monitoreado. |
| T14 | Denial of Service | Cargas o consultas costosas sin paginación. | A9 | Paginación obligatoria y límites de resultados. |
| T15 | Elevation of Privilege | Un operador accede a rutas de administración. | A1, A5 | Decoradores de rol en el servidor; denegar por defecto; pruebas por rol. |
| T16 | Elevation of Privilege | Mass assignment: el usuario envía `role=admin` en un formulario. | A1 | Lista blanca de campos editables; el rol solo lo cambia el administrador. |
| T17 | Elevation of Privilege | Dependencia o imagen comprometida que llega a producción. | A10 | Auditoría de dependencias, Trivy, Dependabot, contenedor sin root, Actions fijadas por SHA. |
| T18 | Tampering | Cambio no revisado en `main` que introduce código malicioso. | A10 | Ruleset en `main`, PR aprobado por otro integrante, CODEOWNERS. |

**Cobertura:** 18 amenazas (mínimo pedido: 12), con al menos dos por cada una de las seis categorías de STRIDE: Spoofing 3, Tampering 4, Repudiation 2, Information Disclosure 4, Denial of Service 2, Elevation of Privilege 3.

## 5. Siguiente paso

Las mitigaciones de esta matriz son la lista de tareas del Check 3 (Desarrollo seguro).
