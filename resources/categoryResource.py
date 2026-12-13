from flask import request
from flask_restful import Resource
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from db import db
from helpers import paginate, validation_error
from models.category import CategoryModel
from schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse


class CategoryResource(Resource):
    def get(self):
        return paginate(db.select(CategoryModel).order_by(CategoryModel.id), CategoryResponse), 200

    def post(self):
        try:
            data = CategoryCreate(**(request.get_json(silent=True) or {}))
        except ValidationError as e:
            return validation_error(e)

        category = CategoryModel(**data.model_dump())
        db.session.add(category)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"msg": "La categoría ya existe"}, 409
        return CategoryResponse.model_validate(category).model_dump(), 201


class CategoryDetailResource(Resource):
    def get(self, category_id):
        category = db.get_or_404(CategoryModel, category_id)
        return CategoryResponse.model_validate(category).model_dump(), 200

    def put(self, category_id):
        category = db.get_or_404(CategoryModel, category_id)
        try:
            data = CategoryUpdate(**(request.get_json(silent=True) or {}))
        except ValidationError as e:
            return validation_error(e)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(category, field, value)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"msg": "La categoría ya existe"}, 409
        return CategoryResponse.model_validate(category).model_dump(), 200

    def delete(self, category_id):
        category = db.get_or_404(CategoryModel, category_id)
        if category.products:
            return {"msg": "No se puede eliminar: la categoría tiene productos"}, 409
        db.session.delete(category)
        db.session.commit()
        return {"msg": "Categoría eliminada"}, 200
