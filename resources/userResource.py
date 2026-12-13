from flask import request
from flask_restful import Resource
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from db import db
from helpers import paginate, validation_error
from models.user import UserModel
from schemas.user import UserCreate, UserUpdate, UserResponse


class UserResource(Resource):
    def get(self):
        return paginate(db.select(UserModel).order_by(UserModel.id), UserResponse), 200

    def post(self):
        try:
            data = UserCreate(**(request.get_json(silent=True) or {}))
        except ValidationError as e:
            return validation_error(e)

        user = UserModel(username=data.username, email=data.email)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"msg": "El usuario o el correo ya existe"}, 409
        return UserResponse.model_validate(user).model_dump(), 201


class UserDetailResource(Resource):
    def get(self, user_id):
        user = db.get_or_404(UserModel, user_id)
        return UserResponse.model_validate(user).model_dump(), 200

    def put(self, user_id):
        user = db.get_or_404(UserModel, user_id)
        try:
            data = UserUpdate(**(request.get_json(silent=True) or {}))
        except ValidationError as e:
            return validation_error(e)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"msg": "El usuario o el correo ya existe"}, 409
        return UserResponse.model_validate(user).model_dump(), 200

    def delete(self, user_id):
        user = db.get_or_404(UserModel, user_id)
        if user.products:
            return {"msg": "No se puede eliminar: el usuario tiene productos"}, 409
        db.session.delete(user)
        db.session.commit()
        return {"msg": "Usuario eliminado"}, 200
