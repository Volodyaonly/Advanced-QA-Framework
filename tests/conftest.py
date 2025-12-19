import pytest
import asyncio
from faker import Faker
from src.api.client_v2 import APIClientV2


@pytest.fixture(scope="session")
def event_loop():
    """Создание event loop для асинхронных тестов"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def api_client():
    """Фикстура асинхронного API клиента"""
    client = APIClientV2(base_url="https://reqres.in")
    yield client
    await client.close()


@pytest.fixture
def faker():
    """Фикстура генератора тестовых данных"""
    return Faker()


@pytest.fixture
def user_test_data(faker):
    """Тестовые данные пользователя"""
    return {
        "name": faker.name(),
        "email": faker.email(),
        "job": faker.job(),
        "age": faker.random_int(min=18, max=65),
        "city": faker.city()
    }
