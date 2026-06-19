# Práctica 2 FASTAPI

Alumno: Javier Blanco Vila

Repositorio para entregar en Moodle:

https://github.com/Javi54543/practica_fastapi_2

## Contenido realizado

- API con FastAPI.
- Base de datos SQLite.
- SQLAlchemy asíncrono con `aiosqlite`.
- Archivo `database.py` para configurar el motor, la sesión y la clase `Base`.
- Archivo `models.py` con modelos ORM:
  - `Categoria`
  - `Item`
  - `Tag`
  - tabla intermedia `item_tag_association`
- Relación 1:N entre `Categoria` e `Item`.
- Relación N:N entre `Item` y `Tag`.
- Archivo `schemas.py` con esquemas Pydantic.
- CRUD completo de items.
- Endpoints para categorías y etiquetas.
- Endpoints para asociar y quitar etiquetas de items.
- Documentación automática disponible en `/docs` y `/redoc`.

## Ejecución

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## URLs principales

- `GET /`
- `POST /categorias/`
- `GET /categorias/`
- `POST /tags/`
- `GET /tags/`
- `POST /items/`
- `GET /items/`
- `GET /items/{item_id}`
- `PUT /items/{item_id}`
- `DELETE /items/{item_id}`
- `POST /items/{item_id}/tags/{tag_id}`
- `DELETE /items/{item_id}/tags/{tag_id}`
