"""
Современный базовый класс Page Object с поддержкой Playwright и Appium
"""
from typing import Optional, Union, Tuple, List, Any, Callable
from enum import Enum
from datetime import datetime
from pathlib import Path
import asyncio
from contextlib import asynccontextmanager

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from appium.webdriver.webdriver import WebDriver as AppiumDriver
from playwright.async_api import Page as PlaywrightPage
from loguru import logger
import allure

from src.config.settings import settings


class DriverType(Enum):
    """Типы драйверов"""
    SELENIUM = "selenium"
    PLAYWRIGHT = "playwright"
    APPIUM = "appium"


class LocatorStrategy(Enum):
    """Стратегии поиска элементов"""
    ID = "id"
    XPATH = "xpath"
    CSS = "css selector"
    NAME = "name"
    CLASS = "class name"
    TAG = "tag name"
    LINK_TEXT = "link text"
    PARTIAL_LINK = "partial link text"
    ACCESSIBILITY_ID = "accessibility id"
    ANDROID_UIAUTOMATOR = "-android uiautomator"
    IOS_PREDICATE = "-ios predicate string"
    IOS_CLASS_CHAIN = "-ios class chain"


@dataclass
class ElementDescriptor:
    """Дескриптор элемента с метаданными"""
    name: str
    locator: Tuple[LocatorStrategy, str]
    description: str = ""
    timeout: Optional[int] = None
    screenshot_on_action: bool = True


class BasePageV2:
    """Современный базовый класс для всех страниц"""
    
    def __init__(
        self,
        driver: Union[WebDriver, PlaywrightPage, AppiumDriver],
        driver_type: DriverType = DriverType.SELENIUM
    ):
        self.driver = driver
        self.driver_type = driver_type
        self.log = logger.bind(page=self.__class__.__name__)
        self._screenshot_counter = 0
        
        if driver_type == DriverType.SELENIUM:
            self.wait = WebDriverWait(driver, settings.wait_timeout)
        elif driver_type == DriverType.APPIUM:
            self.wait = WebDriverWait(driver, settings.wait_timeout)
        
        logger.info(f"Page '{self.__class__.__name__}' initialized with {driver_type.value}")
    
    @property
    def page_url(self) -> str:
        """URL страницы (должен быть переопределен в наследниках)"""
        return ""
    
    # ===== Navigation Methods =====
    def open(self, url: Optional[str] = None, **query_params) -> 'BasePageV2':
        """Открытие страницы с поддержкой query параметров"""
        page_url = url or self.page_url
        
        if query_params:
            import urllib.parse
            url_parts = list(urllib.parse.urlparse(page_url))
            query = dict(urllib.parse.parse_qsl(url_parts[4]))
            query.update(query_params)
            url_parts[4] = urllib.parse.urlencode(query)
            page_url = urllib.parse.urlunparse(url_parts)
        
        self.log.info(f"Opening page: {page_url}")
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            self.driver.get(page_url)
        elif self.driver_type == DriverType.PLAYWRIGHT:
            asyncio.run(self._playwright_goto(page_url))
        
        self._take_screenshot("page_opened")
        return self
    
    async def _playwright_goto(self, url: str):
        """Навигация для Playwright"""
        if isinstance(self.driver, PlaywrightPage):
            await self.driver.goto(url)
    
    def refresh(self) -> 'BasePageV2':
        """Обновление страницы"""
        self.log.info("Refreshing page")
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            self.driver.refresh()
        elif self.driver_type == DriverType.PLAYWRIGHT:
            asyncio.run(self._playwright_reload())
        
        return self
    
    async def _playwright_reload(self):
        """Обновление для Playwright"""
        if isinstance(self.driver, PlaywrightPage):
            await self.driver.reload()
    
    # ===== Element Methods =====
    def find_element(
        self,
        descriptor: ElementDescriptor,
        timeout: Optional[int] = None
    ) -> Union[WebElement, Any]:
        """Поиск элемента по дескриптору"""
        strategy, value = descriptor.locator
        
        try:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
                
                # Поддержка разных стратегий для Appium
                if self.driver_type == DriverType.APPIUM:
                    if strategy in [LocatorStrategy.ANDROID_UIAUTOMATOR, 
                                   LocatorStrategy.IOS_PREDICATE,
                                   LocatorStrategy.IOS_CLASS_CHAIN]:
                        return self.driver.find_element(strategy.value, value)
                
                # Стандартные стратегии Selenium
                condition = EC.presence_of_element_located((strategy.value, value))
                element = wait.until(condition)
                
            elif self.driver_type == DriverType.PLAYWRIGHT:
                element = asyncio.run(self._playwright_find_element(strategy, value))
            
            self.log.debug(f"Found element: {descriptor.name}")
            return element
            
        except (TimeoutException, NoSuchElementException) as e:
            self.log.error(f"Element not found: {descriptor.name} ({strategy.value}: {value})")
            self._take_screenshot(f"element_not_found_{descriptor.name}")
            raise
    
    async def _playwright_find_element(self, strategy: LocatorStrategy, value: str):
        """Поиск элемента для Playwright"""
        if strategy == LocatorStrategy.CSS:
            return await self.driver.query_selector(value)
        elif strategy == LocatorStrategy.XPATH:
            return await self.driver.query_selector(f"xpath={value}")
        elif strategy == LocatorStrategy.ID:
            return await self.driver.query_selector(f"#{value}")
        else:
            raise ValueError(f"Unsupported locator strategy for Playwright: {strategy}")
    
    def find_elements(
        self,
        descriptor: ElementDescriptor,
        timeout: Optional[int] = None
    ) -> List[Union[WebElement, Any]]:
        """Поиск нескольких элементов"""
        strategy, value = descriptor.locator
        
        try:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
                condition = EC.presence_of_all_elements_located((strategy.value, value))
                elements = wait.until(condition)
                
            elif self.driver_type == DriverType.PLAYWRIGHT:
                elements = asyncio.run(self._playwright_find_elements(strategy, value))
            
            self.log.debug(f"Found {len(elements)} elements: {descriptor.name}")
            return elements
            
        except (TimeoutException, NoSuchElementException) as e:
            self.log.error(f"Elements not found: {descriptor.name}")
            return []
    
    async def _playwright_find_elements(self, strategy: LocatorStrategy, value: str):
        """Поиск элементов для Playwright"""
        if strategy == LocatorStrategy.CSS:
            return await self.driver.query_selector_all(value)
        elif strategy == LocatorStrategy.XPATH:
            return await self.driver.query_selector_all(f"xpath={value}")
        else:
            raise ValueError(f"Unsupported locator strategy for Playwright: {strategy}")
    
    # ===== Action Methods =====
    def click(self, descriptor: ElementDescriptor) -> 'BasePageV2':
        """Клик по элементу"""
        element = self.find_element(descriptor)
        
        with allure.step(f"Click on {descriptor.name}"):
            self.log.debug(f"Clicking element: {descriptor.name}")
            
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                element.click()
            elif self.driver_type == DriverType.PLAYWRIGHT:
                asyncio.run(element.click())
            
            if descriptor.screenshot_on_action:
                self._take_screenshot(f"click_{descriptor.name}")
        
        return self
    
    def type_text(
        self,
        descriptor: ElementDescriptor,
        text: str,
        clear: bool = True,
        slow_typing: bool = False
    ) -> 'BasePageV2':
        """Ввод текста в поле"""
        element = self.find_element(descriptor)
        
        with allure.step(f"Type '{text}' into {descriptor.name}"):
            self.log.debug(f"Typing text '{text}' into: {descriptor.name}")
            
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                if clear:
                    element.clear()
                
                if slow_typing:
                    for char in text:
                        element.send_keys(char)
                        time.sleep(0.1)  # небольшая задержка для имитации человека
                else:
                    element.send_keys(text)
                    
            elif self.driver_type == DriverType.PLAYWRIGHT:
                if clear:
                    asyncio.run(element.fill(""))
                asyncio.run(element.type(text, delay=100 if slow_typing else 0))
            
            if descriptor.screenshot_on_action:
                self._take_screenshot(f"type_{descriptor.name}")
        
        return self
    
    def get_text(self, descriptor: ElementDescriptor) -> str:
        """Получение текста элемента"""
        element = self.find_element(descriptor)
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            text = element.text
        elif self.driver_type == DriverType.PLAYWRIGHT:
            text = asyncio.run(element.text_content()) or ""
        
        self.log.debug(f"Got text '{text}' from: {descriptor.name}")
        return text.strip()
    
    def get_attribute(self, descriptor: ElementDescriptor, attribute: str) -> str:
        """Получение атрибута элемента"""
        element = self.find_element(descriptor)
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            value = element.get_attribute(attribute)
        elif self.driver_type == DriverType.PLAYWRIGHT:
            value = asyncio.run(element.get_attribute(attribute))
        
        self.log.debug(f"Got attribute '{attribute}={value}' from: {descriptor.name}")
        return value or ""
    
    # ===== Validation Methods =====
    def is_element_present(
        self,
        descriptor: ElementDescriptor,
        timeout: Optional[int] = None
    ) -> bool:
        """Проверка наличия элемента"""
        try:
            self.find_element(descriptor, timeout)
            return True
        except (TimeoutException, NoSuchElementException):
            return False
    
    def is_element_visible(
        self,
        descriptor: ElementDescriptor,
        timeout: Optional[int] = None
    ) -> bool:
        """Проверка видимости элемента"""
        try:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
                wait.until(EC.visibility_of_element_located(descriptor.locator))
                return True
            elif self.driver_type == DriverType.PLAYWRIGHT:
                element = self.find_element(descriptor, timeout)
                return asyncio.run(element.is_visible())
        except (TimeoutException, NoSuchElementException):
            return False
    
    def wait_for_element_to_disappear(
        self,
        descriptor: ElementDescriptor,
        timeout: Optional[int] = None
    ):
        """Ожидание исчезновения элемента"""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        
        try:
            wait.until(EC.invisibility_of_element_located(descriptor.locator))
            self.log.debug(f"Element disappeared: {descriptor.name}")
        except TimeoutException:
            self.log.warning(f"Element still present: {descriptor.name}")
    
    # ===== Screenshot and Video Methods =====
    def _take_screenshot(self, name: str) -> str:
        """Создание скриншота"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}_{self._screenshot_counter:03d}.png"
        screenshot_path = Path("screenshots") / filename
        screenshot_path.parent.mkdir(exist_ok=True)
        
        try:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                self.driver.save_screenshot(str(screenshot_path))
            elif self.driver_type == DriverType.PLAYWRIGHT:
                asyncio.run(self.driver.screenshot(path=str(screenshot_path)))
            
            # Прикрепляем скриншот к Allure отчету
            allure.attach.file(
                str(screenshot_path),
                name=name,
                attachment_type=allure.attachment_type.PNG
            )
            
            self._screenshot_counter += 1
            self.log.info(f"Screenshot saved: {screenshot_path}")
            return str(screenshot_path)
            
        except Exception as e:
            self.log.error(f"Failed to take screenshot: {e}")
            return ""
    
    def start_video_recording(self, name: str) -> str:
        """Начать запись видео"""
        if self.driver_type == DriverType.PLAYWRIGHT:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_path = Path("videos") / f"{name}_{timestamp}.webm"
            video_path.parent.mkdir(exist_ok=True)
            
            # Для Playwright запись видео включается через контекст
            self.log.info(f"Video recording started: {video_path}")
            return str(video_path)
        
        self.log.warning("Video recording only supported for Playwright")
        return ""
    
    # ===== JavaScript Methods =====
    def execute_script(self, script: str, *args) -> Any:
        """Выполнение JavaScript"""
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            result = self.driver.execute_script(script, *args)
        elif self.driver_type == DriverType.PLAYWRIGHT:
            result = asyncio.run(self.driver.evaluate(script, *args))
        
        self.log.debug(f"Executed script: {script[:50]}...")
        return result
    
    def scroll_to_element(self, descriptor: ElementDescriptor) -> 'BasePageV2':
        """Прокрутка к элементу"""
        element = self.find_element(descriptor)
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        elif self.driver_type == DriverType.PLAYWRIGHT:
            asyncio.run(element.scroll_into_view_if_needed())
        
        self.log.debug(f"Scrolled to element: {descriptor.name}")
        return self
    
    # ===== Context Methods =====
    @asynccontextmanager
    async def switch_to_frame(self, descriptor: ElementDescriptor):
        """Контекстный менеджер для работы с iframe"""
        element = self.find_element(descriptor)
        
        try:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                self.driver.switch_to.frame(element)
                self.log.debug(f"Switched to frame: {descriptor.name}")
                yield
            elif self.driver_type == DriverType.PLAYWRIGHT:
                frame = await element.content_frame()
                if frame:
                    self.driver = frame
                    yield
                else:
                    raise ValueError("Element is not a frame")
        finally:
            if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
                self.driver.switch_to.default_content()
            elif self.driver_type == DriverType.PLAYWRIGHT:
                # Возвращаемся к основному контексту
                pass
    
    def switch_to_new_tab(self):
        """Переключение на новую вкладку"""
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            handles = self.driver.window_handles
            if len(handles) > 1:
                self.driver.switch_to.window(handles[-1])
        elif self.driver_type == DriverType.PLAYWRIGHT:
            # Playwright автоматически управляет контекстами
            pass
        
        self.log.debug("Switched to new tab")
    
    # ===== Utility Methods =====
    def wait_for_page_load(self, timeout: int = 30):
        """Ожидание загрузки страницы"""
        self.log.debug("Waiting for page to load")
        
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        elif self.driver_type == DriverType.PLAYWRIGHT:
            asyncio.run(self.driver.wait_for_load_state("networkidle"))
    
    def get_page_source(self) -> str:
        """Получение исходного кода страницы"""
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            return self.driver.page_source
        elif self.driver_type == DriverType.PLAYWRIGHT:
            return asyncio.run(self.driver.content())
    
    def get_current_url(self) -> str:
        """Получение текущего URL"""
        if self.driver_type in [DriverType.SELENIUM, DriverType.APPIUM]:
            return self.driver.current_url
        elif self.driver_type == DriverType.PLAYWRIGHT:
            return self.driver.url


# Декораторы для улучшения работы с элементами
def element(descriptor: ElementDescriptor):
    """Декоратор для объявления элементов как свойств"""
    def decorator(func):
        @wraps(func)
        def wrapper(self):
            return self.find_element(descriptor)
        return wrapper
    return decorator


def elements(descriptor: ElementDescriptor):
    """Декоратор для объявления списка элементов"""
    def decorator(func):
        @wraps(func)
        def wrapper(self):
            return self.find_elements(descriptor)
        return wrapper
    return decorator


def requires_element(descriptor: ElementDescriptor):
    """Декоратор для проверки наличия элемента перед выполнением метода"""
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            if not self.is_element_present(descriptor):
                raise AssertionError(f"Required element '{descriptor.name}' not found")
            return func(self, *args, **kwargs)
        return wrapper
    return decorator
