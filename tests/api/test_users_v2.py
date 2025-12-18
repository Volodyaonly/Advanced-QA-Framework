"""
Улучшенные тесты API пользователей с поддержкой async/await
"""
import pytest
import allure
import asyncio
from http import HTTPStatus
from typing import Dict, Any
from deepdiff import DeepDiff

from src.api.client_v2 import APIClientV2, get_api_client
from src.models.user import UserResponse, UsersList, UserCreate, ErrorResponse


@allure.epic("User Management")
@allure.feature("Advanced User API")
class TestUsersAPIV2:
    
    @pytest.fixture(scope="class")
    async def api_client(self):
        """Фикстура async API клиента"""
        client = await get_api_client()
        yield client
        await client.close()
    
    @pytest.fixture
    def user_test_data(self, faker) -> Dict[str, Any]:
        """Тестовые данные пользователя"""
        return {
            "name": faker.name(),
            "email": faker.email(),
            "job": faker.job(),
            "age": faker.random_int(min=18, max=65),
            "city": faker.city()
        }
    
    @allure.story("Получение пользователей")
    @allure.title("Асинхронное получение списка пользователей")
    @allure.severity(allure.severity_level.CRITICAL)
    async def test_get_users_list_async(self, api_client):
        """Тест получения списка пользователей с async/await"""
        with allure.step("Отправить async GET запрос к /api/users"):
            response = await api_client.get("/api/users")
        
        with allure.step("Проверить статус код"):
            assert response.status_code == HTTPStatus.OK
        
        with allure.step("Валидировать структуру ответа с Pydantic"):
            data = response.json()
            users_list = UsersList(**data)
            
            assert users_list.page == 1
            assert users_list.per_page == 6
            assert len(users_list.data) == users_list.per_page
        
        with allure.step("Проверить метрики запроса"):
            metrics = api_client.get_metrics_summary()
            assert metrics["success_rate"] == 100.0
    
    @allure.story("Получение пользователей")
    @allure.title("Получить пользователя с кэшированием")
    @pytest.mark.parametrize("user_id", [1, 2])
    async def test_get_user_with_caching(self, api_client, user_id):
        """Тест получения пользователя с включенным кэшированием"""
        # Первый запрос - должен сохраниться в кэш
        with allure.step(f"Первый GET запрос к /api/users/{user_id} (сохраняется в кэш)"):
            response1 = await api_client.get(f"/api/users/{user_id}", use_cache=True)
            assert response1.status_code == HTTPStatus.OK
        
        # Второй запрос - должен быть закеширован
        with allure.step(f"Второй GET запрос к /api/users/{user_id} (должен быть из кэша)"):
            response2 = await api_client.get(f"/api/users/{user_id}", use_cache=True)
            assert response2.status_code == HTTPStatus.OK
        
        with allure.step("Проверить что ответы идентичны"):
            assert response1.json() == response2.json()
    
    @allure.story("Создание пользователей")
    @allure.title("Создать пользователя с расширенными данными")
    async def test_create_user_extended(self, api_client, user_test_data):
        """Тест создания пользователя с расширенными данными"""
        with allure.step("Подготовить тестовые данные"):
            test_data = user_test_data.copy()
        
        with allure.step("Отправить POST запрос с расширенными данными"):
            response = await api_client.post("/api/users", json=test_data)
        
        with allure.step("Проверить статус код 201"):
            assert response.status_code == HTTPStatus.CREATED
        
        with allure.step("Валидировать ответ"):
            response_data = response.json()
            
            # Проверка обязательных полей
            assert "name" in response_data
            assert "job" in response_data
            assert "id" in response_data
            assert "createdAt" in response_data
            
            # Проверка соответствия данных
            assert response_data["name"] == test_data["name"]
            assert response_data["job"] == test_data["job"]
    
    @allure.story("Обновление пользователей")
    @allure.title("Частичное обновление пользователя через PATCH")
    @pytest.mark.parametrize("field,value", [
        ("job", "Senior QA Engineer"),
        ("name", "Updated Name"),
        ("city", "New City")
    ])
    async def test_partial_update_user(self, api_client, field, value):
        """Тест частичного обновления разных полей пользователя"""
        user_id = 2
        patch_data = {field: value}
        
        with allure.step(f"Отправить PATCH запрос для обновления поля {field}"):
            response = await api_client.patch(f"/api/users/{user_id}", json=patch_data)
        
        with allure.step("Проверить статус код 200"):
            assert response.status_code == HTTPStatus.OK
        
        with allure.step("Проверить обновлённое поле"):
            response_data = response.json()
            assert response_data[field] == value
            assert "updatedAt" in response_data
    
    @allure.story("Регистрация и авторизация")
    @allure.title("Тест авторизации с проверкой токена")
    async def test_login_and_token_validation(self, api_client):
        """Тест авторизации с последующей проверкой токена"""
        login_data = {
            "email": "eve.holt@reqres.in",
            "password": "cityslicka"
        }
        
        with allure.step("Выполнить авторизацию"):
            response = await api_client.post("/api/login", json=login_data)
            assert response.status_code == HTTPStatus.OK
            
            token = response.json()["token"]
            assert len(token) > 0
        
        with allure.step("Использовать токен для защищенного эндпоинта"):
            # Устанавливаем токен в заголовки
            api_client.set_auth_token(token)
            
            # Запрос к защищенному ресурсу
            protected_response = await api_client.get("/api/users/2")
            assert protected_response.status_code == HTTPStatus.OK
    
    @allure.story("Обработка ошибок")
    @allure.title("Тест обработки различных ошибок API")
    @pytest.mark.parametrize("endpoint,expected_status", [
        ("/api/users/999", HTTPStatus.NOT_FOUND),
        ("/api/register", HTTPStatus.BAD_REQUEST),  # без пароля
        ("/api/login", HTTPStatus.BAD_REQUEST),     # без данных
    ])
    async def test_error_handling(self, api_client, endpoint, expected_status):
        """Тест обработки различных HTTP ошибок"""
        with allure.step(f"Отправить запрос к {endpoint}"):
            if endpoint in ["/api/register", "/api/login"]:
                response = await api_client.post(endpoint, json={})
            else:
                response = await api_client.get(endpoint)
        
        with allure.step(f"Проверить ожидаемый статус {expected_status}"):
            assert response.status_code == expected_status
        
        with allure.step("Проверить структуру ошибки"):
            error_data = response.json()
            assert "error" in error_data
    
    @allure.story("Performance")
    @allure.title("Тест параллельных запросов")
    async def test_concurrent_requests(self, api_client):
        """Тест выполнения параллельных запросов"""
        with allure.step("Создать список запросов"):
            requests = [
                api_client.get(f"/api/users/{i}") for i in range(1, 6)
            ]
        
        with allure.step("Выполнить запросы параллельно"):
            responses = await asyncio.gather(*requests, return_exceptions=True)
        
        with allure.step("Проверить все запросы"):
            successful = 0
            for response in responses:
                if isinstance(response, Exception):
                    continue
                if response.status_code == HTTPStatus.OK:
                    successful += 1
            
            assert successful >= 4  # как минимум 4 из 5 должны быть успешными
    
    @allure.story("Валидация данных")
    @allure.title("Валидация схемы ответа с глубоким сравнением")
    async def test_schema_validation_deep(self, api_client):
        """Глубокая валидация схемы ответа"""
        with allure.step("Получить данные пользователя"):
            response = await api_client.get("/api/users/2")
            actual_data = response.json()["data"]
        
        with allure.step("Создать ожидаемую схему"):
            expected_schema = {
                "id": int,
                "email": str,
                "first_name": str,
                "last_name": str,
                "avatar": str
            }
        
        with allure.step("Проверить типы данных"):
            for key, expected_type in expected_schema.items():
                assert key in actual_data
                assert isinstance(actual_data[key], expected_type), \
                    f"Field {key} has type {type(actual_data[key])}, expected {expected_type}"
        
        with allure.step("Проверить бизнес-правила"):
            assert "@" in actual_data["email"]
            assert "." in actual_data["avatar"]  # URL аватара
    
    @allure.story("Тестирование граничных случаев")
    @allure.title("Тест с нестандартными входными данными")
    @pytest.mark.parametrize("name", [
        "A",  # минимальная длина
        "X" * 100,  # максимальная длина
        "John O'Connor",  # специальные символы
        "Иван Петров",  # кириллица
        "约翰·多伊",  # китайские иероглифы
        "",  # пустая строка
        "   ",  # пробелы
    ])
    async def test_boundary_name_values(self, api_client, name):
        """Тест граничных случаев для имени пользователя"""
        test_data = {
            "name": name,
            "job": "QA Engineer"
        }
        
        response = await api_client.post("/api/users", json=test_data)
        
        if not name.strip():  # пустое имя
            assert response.status_code in [HTTPStatus.BAD_REQUEST, HTTPStatus.CREATED]
        else:
            assert response.status_code == HTTPStatus.CREATED
            response_data = response.json()
            assert response_data["name"] == name.strip()


@pytest.mark.usefixtures("api_client")
class TestUsersAPIBatch:
    """Пакетные тесты пользователей"""
    
    @allure.story("Пакетные операции")
    @allure.title("Создание и удаление пользователя")
    async def test_create_and_delete_flow(self, api_client, user_test_data):
        """Полный цикл: создание -> проверка -> удаление пользователя"""
        # Шаг 1: Создание пользователя
        create_response = await api_client.post("/api/users", json=user_test_data)
        assert create_response.status_code == HTTPStatus.CREATED
        
        user_id = create_response.json()["id"]
        
        # Шаг 2: Проверка создания
        get_response = await api_client.get(f"/api/users/{user_id}")
        assert get_response.status_code == HTTPStatus.OK
        
        # Шаг 3: Обновление пользователя
        update_data = {"job": "Updated Job"}
        update_response = await api_client.put(f"/api/users/{user_id}", json=update_data)
        assert update_response.status_code == HTTPStatus.OK
        
        # Шаг 4: Удаление пользователя
        delete_response = await api_client.delete(f"/api/users/{user_id}")
        assert delete_response.status_code == HTTPStatus.NO_CONTENT
        
        # Шаг 5: Проверка удаления
        verify_response = await api_client.get(f"/api/users/{user_id}")
        assert verify_response.status_code == HTTPStatus.NOT_FOUND


if __name__ == "__main__":
    # Запуск тестов напрямую
    pytest.main([__file__, "-v", "--tb=short"])
