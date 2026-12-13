# Funciones auxiliares que se reusan en varios resources.
import json
from flask import request
from db import db


def validation_error(e):
    """Convierte un ValidationError de Pydantic en una respuesta 400 serializable."""
    return {"msg": "Datos inválidos", "errores": json.loads(e.json(include_url=False))}, 400


def paginate(select, schema):
    """Pagina un select de SQLAlchemy usando ?page= y ?per_page= y serializa con el schema."""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    p = db.paginate(select, page=page, per_page=per_page, max_per_page=100, error_out=False)
    return {
        "total": p.total,
        "page": p.page,
        "per_page": p.per_page,
        "pages": p.pages,
        "data": [schema.model_validate(i).model_dump(mode="json") for i in p.items],
    }
