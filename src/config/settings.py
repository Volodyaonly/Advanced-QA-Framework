# settings.py - конфигурация фреймворка
import os
from typing import Optional

class Settings:
    """Настройки проекта"""
    
    def __init__(self):
        # Основные настройки
        self.base_url: str = os.getenv("BASE_URL", "https://reqres.in")
        self.ui_base_url: str = os.getenv("UI_BASE_URL", "https://demoqa.com")
        
        # API настройки
        self.api_timeout: int = int(os.getenv("API_TIMEOUT", "30"))
        self.api_retries: int = int(os.getenv("API_RETRIES", "3"))
        
        # UI настройки
        self.wait_timeout: int = int(os.getenv("WAIT_TIMEOUT", "30"))
        
        # Аутентификация
        self.bearer_token: Optional[str] = os.getenv("BEARER_TOKEN")
        
        # Базы данных
        self.redis_url: Optional[str] = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        
        # Логирование
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
        
        # Тестовые данные
        self.test_data_path: str = os.getenv("TEST_DATA_PATH", "data/test_data")
        
        # Отчеты
        self.reports_dir: str = os.getenv("REPORTS_DIR", "reports")

# Создаем экземпляр настроек
settings = Settings()
