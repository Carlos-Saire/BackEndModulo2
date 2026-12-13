from flask_restful import Api
from resources import (
    UserResource, UserDetailResource,
    CategoryResource, CategoryDetailResource,
    ProductResource, ProductDetailResource,
)


def register_routes(api: Api):
    api.add_resource(UserResource, "/api/users")
    api.add_resource(UserDetailResource, "/api/users/<int:user_id>")

    api.add_resource(CategoryResource, "/api/categories")
    api.add_resource(CategoryDetailResource, "/api/categories/<int:category_id>")

    api.add_resource(ProductResource, "/api/products")
    api.add_resource(ProductDetailResource, "/api/products/<int:product_id>")
