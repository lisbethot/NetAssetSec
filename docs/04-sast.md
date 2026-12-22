# Check 4: análisis estático (SAST)

Proyecto en SonarQube Cloud (público): https://sonarcloud.io/summary/new_code?id=lisbethot_NetAssetSec&branch=main

## Cómo lo configuramos

Conectamos el repositorio NetAssetSec a SonarQube Cloud con el plan gratuito, porque el repo es público. Usamos el análisis automático: Sonar analiza solo cada vez que subimos un commit a `main`, así que no hubo que guardar ningún token ni secreto. El Quality Gate es el que viene por defecto, "Sonar way". No desactivamos reglas ni excluimos archivos para que pasara.

## Qué encontró la primera vez

El primer análisis (commit `4241cb2`, 526 líneas de código) dio 6 hallazgos, todos de seguridad, y calificación E en Security. Reliability y Maintainability salieron en A.

| # | Archivo y línea | Hallazgo | Severidad |
|---|---|---|---|
| 1 | `app/auth.py` L55 | Open redirect por el parámetro `next` del login | Blocker |
| 2 | `seed.py` L31 | IP escrita en el código (`10.10.0.2`) | Low |
| 3 | `seed.py` L32 | IP escrita en el código (`10.10.0.1`) | Low |
| 4 | `seed.py` L33 | IP escrita en el código (`10.10.0.254`) | Low |
| 5 | `seed.py` L34 | IP escrita en el código (`10.10.2.10`) | Low |
| 6 | `seed.py` L35 | IP escrita en el código (`10.10.3.2`) | Low |

Capturas del antes:

![Hallazgos, parte 1](evidencias/sonar-antes-1.png)

![Hallazgos, parte 2](evidencias/sonar-antes-2.png)

## Hallazgos corregidos

Corregimos los seis. Aquí detallamos tres, cada uno con su antes y su después.

### Hallazgo 1: open redirect en el login (Blocker)

**Qué pasaba.** Después de iniciar sesión, la app lee el parámetro `?next=` de la URL para devolver al usuario a la página que pedía. Teníamos una función, `destino_seguro`, que revisaba que fuera una ruta interna. Aun así Sonar lo marcó, porque el valor que viene de la URL llegaba directo a `redirect()` y la herramienta no puede comprobar que la validación sea suficiente. Un enlace armado como `/login?next=https://sitio-malicioso.com` es el ataque clásico de este tipo.

**Antes** (`app/auth.py`):

```python
destino = request.args.get("next")
return redirect(destino if destino_seguro(destino) else url_for("main.index"))
```

**Después** (commit [`6f188a7`](https://github.com/lisbethot/NetAssetSec/commit/6f188a7)):

```python
DESTINOS_PERMITIDOS = {
    "/": "main.index",
    "/ordenes": "main.ordenes",
    "/ordenes/nueva": "main.orden_nueva",
}

# dentro de login():
destino = DESTINOS_PERMITIDOS.get(request.args.get("next"), "main.index")
return redirect(url_for(destino))
```

Ahora el texto que llega por la URL solo sirve para buscar en una lista fija de páginas nuestras. Si no está en la lista, el usuario va al inicio. Lo que escribe el usuario nunca llega a `redirect()`. Eliminamos `destino_seguro` y su import, porque ya no se usaban.

**Lo que cuesta.** Si alguien entra directo a `/ordenes/5` sin sesión, después de iniciar sesión llega al inicio y no a esa orden. Lo aceptamos a cambio de que el redireccionamiento sea comprobable.

**Cómo lo probamos.** Con sesión cerrada, abrir `/ordenes/nueva` manda al login y, al entrar, vuelve a `/ordenes/nueva`. Con `/login?next=https://ejemplo.com`, al entrar la app deja al usuario en su propia página de inicio.

![Login con next externo, después del arreglo](evidencias/redirect-despues.png)

### Hallazgo 2: IP `10.10.0.2` escrita en el código

**Qué pasaba.** El script `seed.py` crea los activos de ejemplo con sus IPs escritas dentro del código. Son direcciones privadas inventadas, y el riesgo real es bajo. Pero Sonar pide revisar cualquier IP fija, porque en un sistema real una dirección escrita en el código termina en producción sin que nadie la cambie.

**Antes** (`seed.py`, líneas 29 a 37):

```python
datos = [
    ("SW-CORE-01", "switch", "10.10.0.2", "Sala de servidores"),
    ("RT-BORDE-01", "router", "10.10.0.1", "Sala de servidores"),
    ("FW-PERIM-01", "firewall", "10.10.0.254", "Sala de servidores"),
    ("AP-PISO2-01", "access point", "10.10.2.10", "Piso 2"),
    ("SW-ACC-03", "switch", "10.10.3.2", "Piso 3"),
]
for nombre, tipo, ip, lugar in datos:
    db.session.add(Asset(name=nombre, asset_type=tipo, mgmt_ip=ip, location=lugar, assigned_to_id=ingeniero.id))
```

**Después** (commit [`9a4f5aa`](https://github.com/lisbethot/NetAssetSec/commit/9a4f5aa)). Los datos de ejemplo pasaron a `datos_ejemplo.json` y el script solo los lee:

```python
datos = json.loads(Path(__file__).with_name("datos_ejemplo.json").read_text(encoding="utf-8"))
for d in datos:
    db.session.add(Asset(name=d["nombre"], asset_type=d["tipo"], mgmt_ip=d["ip"], location=d["lugar"], assigned_to_id=ingeniero.id))
```

Con esto separamos los datos del código: cambiar un dato de ejemplo ya no obliga a tocar la lógica del script.

### Hallazgo 3: IP `10.10.0.1` escrita en el código

Mismo caso, línea 32 de `seed.py`. Se resolvió con el mismo cambio del hallazgo 2: la IP ya no está en el código sino en `datos_ejemplo.json`. Los hallazgos 4, 5 y 6 (`10.10.0.254`, `10.10.2.10` y `10.10.3.2`) también se resolvieron con ese cambio.

Probamos el script con una base de datos temporal: pidió las contraseñas, creó los dos usuarios y los cinco activos, y después borramos esa base de prueba.

## Hotspots de seguridad

Sonar ya no los lista aparte: ahora los muestra dentro de los issues, con la etiqueta `former-hotspot`. Los cinco hallazgos de las IPs eran de ese tipo. Ninguno lo marcamos como "seguro" para quitarlo de la lista; los corregimos. Al final no queda ningún hotspot pendiente de revisar (0 hotspots), y la cuenta de "Accepted issues" también es 0.

## Resultado después de corregir

Reanálisis con el commit `0a8cb17`: Security en 0 issues con calificación A, Reliability y Maintainability siguen en A, y el Quality Gate "Sonar way" pasa (**Passed**).

![Overall Code después de corregir](evidencias/sonar-despues.png)

![Quality Gate en verde](evidencias/sonar-quality-gate.png)

## Lo que esta herramienta no cubre

- Sonar mira el código, no la aplicación corriendo. No detecta por sí sola fallas de lógica como un control de acceso mal pensado. Esas las probamos a mano (los errores 403 y 404 del documento de controles).
- Con el análisis automático no hay cobertura de pruebas, y todavía no tenemos pruebas automáticas.
- Sonar muestra una advertencia porque no le indicamos la versión de Python; analiza como si fuera cualquiera entre 3.10 y 3.15. No afecta los resultados.
- Las dependencias vulnerables y los secretos publicados se revisan con otras herramientas, que vamos a poner en el pipeline del Check 5.

## Un tropiezo del camino

Sonar analizó una sola vez y después dejó de hacerlo aunque seguíamos subiendo commits. Eran dos cosas: la app de SonarQube Cloud en GitHub solo tenía permiso sobre el repositorio del taller y no sobre NetAssetSec, y la prueba gratuita de la organización había terminado sin elegir plan. Dimos el permiso, elegimos el plan gratuito y el análisis volvió a correr con cada push.
