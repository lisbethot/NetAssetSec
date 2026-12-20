[02-analisis-de-vulnerabilidades (1).md](https://github.com/user-attachments/files/36624294/02-analisis-de-vulnerabilidades.1.md)
# Check 2 — Análisis de vulnerabilidades: NetAssetSec

Este análisis se hace en la etapa de diseño, antes y durante la construcción. Por eso los hallazgos son **riesgos anticipados**: describen cómo se podría atacar NetAssetSec si el control correspondiente faltara o estuviera mal implementado. Los puntajes CVSS se calcularon con la especificación CVSS v3.1 y se pueden verificar en la calculadora de FIRST (first.org/cvss/calculator/3.1). Las amenazas T1 a T18 son las del documento `01-modelo-de-amenazas.md`.

## 1. Revisión contra el OWASP Top 10:2025

| Categoría | ¿Aplica? | Cómo podría explotarse en NetAssetSec | Control que lo previene |
|---|---|---|---|
| **A01 Broken Access Control** | Sí | Un operador cambia el ID en la URL (`/ordenes/17`) y ve o edita una orden ajena (IDOR); un operador entra a rutas de administración; CSRF sobre acciones autenticadas. | Autorización en el servidor por rol y por objeto, denegar por defecto, tokens CSRF, SameSite en la cookie. (T5, T6, T15) |
| **A02 Security Misconfiguration** | Sí | Modo debug de Flask encendido en producción, cabeceras de seguridad ausentes, secretos con valores por defecto. | Debug apagado, variables de entorno, cabeceras de seguridad, solo HTTPS en Render. (T9, T10) |
| **A03 Software Supply Chain Failures** | Sí | Una dependencia de Python vulnerable o un paquete inventado por un agente de IA (slopsquatting); una acción de GitHub alterada. | `pip-audit`, Dependabot, Trivy, SBOM, Actions fijadas por SHA, verificar cada paquete sugerido por IA. (T17, T18) |
| **A04 Cryptographic Failures** | Sí | Contraseñas con hash débil, cookie de sesión sin `Secure` viajando en claro, credenciales de equipos guardadas sin proteger. | Argon2id con sal, HTTPS obligatorio, campo de credenciales de equipos cifrado o no almacenado. (T11, T12) |
| **A05 Injection** | Sí | SQL armado con texto en el buscador de activos; contenido malicioso en comentarios de órdenes (XSS almacenado). | ORM o consultas parametrizadas, validación de entradas, escape automático de Jinja2. (T4) |
| **A06 Insecure Design** | Sí | Mass assignment: el formulario de perfil acepta el campo `role`; falta de límites de negocio (por ejemplo, órdenes ilimitadas). | Modelo de amenazas previo, lista blanca de campos editables, límites y paginación. (T14, T16) |
| **A07 Authentication Failures** | Sí | Fuerza bruta o credential stuffing en el login; enumeración de usuarios; sesión que no se invalida al cerrar. | Límite de 5 intentos por minuto, mensajes genéricos, cierre de sesión real, expiración corta. (T1, T2, T3) |
| **A08 Software or Data Integrity Failures** | Sí | Un cambio no revisado llega a producción; el pipeline despliega una imagen distinta de la aprobada. | Ruleset en `main`, PR aprobado por otro integrante, el pipeline despliega la imagen exacta aprobada. (T17, T18) |
| **A09 Security Logging and Alerting Failures** | Sí | Un ataque de fuerza bruta no deja rastro; un usuario niega una acción; los logs se pueden alterar. | Bitácora de auditoría de solo escritura, registro de eventos de seguridad sin datos sensibles, alertas por correo. (T7, T8) |
| **A10 Mishandling of Exceptional Conditions** | Sí | Un error no controlado muestra la traza interna o deja la aplicación en un estado inseguro (falla abierta: si falla la verificación del rol, se permite el acceso). | Manejadores de error globales, páginas genéricas, falla cerrada (denegar ante cualquier excepción). (T9) |

## 2. Hallazgos concretos con CWE y CVSS

| ID | Hallazgo | OWASP | CWE | Vector CVSS v3.1 | Puntaje | Severidad |
|---|---|---|---|---|---|---|
| H1 | Modo debug activo en producción: la consola de Werkzeug permite ejecutar código en el servidor. | A02 | CWE-489 | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | **9.8** | Crítica |
| H2 | Inyección SQL en el buscador de activos por concatenar texto en la consulta. | A05 | CWE-89 | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | **8.8** | Alta |
| H3 | Mass assignment: un operador envía `role=admin` en el formulario y se asigna a sí mismo el rol de administrador. | A06 | CWE-915 | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | **8.8** | Alta |
| H4 | IDOR en órdenes de mantenimiento: cambiar el ID en la URL permite ver y modificar órdenes de otros usuarios. | A01 | CWE-639 | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:N` | **8.1** | Alta |
| H5 | Login sin límite de intentos: permite fuerza bruta y credential stuffing. | A07 | CWE-307 | `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N` | **7.4** | Alta |
| H6 | Dependencia de Python con una vulnerabilidad conocida (ejemplo representativo; el puntaje real se toma del CVE concreto). | A03 | CWE-1395 | `AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:L/A:L` | **7.3** | Alta |
| H7 | Sin protección CSRF: un sitio externo hace que un ingeniero autenticado cierre o modifique una orden sin saberlo. | A01 | CWE-352 | `AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:H/A:N` | **6.5** | Media |
| H8 | Mensajes de error detallados: la aplicación muestra trazas y rutas internas al usuario. | A10 | CWE-209 | `AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N` | **5.3** | Media |

### Detalle de los hallazgos

**H1 — Modo debug activo (CWE-489).** Flask con `debug=True` expone la consola interactiva de Werkzeug. Se explota desde la red, sin credenciales ni interacción de usuario, y da control total del servidor. *Corrección:* `FLASK_DEBUG` apagado en producción, configuración por variables de entorno, verificación en el pipeline.

**H2 — Inyección SQL (CWE-89).** Una consulta como `"SELECT * FROM activos WHERE nombre LIKE '%" + q + "%'"` permite modificar la lógica de la consulta. Requiere sesión (PR:L). *Corrección:* SQLAlchemy con parámetros enlazados, validación de entradas.

**H3 — Mass assignment (CWE-915).** Si el servidor asigna todos los campos del formulario al objeto de usuario, un campo extra `role=admin` eleva privilegios. *Corrección:* lista blanca de campos editables; el rol solo lo cambia el administrador.

**H4 — IDOR (CWE-639).** El servidor busca la orden por ID sin comprobar que pertenece al usuario. Compromete confidencialidad e integridad. *Corrección:* filtrar siempre por propietario o rol en el servidor y responder 404 si no corresponde.

**H5 — Sin límite de intentos (CWE-307).** Con contraseñas débiles, un script prueba combinaciones hasta acertar. La complejidad se marca como alta (AC:H) porque depende de que existan contraseñas adivinables. *Corrección:* Flask-Limiter (5 intentos por minuto), mensaje genérico, política de contraseñas, registro de intentos fallidos.

**H6 — Dependencia vulnerable (CWE-1395).** Una librería desactualizada hereda sus CVE. *Corrección:* `pip-audit` y Dependabot en el pipeline, fijar versiones, verificar que cada paquete sugerido por un agente de IA exista y sea el oficial.

**H7 — CSRF (CWE-352).** Con cookie de sesión y sin token, el navegador de la víctima envía la petición autenticada. Requiere interacción de la víctima (UI:R). *Corrección:* Flask-WTF con token en todos los formularios, cookie SameSite=Lax.

**H8 — Errores con detalles internos (CWE-209).** Una excepción no controlada revela rutas, versiones y consultas. Facilita ataques posteriores. *Corrección:* manejadores globales de error, páginas genéricas, detalles solo en logs internos.

## 3. Priorización: qué se corrige primero y por qué

| Orden | Hallazgo | Justificación |
|---|---|---|
| 1 | H1 Debug activo | Puntaje más alto, no requiere autenticación y se corrige con una sola línea de configuración. Es la mayor ganancia con menor esfuerzo. |
| 2 | H2 Inyección SQL | Compromete todos los datos y se previene desde el inicio usando el ORM. |
| 3 | H3 Mass assignment | Rompe el modelo de roles: cualquiera se vuelve administrador. |
| 4 | H4 IDOR | Es el riesgo más probable en una app con roles y objetos por usuario, y el requisito del curso lo exige explícitamente. |
| 5 | H5 Fuerza bruta | La puerta de entrada de la aplicación; además es el escenario que se simulará en el Check 7. |
| 6 | H7 CSRF | Impacto medio, se resuelve con una librería estándar. |
| 7 | H6 Dependencias | Se vigila de forma continua con Dependabot y `pip-audit` desde el pipeline (Check 5). |
| 8 | H8 Errores detallados | Menor impacto directo; se cierra junto con la configuración de producción. |

**Criterio:** primero lo que combina mayor puntaje CVSS, menor esfuerzo de corrección y mayor probabilidad de ocurrir en esta aplicación. Los hallazgos H1 a H5 deben quedar cerrados antes de cerrar el Check 3.
