# API Flask — Catálogo de productos

API REST con Flask, PostgreSQL en **Neon**, imágenes en **Cloudinary**, validación con **Pydantic** y migraciones con **Flask-Migrate**.

## Tablas
| Tabla | Campos principales |
|---|---|
| `users` | id, username, email |
| `categories` | id, name, description |
| `products` | id, name, description, price, stock, image_url, image_public_id, category_id (FK), user_id (FK), created_at |

Relaciones: una categoría y un usuario tienen muchos productos.

## Instalación
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # completa DATABASE_URL (Neon) y credenciales de Cloudinary
flask --app app db upgrade      # aplica las migraciones en Neon
python app.py
```
Si cambias un modelo: `flask --app app db migrate -m "mensaje"` y luego `flask --app app db upgrade`.

## Endpoints
| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `/api/users` | Listar (paginado) / crear |
| GET/PUT/DELETE | `/api/users/<id>` | Detalle / actualizar / eliminar |
| GET/POST | `/api/categories` | Listar / crear |
| GET/PUT/DELETE | `/api/categories/<id>` | Detalle / actualizar / eliminar |
| GET/POST | `/api/products` | Listar (`?page=&per_page=&category_id=`) / crear con imagen |
| GET/PUT/DELETE | `/api/products/<id>` | Detalle / actualizar (imagen opcional) / eliminar |

### Crear producto con imagen (multipart/form-data)
```bash
curl -X POST http://localhost:5000/api/products \
  -F "name=Mouse gamer" -F "price=59.90" -F "stock=10" \
  -F "category_id=1" -F "user_id=1" -F "image=@foto.png"
```
En Postman: Body > form-data; el campo `image` de tipo **File**.

Orden recomendado para probar: crear usuario → crear categoría → crear producto.
