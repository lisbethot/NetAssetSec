\# Check 7 — Monitoreo y respuesta a incidentes



\## 1. Información general



\- Proyecto: NetAssetSec.

\- Fecha: 23 de diciembre de 2026.

\- Ambiente: Producción (Render).

\- Aplicación: https://netassetsec.onrender.com

\- Repositorio: https://github.com/lisbethot/NetAssetSec

\- Tipo de incidente: Intentos repetidos de autenticación fallida.

\- Clasificación: Incidente simulado de seguridad.

\- Estado: Contenido y recuperado.



\## 2. Monitoreo de seguridad



Se implementaron mecanismos de monitoreo para verificar la disponibilidad,

las cabeceras de seguridad y las vulnerabilidades de la imagen en producción.



\### 2.1. Disponibilidad



Se implementó el endpoint `/health` para comprobar el estado de la aplicación

desplegada en Render.



\### 2.2. Cabeceras de seguridad



El monitoreo verifica la presencia de las siguientes cabeceras:



\- Content-Security-Policy.

\- X-Content-Type-Options.

\- X-Frame-Options.

\- Strict-Transport-Security.



\### 2.3. Logs seguros



Se incorporaron registros de auditoría mediante el sistema de logging

de Flask, permitiendo identificar eventos de autenticación sin exponer

contraseñas, tokens ni secretos en los mensajes verificados.



\### 2.4. Monitoreo programado



Se implementó el workflow `.github/workflows/monitoreo.yml`,

configurado para ejecutarse automáticamente cada seis horas y

permitir ejecuciones manuales.



El workflow contiene tres trabajos:



\- disponibilidad.

\- cabeceras.

\- reescaneo.



El reescaneo utiliza Trivy 0.77.0 para detectar vulnerabilidades

HIGH y CRITICAL con corrección disponible en la imagen de producción.



\### 2.5. Alertas



Se configuraron las notificaciones de GitHub Actions por correo

electrónico para ejecuciones fallidas.



La configuración fue realizada, aunque no se verificó la recepción

efectiva de un correo de alerta.



\### 2.6. Resultado del monitoreo



| Verificación | Resultado |

|---|---|

| Disponibilidad | Exitosa |

| Cabeceras de seguridad | Exitosa |

| Reescaneo de vulnerabilidades | Exitoso |

| Estado general | Success |

| Duración | 35 segundos |



Evidencia de ejecución:



https://github.com/lisbethot/NetAssetSec/actions/runs/51394789167



\## 3. Descripción del incidente simulado



Se realizó una simulación controlada de intentos repetidos de

autenticación fallida contra la propia aplicación NetAssetSec.



El objetivo fue comprobar la efectividad de los controles de

autenticación, limitación de intentos y registros de auditoría.



Se utilizaron credenciales ficticias, sin comprometer cuentas

reales ni información sensible.



\## 4. Detección del incidente



Los intentos fallidos fueron detectados mediante los logs

de la aplicación en Render.



Se identificaron cinco eventos con nivel WARNING y la acción

`login\_fallido`.



\### Cronología del incidente



Los horarios corresponden a la hora local de Panamá (UTC-5).



| Hora | Evento |

|---|---|

| 12:32:11 | Primer intento fallido |

| 12:32:23 | Segundo intento fallido |

| 12:32:26 | Tercer intento fallido |

| 12:32:30 | Cuarto intento fallido |

| 12:32:33 | Quinto intento fallido |

| Posteriormente | Bloqueo mediante HTTP 429 |

| Después del bloqueo | Recuperación e inicio de sesión válido |



Ejemplo del registro observado:



&#x20;   WARNING in auth: Evento de auditoria:

&#x20;   accion=login\_fallido usuario\_id=None



Los registros mostrados no contienen contraseñas ni tokens

de autenticación.



\## 5. Contención del incidente



La aplicación cuenta con Flask-Limiter, configurado para permitir

un máximo de cinco solicitudes POST de autenticación por minuto

según la clave de limitación configurada.



Al superar el límite establecido, la aplicación respondió con:



&#x20;   HTTP 429 — Too Many Requests



Mensaje presentado al usuario:



&#x20;   Demasiados intentos. Espera un minuto e inténtalo de nuevo.



El mecanismo permitió contener automáticamente los intentos

repetidos de autenticación.



\## 6. Erradicación



Se finalizaron los intentos de autenticación simulados.



No se observó ningún acceso no autorizado durante la prueba,

por lo que no fue necesario eliminar cuentas, modificar

credenciales ni realizar cambios adicionales en la aplicación.



\## 7. Recuperación



Después del periodo de bloqueo temporal, se realizó un inicio

de sesión con el usuario autorizado `paola\_check6`, cuyo rol

corresponde a operador.



La autenticación fue exitosa y la aplicación permitió acceder

nuevamente a la pantalla principal.



Esto permitió comprobar la recuperación del servicio de

autenticación después del incidente simulado.



\## 8. Impacto del incidente



\- Confidencialidad: No se observó exposición de información sensible.

\- Integridad: No se observaron modificaciones no autorizadas.

\- Disponibilidad: Se restringieron temporalmente los intentos

&#x20; de autenticación sujetos al límite.

\- Acceso no autorizado: No observado durante la simulación.



\## 9. Evidencias obtenidas



1\. Ejecución exitosa del workflow Monitoreo #4.

2\. Configuración de notificaciones por fallos de GitHub Actions.

3\. Pantalla de bloqueo mediante Error 429.

4\. Logs de Render con cinco eventos de autenticación fallida.

5\. Inicio de sesión exitoso posterior al bloqueo.



\## 10. Lecciones aprendidas



\- El monitoreo periódico permite identificar problemas de

&#x20; disponibilidad y vulnerabilidades.

\- Los registros de auditoría facilitan la detección y el

&#x20; análisis de incidentes de seguridad.

\- La limitación de intentos reduce el riesgo de ataques

&#x20; de fuerza bruta contra la autenticación.

\- Es importante mantener actualizadas y alineadas las versiones

&#x20; de las herramientas de escaneo de seguridad.

\- Los logs deben evitar la exposición de credenciales y secretos.



\## 11. Conclusión



Se verificó el funcionamiento de los mecanismos de monitoreo

y respuesta a incidentes implementados en NetAssetSec.



El incidente simulado permitió comprobar la detección de

intentos fallidos, su registro mediante logs seguros, la

contención automática mediante HTTP 429 y la recuperación

posterior del acceso autorizado.



El workflow Monitoreo finalizó exitosamente con sus tres

trabajos en verde, manteniendo los controles de seguridad

establecidos en el proyecto.



