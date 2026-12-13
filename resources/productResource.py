# CRUD completo de productos + subida de imagen a Cloudinary.
# Las peticiones POST/PUT se envían como multipart/form-data
# (campos de texto + archivo en el campo "image").
from flask import request
from flask_restful import Resource
from pydantic import ValidationError
from db import db
from helpers import paginate, validation_error
from models.category import CategoryModel
from models.product import ProductModel
from models.user import UserModel
from schemas.product import ProductCreate, ProductUpdate, ProductResponse
from utils.cloudinary_service import upload_image, delete_image


def _serialize(product):
    return ProductResponse.model_validate(product).model_dump(mode="json")


class ProductResource(Resource):
    def get(self):
        query = db.select(ProductModel).order_by(ProductModel.id)
        category_id = request.args.get("category_id", type=int)
        if category_id:
            query = query.where(ProductModel.category_id == category_id)
        return paginate(query, ProductResponse), 200

    def post(self):
        try:
            data = ProductCreate(**request.form.to_dict())
        except ValidationError as e:
            return validation_error(e)

        if not db.session.get(CategoryModel, data.category_id):
            return {"msg": "La categoría no existe"}, 404
        if not db.session.get(UserModel, data.user_id):
            return {"msg": "El usuario no existe"}, 404

        product = ProductModel(**data.model_dump())

        file = request.files.get("image")
        if file and file.filename:
            try:
                product.image_url, product.image_public_id = upload_image(file)
            except ValueError as e:
                return {"msg": str(e)}, 400
            except Exception:
                return {"msg": "Error al subir la imagen a Cloudinary"}, 502

        db.session.add(product)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            delete_image(product.image_public_id)  # no dejar imágenes huérfanas
            raise
        return _serialize(product), 201


class ProductDetailResource(Resource):
    def get(self, product_id):
        return _serialize(db.get_or_404(ProductModel, product_id)), 200

    def put(self, product_id):
        product = db.get_or_404(ProductModel, product_id)
        try:
            data = ProductUpdate(**request.form.to_dict())
        except ValidationError as e:
            return validation_error(e)

        changes = data.model_dump(exclude_unset=True)
        if "category_id" in changes and not db.session.get(CategoryModel, changes["category_id"]):
            return {"msg": "La categoría no existe"}, 404

        old_public_id = None
        file = request.files.get("image")
        if file and file.filename:
            try:
                new_url, new_public_id = upload_image(file)
            except ValueError as e:
                return {"msg": str(e)}, 400
            except Exception:
                return {"msg": "Error al subir la imagen a Cloudinary"}, 502
            old_public_id = product.image_public_id
            product.image_url, product.image_public_id = new_url, new_public_id

        for field, value in changes.items():
            setattr(product, field, value)
        db.session.commit()

        delete_image(old_public_id)  # borra la imagen anterior ya reemplazada
        return _serialize(product), 200

    def delete(self, product_id):
        product = db.get_or_404(ProductModel, product_id)
        public_id = product.image_public_id
        db.session.delete(product)
        db.session.commit()
        delete_image(public_id)
        return {"msg": "Producto eliminado"}, 200
