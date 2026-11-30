# Alcantarillado 17 de Julio

Proyecto de grado · Axcelle Velásquez · Tercero BTI · U. E. Fiscomisional Bernabé de Larraúl «Fe y Alegría»

Página web para que los vecinos del barrio 17 de Julio (San Miguel de los Bancos) reporten calles inundadas y alcantarillas tapadas. Cuando llueve fuerte, el alcantarillado no alcanza y las calles se vuelven ríos: los reportes ordenados sirven como evidencia para pedir soluciones al municipio.

**Estado:** base inicial (API de reportes + página de inicio provisional). El diseño final sale de la maquetación.

![Página de inicio](docs/captura-inicio.png)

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
- Panel: http://localhost:8000/admin/ (aquí se cargan las calles reales y se cambia el estado de cada reporte)

| Ruta | Método | Qué hace |
| --- | --- | --- |
| `/api/calles/` | GET | Lista las calles del barrio |
| `/api/reportes/` | GET | Lista los reportes, del más reciente al más antiguo |
| `/api/reportes/` | POST | Crea un reporte: `calle_id`, `tipo`, `gravedad`, `descripcion` |

El estado (pendiente, revisado, atendido) solo se cambia desde el panel de administración; un vecino no puede marcar su reporte como atendido.

## Frontend (Astro + Tailwind)

```powershell
cd frontend
npm install
npm run dev
```

Abrir http://localhost:4321 (con la API encendida).

## Datos de ejemplo

`datos_ejemplo` carga dos calles del sector (Av. 17 de Julio y calle Virgen del Cisne) y dos reportes de prueba. Hay que reemplazarlos por las calles y reportes reales del barrio.
