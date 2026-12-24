# NetAssetSec
Proyecto final Aplicaciones seguras
# Check 8. Informe final y defensa

## Lo solicitado

Presentar un informe final que resuma la aplicacion, las decisiones de seguridad mas importantes, los riesgos que permanecen abiertos y la forma en que seran atendidos. Ademas, preparar una defensa en clase con demostracion en vivo del flujo seguro de entrega de un cambio, desde el commit hasta la URL publica. Finalmente, se debe identificar el aporte de cada integrante del equipo.

## Informe final

NetAssetSec es una aplicacion web desarrollada con Python y Flask para gestionar ordenes de mantenimiento de activos de red, tales como switches, routers, firewalls y puntos de acceso. La aplicacion permite registrar usuarios, administrar activos, crear y atender ordenes de mantenimiento y conservar una bitacora de auditoria de las acciones relevantes.

El sistema fue disenado con tres roles: operador, ingeniero de red y administrador. El operador solo puede crear, consultar y modificar sus propias ordenes; el ingeniero de red atiende unicamente las ordenes y activos asignados; y el administrador administra usuarios, roles, asignaciones y la bitacora. Esta separacion permitio implementar y comprobar controles de acceso tanto por rol como por objeto, evitando que un usuario acceda a recursos que no le pertenecen.

Las decisiones de seguridad mas importantes fueron las siguientes:

- Uso de Argon2id para almacenar contrasenas mediante hashes con sal, sin guardar contrasenas en texto plano.
- Sesiones seguras mediante cookies HttpOnly, Secure y SameSite=Lax, con expiracion y cierre de sesion real.
- Proteccion contra fuerza bruta mediante un limite de cinco intentos de inicio de sesion por minuto.
- Prevencion de IDOR mediante validacion de propiedad y rol en el servidor antes de mostrar o modificar una orden.
- Proteccion CSRF en los formularios autenticados.
- Validacion de entradas, consultas mediante ORM y escape automatico de contenido para reducir riesgos de inyeccion SQL y XSS.
- Uso de variables de entorno para secretos, con verificacion de que la aplicacion no inicie sin SECRET_KEY.
- Manejo de errores genericos, sin trazas ni detalles internos expuestos al usuario.
- Analisis estatico con SonarQube Cloud y correccion de los hallazgos detectados.
- Pipeline CI/CD con pruebas, analisis SAST, Gitleaks, pip-audit, Trivy, SBOM, aprobacion de pull requests y publicacion de una imagen aprobada en GHCR.
- Despliegue publico en Render mediante HTTPS, con modo debug desactivado y despliegue de la imagen identificada por digest.
- Monitoreo de disponibilidad, cabeceras de seguridad y vulnerabilidades de la imagen; ademas de registros de eventos de autenticacion sin contrasenas ni tokens.

## Riesgos abiertos y plan de tratamiento

| Riesgo abierto | Impacto | Tratamiento propuesto |
|---|---|---|
| Persistencia limitada por SQLite en Render gratuito | Perdida de informacion ante reinicio o reemplazo de instancia | Migrar a PostgreSQL administrado con copias de seguridad y politica de retencion. |
| Monitoreo basado en GitHub Actions y logs de Render | Deteccion limitada ante incidentes complejos | Centralizar logs, definir alertas por umbral e integrar una plataforma de monitoreo. |
| Rate limiting local | Puede ser insuficiente ante ataques distribuidos | Incorporar proteccion perimetral, rate limiting distribuido y controles de reputacion/IP. |
| Gestion manual de secretos | Riesgo operativo durante rotacion o revocacion | Establecer inventario, rotacion periodica y procedimiento de revocacion de secretos. |
| Dependencias de terceros | Nuevas vulnerabilidades pueden aparecer despues del despliegue | Mantener Dependabot activo, revisar alertas y actualizar dependencias mediante PR aprobados. |

## Lecciones aprendidas del uso de IA

La inteligencia artificial se utilizo como asistente para planificar, elaborar borradores de documentacion y orientar el uso de herramientas. Sin embargo, todo resultado fue revisado, probado y ajustado por el equipo antes de incorporarse al proyecto.

La experiencia confirmo que el codigo sugerido por una IA no puede considerarse seguro por defecto. Fue necesario validar dependencias propuestas, revisar configuraciones, ejecutar pruebas, analizar los hallazgos del SAST y aplicar los mismos controles al codigo generado que al codigo desarrollado manualmente. El detalle de las herramientas utilizadas, prompts representativos y correcciones aplicadas se documento en USO_DE_IA.md.

## Defensa en clase

La defensa tendra una duracion aproximada de diez minutos, seguida de cinco minutos de preguntas. La presentacion se organizara de la siguiente manera:

1. Problema abordado y proposito de NetAssetSec.
2. Arquitectura de la aplicacion, roles y activos protegidos.
3. Modelo de amenazas y principales riesgos identificados.
4. Controles de seguridad implementados.
5. Resultados de pruebas, SAST y pipeline CI/CD.
6. Despliegue seguro en Render y matriz de responsabilidad compartida.
7. Monitoreo, simulacion de incidente y respuesta.
8. Lecciones aprendidas, riesgos abiertos y trabajo futuro.

## Demostracion en vivo

Durante la defensa se realizara una demostracion de un cambio pequeno que recorrera el proceso completo de entrega segura:

1. Se realizara un cambio menor y verificable en una rama de trabajo.
2. Se creara un pull request hacia main.
3. Otro integrante revisara y aprobara el pull request.
4. El pipeline ejecutara pruebas, analisis estatico, analisis de secretos, auditoria de dependencias y escaneo de imagen.
5. Tras aprobar el entorno production, se publicara la imagen aprobada en GHCR.
6. Render desplegara la misma imagen mediante su digest.
7. Se verificara el cambio en la URL publica de NetAssetSec.

Esta demostracion evidenciara que ningun cambio llega a produccion sin pasar por los controles definidos y sin la aprobacion requerida.



## Conclusion

NetAssetSec permitio aplicar de manera integrada las practicas de desarrollo seguro estudiadas durante el curso, desde la identificacion de activos y amenazas hasta la operacion de una aplicacion desplegada publicamente. El proyecto no se limito a implementar funcionalidades: cada decision relevante fue evaluada desde la perspectiva de seguridad, incluyendo autenticacion robusta, control de acceso por rol y por objeto, proteccion de sesiones, validacion de entradas, manejo seguro de errores, analisis estatico y proteccion de la cadena de suministro.

La integracion de controles en el pipeline CI/CD garantizo que el codigo, las dependencias, los secretos y la imagen de contenedor fueran revisados antes del despliegue. Asimismo, el uso de reglas de proteccion de ramas, revisiones por pares, aprobacion del entorno de produccion y publicacion por digest permitio reducir el riesgo de que cambios no revisados llegaran a la aplicacion publica.

Finalmente, el monitoreo continuo, las cabeceras de seguridad, el endpoint de salud y la simulacion controlada de fuerza bruta demostraron que la seguridad debe mantenerse durante la operacion, no solo durante el desarrollo. NetAssetSec evidencia que una aplicacion pequena puede aplicar un ciclo de vida de desarrollo seguro completo cuando los controles se disenan, verifican y documentan desde el inicio.
