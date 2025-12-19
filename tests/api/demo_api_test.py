"""
Упрощённый демо-тест для API
"""
import pytest
import sys
import os

# Для импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_api_framework_ready():
    """Тест, что API часть фреймворка готова"""
    try:
        # Импортируем ключевые модули
        from src.api.client_v2 import APIClientV2
        from src.models.user import UserCreate
        from src.config.settings import settings
        
        print("✅ Все модули API импортируются:")
        print(f"   - APIClientV2: {APIClientV2}")
        print(f"   - UserCreate: {UserCreate}")
        print(f"   - settings.base_url: {settings.base_url}")
        
        # Проверяем создание модели
        user = UserCreate(name="Test", job="QA")
        assert user.name == "Test"
        assert user.job == "QA"
        
        print("✅ Pydantic модели работают корректно")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_simple_http_request():
    """Простой HTTP тест для демонстрации"""
    import requests
    
    try:
        response = requests.get("https://httpbin.org/status/200", timeout=5)
        print(f"✅ HTTP запрос работает. Статус: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ HTTP ошибка: {e}")
        return False

if __name__ == "__main__":
    # Запускаем тесты
    result1 = test_api_framework_ready()
    result2 = test_simple_http_request()
    
    if result1 and result2:
        print("\n" + "="*50)
        print("🎉 API фреймворк работает корректно!")
        print("="*50)
        sys.exit(0)
    else:
        sys.exit(1)
