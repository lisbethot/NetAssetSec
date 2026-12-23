

\# Check 6 — Despliegue seguro en la nube



\## 1. Objetivo



Implementar el despliegue seguro de NetAssetSec en Render,

integrando el pipeline de seguridad desarrollado en el Check 5

y garantizando que la imagen desplegada corresponda a la imagen

aprobada por los controles de seguridad.



\## 2. Información del despliegue



| Elemento | Configuración |

|---|---|

| Aplicación | NetAssetSec |

| Proveedor de nube | Render |

| Tipo de servicio | Web Service |

| Plan | Free |

| Región | Virginia (US East) |

| Registro de imágenes | GitHub Container Registry (GHCR) |

| Automatización | GitHub Actions |

| Entorno protegido | production |

| Servidor | Gunicorn |

| Puerto interno | 8000 |

| Fecha del despliegue | 23/12/2026 |



\- URL pública: https://netassetsec.onrender.com

\- Repositorio: https://github.com/lisbethot/NetAssetSec

\- Pipeline exitoso: https://github.com/lisbethot/NetAssetSec/actions/runs/51252141256



\## 3. Integración con el pipeline seguro



Se extendió el pipeline implementado en el Check 5,

conservando los controles de seguridad existentes.



El proceso de integración y despliegue comprende:



1\. Análisis estático de código y pruebas automatizadas.

2\. Verificación del Quality Gate de SonarCloud.

3\. Detección de secretos mediante Gitleaks.

4\. Análisis de dependencias mediante pip-audit.

5\. Construcción de la imagen Docker.

6\. Escaneo de vulnerabilidades mediante Trivy.

7\. Aprobación del entorno protegido production.

8\. Publicación de la imagen aprobada en GHCR.

9\. Generación de la SBOM.

10\. Obtención del digest de la imagen publicada.

11\. Activación del Deploy Hook de Render utilizando el digest.

12\. Verificación del despliegue exitoso en Render.



El despliegue se realiza después de superar los controles

del pipeline y obtener la aprobación correspondiente.



\## 4. Trazabilidad de la imagen desplegada



La ejecución exitosa corresponde al pipeline número 21,

generado después de integrar el Pull Request #8.



\- Commit de integración: 9fedd0c

\- Estado del pipeline: Success

\- Duración: 6 minutos y 20 segundos

\- Registro: ghcr.io/lisbethot/netassetsec

\- Estado en Render: Deploy succeeded / Live

\- Activador: Deploy Hook



Digest de la imagen aprobada:



```text

sha256:fed74d45b7761f857bb2fc2f96ec72332037c17bdc1d46de181625bbd146ebd2

```



Referencia completa de la imagen:



```text

ghcr.io/lisbethot/netassetsec@sha256:fed74d45b7761f857bb2fc2f96ec72332037c17bdc1d46de181625bbd146ebd2

```



Se verificó que el digest registrado en GitHub Actions

coincide con el digest del despliegue exitoso en Render.



El uso del digest permite identificar de manera inmutable

la imagen aprobada, evitando depender exclusivamente de

etiquetas modificables como produccion o latest.



\## 5. Configuración segura



\### 5.1. Variables de entorno



| Variable | Valor o tratamiento |

|---|---|

| SECRET\_KEY | Valor secreto almacenado en Render |

| COOKIE\_SECURE | true |

| FLASK\_DEBUG | 0 |

| PORT | 8000 |

| RENDER\_DEPLOY\_HOOK\_URL | Secreto del entorno production en GitHub Actions |



Los valores sensibles no se incluyen en el código fuente

ni en la documentación del proyecto.



\### 5.2. Protección del entorno de producción



El entorno production cuenta con revisores autorizados,

aprobación obligatoria y prevención de autoaprobación.



Se incorporó a los cuatro integrantes del equipo como

revisores autorizados y CODEOWNERS del repositorio.



Se mantienen las reglas de protección de la rama main

y los controles de seguridad requeridos antes de integrar

cambios mediante Pull Requests.



\### 5.3. Seguridad del contenedor



Se conservó la configuración de seguridad implementada

en el Check 5:



\- Usuario de ejecución sin privilegios de root.

\- Dependencias verificadas mediante hashes.

\- Actualización de paquetes del sistema operativo.

\- Eliminación de pip de la imagen final.

\- Escaneo de vulnerabilidades mediante Trivy.

\- Ejecución de la aplicación mediante Gunicorn.



\### 5.4. HTTPS y seguridad de las cookies



Se verificó el comportamiento de la aplicación mediante

solicitudes HTTP y HTTPS.



| Prueba | Resultado |

|---|---|

| Acceso mediante HTTP | 301 Moved Permanently hacia HTTPS |

| Acceso HTTPS a la ruta principal sin autenticación | 302 Found hacia login |

| Acceso HTTPS a /login | 200 OK |

| Atributo Secure | Presente |

| Atributo HttpOnly | Presente |

| Atributo SameSite | Lax |



Los resultados demuestran que la aplicación utiliza HTTPS,

redirige las solicitudes HTTP hacia una conexión cifrada

y conserva los atributos de seguridad de las cookies.



\## 6. Matriz de responsabilidad compartida



El modelo de responsabilidad compartida establece las

obligaciones de seguridad del proveedor de nube y del

equipo responsable de la aplicación.



| Componente | Render | Equipo NetAssetSec |

|---|---|---|

| Infraestructura física | Seguridad y mantenimiento de los centros de datos. | Seleccionar el proveedor y servicio adecuados. |

| Sistema operativo del host | Administración y actualización de la infraestructura subyacente. | No administrar directamente el host. |

| Sistema operativo del contenedor | Proporcionar el entorno de ejecución. | Actualizar y escanear la imagen base y sus paquetes. |

| Red | Administración de la infraestructura de red y exposición del servicio. | Configurar el servicio y evitar exposiciones innecesarias. |

| TLS y HTTPS | Gestión de certificados y terminación TLS. | Utilizar HTTPS y configurar cookies seguras. |

| Imagen Docker | Ejecutar la imagen indicada en el despliegue. | Construir, escanear, aprobar y publicar la imagen mediante digest. |

| Código de aplicación | Proporcionar el entorno de ejecución. | Desarrollo seguro, pruebas y corrección de vulnerabilidades. |

| Dependencias | Proporcionar infraestructura de ejecución. | Analizar, actualizar y verificar las dependencias. |

| Datos | Proporcionar las capacidades de almacenamiento contratadas. | Clasificación, protección, persistencia y respaldo de los datos. |

| Identidades y accesos | Proporcionar mecanismos de acceso a la plataforma. | Gestionar usuarios, roles, permisos y aprobaciones. |

| Secretos | Proporcionar mecanismos de almacenamiento de variables sensibles. | Gestionar, proteger y rotar los secretos. |

| Monitoreo | Proporcionar registros y estado del servicio. | Revisar registros, identificar incidentes y aplicar correcciones. |

| Pipeline CI/CD | Recibir las solicitudes de despliegue. | Mantener los controles de seguridad y las aprobaciones en GitHub Actions. |



\## 7. Evidencias y resultados



\### 7.1. Integración inicial del despliegue



Pull Request #7:



https://github.com/lisbethot/NetAssetSec/pull/7



Se incorporó el mecanismo de despliegue en Render mediante

un secreto protegido en GitHub Actions.



\### 7.2. Corrección del digest



Pull Request #8:



https://github.com/lisbethot/NetAssetSec/pull/8



Durante la primera ejecución se identificó un error HTTP 400

al solicitar el despliegue, debido a que la referencia obtenida

no correspondía al nombre completo de la imagen en GHCR.



Se corrigió el mecanismo de obtención del digest para utilizar

la referencia completa de la imagen publicada.



La corrección fue revisada y aprobada por EmmanuelDC-UTP

antes de su integración en main.



\### 7.3. Ejecución exitosa del pipeline



https://github.com/lisbethot/NetAssetSec/actions/runs/51252141256



Todos los trabajos del pipeline finalizaron correctamente:



\- sast: exitoso.

\- secretos: exitoso.

\- dependencias: exitoso.

\- imagen: exitoso.

\- publicar: exitoso.



Render confirmó posteriormente el despliegue exitoso

mediante Deploy Hook y la coincidencia del digest.



\### 7.4. Disponibilidad de la aplicación



https://netassetsec.onrender.com



Se comprobó el acceso público mediante HTTPS, la pantalla

de inicio de sesión, el registro de un usuario de prueba

y el acceso autenticado con el rol operador.



\## 8. Limitaciones y riesgos residuales



El servicio utiliza el plan gratuito de Render, por lo que

puede suspenderse temporalmente durante períodos de inactividad.



La aplicación utiliza SQLite sobre el sistema de archivos

del contenedor. El almacenamiento no es persistente en el

plan gratuito, por lo que los datos pueden perderse durante

reinicios o nuevos despliegues.



Los activos ficticios requieren una inicialización adicional

para estar disponibles en una base de datos nueva.



Estas limitaciones se documentan como riesgos residuales

del entorno académico y no se presentan como características

resueltas del despliegue.



No se deben almacenar datos reales o sensibles en este

entorno de demostración.



\## 9. Conclusión



Se implementó el despliegue seguro de NetAssetSec en Render,

dando continuidad a los controles desarrollados en los

checks anteriores.



La integración entre GitHub Actions, GHCR y Render permite

desplegar la imagen aprobada mediante su digest, conservando

los análisis de seguridad, las revisiones de código,

las aprobaciones de producción y la protección de secretos.



Se verificó la disponibilidad de la aplicación mediante

HTTPS y se establecieron las responsabilidades de seguridad

del proveedor de nube y del equipo de desarrollo.



