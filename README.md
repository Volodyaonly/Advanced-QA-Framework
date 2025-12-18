# 🚀 Advanced QA Framework v2.0

Профессиональный фреймворк для автоматизированного тестирования с поддержкой API, UI, Mobile, Performance и Security тестирования.

## 📋 Содержание
- [Особенности](#особенности)
- [Структура проекта](#структура-проекта)
- [Быстрый старт](#быстрый-старт)
- [Команды](#команды)
- [Конфигурация](#конфигурация)
- [Примеры тестов](#примеры-тестов)
- [CI/CD](#cicd)
- [Документация](#документация)
- [Поддерживаемые технологии](#поддерживаемые-технологии)
- [Лицензия](#лицензия)

## ✨ Особенности

### 🏗️ Архитектура
- **Модульная архитектура** - разделение на API, UI, DB, Mobile и другие модули
- **Поддержка async/await** - современный асинхронный код
- **Мультидрайверность** - Selenium, Playwright, Appium в одном фреймворке
- **Кэширование запросов** - встроенный Redis и in-memory кэш
- **Circuit Breaker** - автоматическое отключение неработающих сервисов

### 📊 Отчетность
- **Allure Reports** - подробные отчеты с графиками и историей
- **HTML отчеты** - автономные HTML файлы
- **JUnit XML** - совместимость с CI системами
- **Slack/Email уведомления** - мгновенные оповещения о результатах

### 🛠️ Инструменты
- **Docker поддержка** - готовые контейнеры для тестирования
- **Selenium Grid** - распределенное тестирование
- **Mock серверы** - WireMock для мокинга API
- **Базы данных** - PostgreSQL, MySQL, Redis, MongoDB

### 🔒 Безопасность
- **Security тесты** - SQL инъекции, XSS, CSRF
- **Сканирование уязвимостей** - интеграция с OWASP ZAP
- **Аудит зависимостей** - автоматическая проверка vulnerabilities

## 📁 Структура проекта

\\\
advanced-qa-framework/
├── src/                          # Исходный код фреймворка
│   ├── api/                      # API клиенты и утилиты
│   ├── ui/                       # Page Objects и WebDriver
│   ├── db/                       # Работа с базами данных
│   ├── mobile/                   # Mobile тестирование
│   ├── performance/              # Performance тестирование
│   ├── security/                 # Security тестирование
│   ├── utils/                    # Вспомогательные утилиты
│   ├── models/                   # Pydantic модели
│   └── config/                   # Конфигурация
├── tests/                        # Тестовые сценарии
│   ├── api/                      # API тесты
│   ├── ui/                       # UI тесты
│   ├── integration/              # Интеграционные тесты
│   ├── performance/              # Performance тесты
│   ├── security/                 # Security тесты
│   └── data/                     # Тестовые данные
├── configs/                      # Конфигурационные файлы
├── docker/                       # Docker конфигурации
├── docs/                         # Документация
├── reports/                      # Отчеты
├── allure-results/               # Allure результаты
├── screenshots/                  # Скриншоты тестов
├── videos/                       # Видео записи тестов
├── logs/                         # Логи выполнения
└── data/                         # Тестовые данные
\\\

## 🚀 Быстрый старт

### Предварительные требования
- Python 3.9+
- pip 20.0+
- Git
- Docker (опционально)

### Установка

1. **Клонирование и настройка:**
\\\ash
# Клонирование репозитория
git clone <repository-url>
cd advanced-qa-framework

# Установка зависимостей
make install
# или
pip install -r requirements.txt
\\\

2. **Инициализация проекта:**
\\\ash
# Автоматическая инициализация
python init_project.py

# Или ручная настройка
cp .env.example .env
# Отредактируйте .env файл под свои нужды
\\\

3. **Запуск тестов:**
\\\ash
# Запуск всех тестов
make test

# Запуск только API тестов
make api-tests

# Запуск только UI тестов
make ui-tests

# Запуск в Docker
make docker-run
\\\

## 📖 Команды

### Основные команды
\\\ash
# Показать все команды
make help

# Установка зависимостей
make install          # Production зависимости
make dev-install      # Все зависимости включая dev

# Тестирование
make test             # Все тесты
make api-tests        # Только API тесты
make ui-tests         # Только UI тесты
make performance      # Performance тесты
make security         # Security тесты
make smoke            # Smoke тесты
make regression       # Regression тесты

# Качество кода
make lint             # Проверка стиля кода
make format           # Форматирование кода
make type-check       # Проверка типов
make security-check   # Проверка безопасности

# Docker
make docker-build     # Сборка Docker образа
make docker-run       # Запуск в Docker
make docker-clean     # Очистка Docker

# Отчеты
make allure-report    # Генерация Allure отчета
make html-report      # Генерация HTML отчета
make coverage         # Отчет о покрытии кода

# Утилиты
make clean            # Очистка проекта
make docs             # Генерация документации
make update-deps      # Обновление зависимостей
\\\

### Скрипты Python
\\\ash
# Инициализация проекта
python init_project.py

# Запуск тестов с кастомными параметрами
python run_tests.py all --parallel
python run_tests.py api
python run_tests.py ui --browser=firefox
python run_tests.py perf --users=200
\\\

## ⚙️ Конфигурация

### Файлы конфигурации
- \configs/config.yaml\ - основной конфигурационный файл
- \.env\ - переменные окружения
- \pyproject.toml\ - настройки инструментов разработки

### Поддерживаемые окружения
\\\yaml
environments:
  dev:      # Разработка
  staging:  # Предпродакшн
  prod:     # Продакшн
\\\

### Браузеры
\\\yaml
browsers:
  chrome:    # Google Chrome
  firefox:   # Mozilla Firefox
  edge:      # Microsoft Edge
  webkit:    # WebKit (Safari)
\\\

## 📝 Примеры тестов

### API тест (асинхронный)
\\\python
import pytest
import allure
from src.api.client_v2 import APIClientV2

@allure.epic("User Management")
class TestUsersAPI:
    
    @pytest.fixture
    async def api_client(self):
        client = APIClientV2(base_url="https://api.example.com")
        yield client
        await client.close()
    
    async def test_create_user(self, api_client):
        """Тест создания пользователя"""
        user_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "job": "QA Engineer"
        }
        
        response = await api_client.post("/users", json=user_data)
        
        assert response.status_code == 201
        assert response.json()["name"] == user_data["name"]
\\\

### UI тест с Page Object
\\\python
from src.ui.pages.base_page_v2 import BasePageV2, ElementDescriptor
from src.ui.pages.login_page import LoginPage

class TestLogin:
    
    def test_successful_login(self, browser):
        """Тест успешного логина"""
        login_page = LoginPage(browser)
        
        login_page.open()
        login_page.login("username", "password")
        
        assert login_page.is_logged_in()
        assert login_page.get_welcome_message() == "Welcome back!"
\\\

### Performance тест
\\\python
from locust import HttpUser, task, between

class WebsiteUser(HttpUser):
    wait_time = between(1, 5)
    
    @task
    def load_homepage(self):
        self.client.get("/")
    
    @task(3)
    def load_products(self):
        self.client.get("/products")
    
    @task(2)
    def add_to_cart(self):
        self.client.post("/cart/add", json={"product_id": 1})
\\\

## 🔄 CI/CD

### GitHub Actions
Фреймворк включает готовые workflow для:
- **Code Quality** - проверка кода, линтинг, типизация
- **API Tests** - тестирование API на разных версиях Python
- **UI Tests** - кросс-браузерное тестирование
- **Performance Tests** - нагрузочное тестирование
- **Security Tests** - проверка безопасности
- **Allure Reports** - автоматическая генерация отчетов
- **Deploy to GitHub Pages** - публикация отчетов

### Jenkins
Готовые Jenkinsfile и Docker контейнеры для:
- **Pipeline as Code** - многоступенчатый пайплайн
- **Parallel Execution** - параллельный запуск тестов
- **Docker Agents** - изолированные окружения
- **Slack Notifications** - уведомления о результатах

## 📚 Документация

### Генерация документации
\\\ash
# Генерация API документации
make docs

# Документация будет доступна в docs/api/
# Откройте docs/api/index.html в браузере
\\\

### Встроенная документация
- Все модули документированы с помощью docstrings
- Поддержка Google Style и reStructuredText
- Автоматическая генерация с помощью pdoc

## 🛠️ Поддерживаемые технологии

### Тестирование
- **API**: REST, GraphQL, WebSocket, gRPC
- **UI**: Selenium, Playwright, Cypress (через интеграцию)
- **Mobile**: Appium (Android/iOS)
- **Performance**: Locust, k6, Gatling
- **Security**: OWASP ZAP, Burp Suite
- **Database**: PostgreSQL, MySQL, MongoDB, Redis

### Инфраструктура
- **CI/CD**: GitHub Actions, Jenkins, GitLab CI
- **Контейнеризация**: Docker, Kubernetes
- **Оркестрация**: Docker Compose, Kubernetes Manifests
- **Мониторинг**: Prometheus, Grafana, ELK Stack

### Разработка
- **Языки**: Python 3.9+
- **Фреймворки**: pytest, unittest
- **Статический анализ**: mypy, pylint, flake8
- **Форматирование**: black, isort
- **Тестирование**: pytest, hypothesis, factory_boy

## 📊 Отчеты и мониторинг

### Allure Reports
\\\ash
# Генерация отчета
make allure-report

# Отчет включает:
# - Историю выполнения тестов
# - Графики и диаграммы
# - Прикрепленные скриншоты и логи
# - Группировку по функциональности
\\\

### Мониторинг в реальном времени
- **Live Dashboards** - дашборды для мониторинга тестов
- **Alerting** - уведомления о падениях тестов
- **Metrics** - метрики производительности и стабильности

## 🤝 Вклад в проект

### Установка для разработки
\\\ash
# Клонирование репозитория
git clone <repository-url>
cd advanced-qa-framework

# Установка dev зависимостей
make dev-install

# Установка pre-commit хуков
pre-commit install

# Запуск тестового набора
make test
\\\

### Правила коммитов
- Используйте Conventional Commits
- Пишите осмысленные сообщения коммитов
- Добавляйте тесты для нового функционала
- Обновляйте документацию

### Code Review
- Все изменения проходят code review
- Обязательно прохождение CI пайплайна
- Требуется минимум 1 approve

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. Подробнее см. в файле LICENSE.

## 👥 Авторы

- **Команда QA Automation** - [team@example.com](mailto:team@example.com)
- **Поддержка**: [support@example.com](mailto:support@example.com)

## 🔗 Полезные ссылки

- [Документация](docs/README.md)
- [API Reference](docs/api/index.html)
- [Примеры тестов](tests/examples/)
- [Часто задаваемые вопросы](docs/FAQ.md)
- [Багрепорты](https://github.com/your-repo/issues)

---

**⭐ Если этот проект вам помог, не забудьте поставить звезду на GitHub!**
