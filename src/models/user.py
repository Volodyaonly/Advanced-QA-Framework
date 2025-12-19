# Модели данных для пользователей (Pydantic)
from typing import List, Optional
from pydantic import BaseModel, Field


class UserData(BaseModel):
    """Модель данных пользователя"""
    id: int
    email: str
    first_name: str
    last_name: str
    avatar: str


class UserResponse(BaseModel):
    """Ответ при получении пользователя"""
    data: UserData


class UsersList(BaseModel):
    """Список пользователей"""
    page: int
    per_page: int
    total: int
    total_pages: int
    data: List[UserData]


class UserCreate(BaseModel):
    """Модель для создания пользователя"""
    name: str
    email: Optional[str] = None
    job: Optional[str] = None
    age: Optional[int] = None
    city: Optional[str] = None


class UserCreateResponse(BaseModel):
    """Ответ при создании пользователя"""
    id: str
    name: str
    job: str
    createdAt: str


class UserUpdate(BaseModel):
    """Модель для обновления пользователя"""
    name: Optional[str] = None
    job: Optional[str] = None
    email: Optional[str] = None


class UserUpdateResponse(BaseModel):
    """Ответ при обновлении пользователя"""
    name: Optional[str] = None
    job: Optional[str] = None
    updatedAt: str


class LoginRequest(BaseModel):
    """Запрос на авторизацию"""
    email: str
    password: str


class LoginResponse(BaseModel):
    """Ответ при авторизации"""
    token: str


class RegisterRequest(BaseModel):
    """Запрос на регистрацию"""
    email: str
    password: str


class RegisterResponse(BaseModel):
    """Ответ при регистрации"""
    id: int
    token: str


class ErrorResponse(BaseModel):
    """Модель ошибки"""
    error: str
    message: Optional[str] = None
    statusCode: Optional[int] = None


# Дополнительные модели для тестов
class UserTestData(BaseModel):
    """Тестовые данные пользователя"""
    id: int
    email: str
    first_name: str = Field(alias='firstName')
    last_name: str = Field(alias='lastName')
    avatar: str


class SupportInfo(BaseModel):
    """Информация о поддержке"""
    url: str
    text: str


class SingleUserResponse(BaseModel):
    """Ответ с одним пользователем"""
    data: UserTestData
    support: SupportInfo


class UsersListResponse(BaseModel):
    """Ответ со списком пользователей"""
    page: int
    per_page: int
    total: int
    total_pages: int
    data: List[UserTestData]
    support: SupportInfo


# Примеры использования
if __name__ == "__main__":
    # Пример создания пользователя
    user_data = {
        "name": "John Doe",
        "job": "QA Engineer",
        "email": "john@example.com"
    }
    
    user = UserCreate(**user_data)
    print(f"Создан пользователь: {user}")
    
    # Пример ответа от API
    api_response = {
        "error": "User not found"
    }
    
    error = ErrorResponse(**api_response)
    print(f"Ошибка: {error}")
