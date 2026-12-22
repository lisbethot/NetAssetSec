# Uso de IA en NetAssetSec

## Herramientas
- **Claude (Anthropic)**, en su versión web. Fue nuestro asistente principal.
- El Codespace trae un panel de Copilot, pero no lo usamos.

## Para qué la usamos
- Planear el proyecto y el orden de los 8 checks.
- Armar el primer borrador del modelo de amenazas (Check 1) y del análisis de vulnerabilidades (Check 2), que después revisamos.
- Escribir la base de la aplicación en Flask: configuración, modelos, registro, login, cierre de sesión, órdenes de mantenimiento y plantillas.
- Guiarnos con GitHub y Codespaces, y mejorar el aspecto visual.

## Prompts representativos
(Redactados de forma ordenada; resumen lo que le pedimos al asistente en cada etapa.)

1. **Planeación y modelo de amenazas:**
   "Actúa como asesor de seguridad de aplicaciones. Vamos a desarrollar NetAssetSec, una aplicación web en Flask para gestionar activos de red y órdenes de mantenimiento, con tres roles: operador, ingeniero de red y administrador. Guíanos paso a paso por el ciclo de desarrollo seguro, empezando por un modelo de amenazas STRIDE con al menos 12 amenazas y sus mitigaciones."

2. **Autenticación segura:**
   "Implementa el inicio de sesión de NetAssetSec en Flask aplicando las mitigaciones de nuestro modelo de amenazas: contraseñas con hash Argon2id, cookie de sesión HttpOnly, Secure y SameSite=Lax, límite de 5 intentos por minuto, protección CSRF y mensajes de error que no revelen si el usuario existe."

3. **Interfaz:**
   "Mejora el aspecto visual de la aplicación: separa los estilos en una hoja CSS externa, agrega una barra de navegación y presenta las páginas de acceso en una tarjeta centrada, sin usar librerías externas."

## Qué tuvimos que corregir
- **Código pegado en el lugar equivocado.** Al pegar código en la terminal en vez de en el archivo, `__init__.py` quedó con 155 líneas en vez de 51. Vaciamos el archivo, lo pegamos en el editor y comprobamos el número de líneas y la sintaxis.
- **Límite de intentos.** La primera prueba no bloqueó a los 6 intentos, porque el contador también cuenta los inicios de sesión correctos. Repetimos la prueba más rápido y obtuvimos el error 429.
- **Contraseñas.** El script de datos de ejemplo (`seed.py`) las pide por consola y no están escritas en el código. Comprobamos que `.env` está en `.gitignore`.

## Reglas que seguimos
- No pegamos secretos, contraseñas ni el contenido de `.env` en el chat.
- Revisamos el código antes de subirlo y lo probamos en el navegador.
- Todo el código pasa por el mismo análisis y pipeline que el resto.