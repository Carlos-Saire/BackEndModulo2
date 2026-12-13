# Acá se importan todos los schemas de Pydantic.
# Cada vez que crees un schema nuevo, importalo acá.
from .user import UserCreate, UserUpdate, UserResponse
from .category import CategoryCreate, CategoryUpdate, CategoryResponse
from .product import ProductCreate, ProductUpdate, ProductResponse
