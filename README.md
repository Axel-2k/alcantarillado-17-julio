# Alcantarillado en Alerta SMB

Proyecto de grado · Axcelle Velásquez · Tercero BTI · U. E. Fiscomisional Bernabé de Larraúl «Fe y Alegría»

Página web para que los vecinos del cantón San Miguel de los Bancos registren los puntos donde el agua de lluvia se acumula en la calle. Los reportes ayudan a ubicar los sectores que requieren revisión.

**Estado:** publicado en https://alcantarillado-en-alerta-smb.vercel.app, con consulta pública de reportes y formulario abierto: basta con nombre y apellido. La página se conecta a la API de Django publicada en https://alcantarillado-django-api.vercel.app/api/.


## Backend (Django REST Framework)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py loaddata datos_ejemplo
python manage.py createsuperuser
python manage.py runserver
```

- API: http://localhost:8000/api/reportes/ y http://localhost:8000/api/calles/
- Panel: http://localhost:8000/admin/ (aquí se administran las calles y los reportes).
- Los vecinos no necesitan cuenta. Las cuentas son solo para quien revisa los reportes.
- Pide el token en `/api/token/` con el usuario y contraseña propios, y envía `Authorization: Bearer <access>` en las solicitudes que requieren sesión. El token de renovación se usa en `/api/token/refresh/`. No publiques ninguno.
- En desarrollo, si no defines una clave en `.env`, los tokens se invalidan al reiniciar el servidor. En producción configura una clave persistente y aleatoria de al menos 32 caracteres, `DJANGO_DEBUG=0` y los hosts permitidos antes de publicar.

| Ruta | Método | Qué hace |
| --- | --- | --- |
| `/api/calles/` | GET | Lista las calles del barrio |
| `/api/reportes/` | GET | Lista los reportes, del más reciente al más antiguo |
| `/api/reportes/` | POST | Crea un reporte en estado pendiente: `nombre`, `apellido`, `calle_id`, `tipo`, `gravedad`, `descripcion`. No requiere sesión. |
| `/api/reportes/<id>/` | PATCH | Cambia exclusivamente `estado`. Requiere personal autorizado con permiso de edición. |
| `/api/reportes/<id>/` | DELETE | Elimina un reporte. Requiere personal autorizado con permiso de eliminación. |
| `/api/token/` | POST | Devuelve los tokens `access` y `refresh`. |
| `/api/token/refresh/` | POST | Devuelve un nuevo token de acceso con un `refresh` válido. |

El estado (pendiente, revisado, atendido) y la eliminación están reservados al administrador o a personal con el permiso correspondiente. Un vecino no puede elegir el estado al crear un reporte ni modificarlo después. Para ejecutar las pruebas automatizadas usa `python manage.py test reportes` desde `backend`.

## Frontend (Astro + Tailwind)

```powershell
cd frontend
npm ci
npm run dev
```

Abrir http://localhost:4321 (con la API encendida).

## Datos de ejemplo

`datos_ejemplo` carga dos calles del sector (Av. 17 de Julio y calle Virgen del Cisne) y dos reportes de prueba. Hay que reemplazarlos por las calles y reportes reales del barrio.

## Fichas técnicas de diciembre

- **Web, Ficha 1:** Astro muestra el estado de carga antes de consultar Django desde el navegador. Si el servidor falla, ofrece reintentar. Si la lista está vacía, lo indica. En desarrollo, por defecto consulta `http://localhost:8000/api`; para cambiarla, establece `PUBLIC_API_URL` antes de compilar y configura en Django el origen permitido del sitio.
- **Programación, Ficha 2:** una señal de Django registra un aviso de consola cuando se confirma un reporte nuevo. No aparece al editar ni al cargar los datos de demostración. Solo registra el identificador del reporte.
- Arranca Django con `python manage.py runserver` y Astro con `npm run dev`. Para ver el aviso, crea un reporte desde el panel de administración o desde el formulario de la página. Ejecuta las pruebas con `python manage.py test reportes`.

## Registrar reportes desde la página

1. Enciende Django y Astro como se indica arriba. Para empezar con una base vacía, ejecuta las migraciones y carga los datos de ejemplo **solo para la demostración**.
2. En la página, pulsa **Reportar**, escribe nombre y apellido, elige una calle, describe lo que observaste y envía. El reporte aparece como **Pendiente** en la lista, sin el nombre ni el texto.
3. En el panel, abre el reporte y cambia el estado a **Revisado**: desde ese momento la página muestra también la descripción. El nombre, el apellido y la foto nunca se publican.
4. Para el caso del barrio, explica que ocurrió tras la lluvia. No clasifiques algo como alcantarilla tapada si no lo observaste.

La lectura sigue siendo pública. Solo una cuenta autorizada puede cambiar el estado de un reporte. Si Django corre en otra dirección, configura `PUBLIC_API_URL` en Astro antes de iniciar, y autoriza el origen de Astro en Django. Si no configuras la API al compilar, la versión publicada muestra una vista previa sin guardado.

## Publicar y conectar la API

- **Astro:** usa `frontend` como directorio raíz (Node 24). Configura `PUBLIC_API_URL=https://tu-api.example.org/api` antes de compilar. Sin esa variable la web publicada no intentará conectarse al localhost del visitante ni aceptará contraseñas.
- **Django:** configura `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CORS_ORIGINS` (el origen HTTPS exacto de la web) y `DATABASE_URL` de PostgreSQL. Configura `DJANGO_TRUST_PROXY=1` únicamente si el proveedor sobrescribe la cabecera HTTPS. No guardes valores reales en Git.
- Con el entorno de producción configurado, ejecuta `python manage.py migrate` y `python manage.py collectstatic --noinput`. En un host WSGI, inicia con `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` desde `backend`.
- Registra las calles confirmadas en el panel. El envío está limitado a 40 reportes por hora y por conexión, y una casilla invisible descarta programas automáticos. No cargues los datos de ejemplo en producción. Los reportes son públicos: pide descripciones sin datos personales y retira las que los contengan.

## Fichas vecinales y fotografías

Sin PUBLIC_API_URL, la versión compilada permite imprimir una ficha local con una foto. La ficha de texto puede guardarse explícitamente como borrador en localStorage y recuperarse al recargar. La foto no se conserva en el borrador; se vuelve a adjuntar al abrirlo. El botón Eliminar borrador borra únicamente el registro guardado. Para activar la recepción, instala las dependencias actualizadas del backend, configura la base de datos persistente y ejecuta python manage.py migrate. La migración incluye los sectores. No cargues datos_ejemplo en producción. Configura el origen permitido y PUBLIC_API_URL con la ruta HTTPS de la API terminada en /api y vuelve a compilar.

POST /api/reportes/ acepta multipart/form-data con foto opcional (JPEG, PNG o WebP, hasta 5 MiB y 20 MP). El servidor la convierte a JPEG de hasta 1600 px sin EXIF en la base de datos. Solo el personal con permiso de consulta del reporte puede verla desde el administrador. La lista pública excluye las fotos. Eliminar el reporte elimina su foto de la base activa. Antes de abrir el registro, define responsables, retención y acceso a las copias de seguridad.

Los cruces orientan al usuario y no delimitan el barrio.


## Mapa de referencia

El selector de zonas abre una búsqueda en Google Maps o carga el mapa externo bajo demanda. Las áreas se presentan como referencias para documentar ubicaciones, no como marcadores de incidentes verificados. El botón Reportar aquí preselecciona la calle o sector del formulario.

## Experiencia visual y simulaciones

La entrada muestra una maqueta que avanza al deslizar (`Entrada.astro`): el modelo y el agua base se hicieron en Blender y el acabado realista y el movimiento con Higgsfield. El video se guarda completo en memoria y se recorre cuadro por cuadro; con reducción de movimiento o ahorro de datos se cambia por dos imágenes y un botón. Son recreaciones educativas, no un registro de hechos reales ni un plano de la red municipal.

El formulario permite elegir o arrastrar hasta cinco imágenes para una ficha PDF local. El borrador de texto no conserva las fotos. En modo conectado a Django mantiene la carga de una foto por reporte que acepta la API existente. La recepción centralizada requiere un backend desplegado y `PUBLIC_API_URL` configurada.

Los cortos animados (Historia de Los Bancos, Historia de Mindo y Prohibido botar basura) usan `frontend/src/components/Cine.astro`; sus diálogos están en `frontend/src/cortos.ts` y los videos en `frontend/public/media` (720p para celular y 1080p para pantallas grandes).

Los movimientos de la interfaz están en `frontend/src/styles/pulido.css` y respetan la preferencia de movimiento reducido.

La interacción compartida (filtros, avisos, visor de fotos, videos y hojas en el celular) está en `frontend/src/scripts/interfaz.ts` y su diseño en `frontend/src/styles/experiencia.css`. El comparador usa dos fotogramas del video ilustrativo `solucion.mp4`, generado con IA.
