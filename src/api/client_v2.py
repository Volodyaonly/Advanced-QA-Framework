"""
Улучшенный HTTP клиент с поддержкой кэширования, rate limiting и circuit breaker
"""
import asyncio
import time
import hashlib
import pickle
from typing import Optional, Dict, Any, Union, List, Callable
from functools import wraps
from dataclasses import dataclass
from enum import Enum
import httpx
from httpx import AsyncClient, Timeout
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from circuitbreaker import circuit
import redis
from loguru import logger
import orjson

from src.config.settings import settings


class HTTPMethod(Enum):
    """HTTP методы"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class RequestMetrics:
    """Метрики запроса"""
    method: str
    url: str
    status_code: int
    response_time: float
    timestamp: float
    success: bool


class CacheManager:
    """Менеджер кэширования"""
    
    def __init__(self, use_redis: bool = False):
        self.use_redis = use_redis
        self.memory_cache = {}
        
        if use_redis and settings.redis_url:
            try:
                self.redis_client = redis.from_url(settings.redis_url)
                self.redis_client.ping()
                logger.info("Redis cache initialized")
            except Exception as e:
                logger.warning(f"Failed to connect to Redis: {e}. Using memory cache.")
                self.use_redis = False
    
    def _get_cache_key(self, method: str, url: str, params: dict, data: Any) -> str:
        """Генерация ключа кэша"""
        key_data = f"{method}:{url}:{str(params)}:{str(data)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Получение из кэша"""
        try:
            if self.use_redis:
                cached = self.redis_client.get(key)
                return pickle.loads(cached) if cached else None
            else:
                return self.memory_cache.get(key)
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 300):
        """Сохранение в кэш"""
        try:
            if self.use_redis:
                self.redis_client.setex(key, ttl, pickle.dumps(value))
            else:
                self.memory_cache[key] = value
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    def clear(self):
        """Очистка кэша"""
        if self.use_redis:
            self.redis_client.flushdb()
        else:
            self.memory_cache.clear()


class APIClientV2:
    """Улучшенный API клиент"""
    
    def __init__(self, base_url: Optional[str] = None, enable_cache: bool = True):
        self.base_url = base_url or settings.base_url
        self.cache_manager = CacheManager(enable_cache and settings.redis_url)
        self.enable_cache = enable_cache
        self.metrics: List[RequestMetrics] = []
        self._setup_client()
        
    def _setup_client(self):
        """Настройка клиента"""
        # Создаем транспорт с кастомными настройками
        self.client = AsyncClient(
            base_url=self.base_url,
            timeout=Timeout(
                connect=settings.api_timeout,
                read=settings.api_timeout,
                write=settings.api_timeout,
                pool=settings.api_timeout
            ),
            limits=httpx.Limits(
                max_keepalive_connections=5,
                max_connections=10
            ),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": f"Advanced-QA-Framework/2.0",
            }
        )
        
        if settings.bearer_token:
            self.client.headers["Authorization"] = f"Bearer {settings.bearer_token}"
        
        logger.info(f"API Client V2 initialized: {self.base_url}")
    
    def _record_metrics(self, method: str, url: str, status_code: int, 
                       response_time: float, success: bool):
        """Запись метрик"""
        metric = RequestMetrics(
            method=method,
            url=url,
            status_code=status_code,
            response_time=response_time,
            timestamp=time.time(),
            success=success
        )
        self.metrics.append(metric)
        
        # Логируем медленные запросы
        if response_time > 1.0:  # больше 1 секунды
            logger.warning(f"Slow request: {method} {url} took {response_time:.2f}s")
    
    @retry(
        stop=stop_after_attempt(settings.api_retries),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(
            (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError)
        )
    )
    @circuit(failure_threshold=5, expected_exception=httpx.HTTPError)
    async def _request(
        self,
        method: HTTPMethod,
        endpoint: str,
        use_cache: bool = False,
        cache_ttl: int = 300,
        **kwargs
    ) -> httpx.Response:
        """Базовый метод для выполнения HTTP запросов"""
        
        # Проверка кэша для GET запросов
        cache_key = None
        if use_cache and method == HTTPMethod.GET:
            cache_key = self.cache_manager._get_cache_key(
                method.value, endpoint, kwargs.get('params', {}), kwargs.get('json', {})
            )
            cached = self.cache_manager.get(cache_key)
            if cached:
                logger.info(f"Cache hit for: {method.value} {endpoint}")
                return cached
        
        # Логирование запроса
        logger.info(f"Making {method.value} request to: {endpoint}")
        if kwargs.get('json'):
            logger.debug(f"Request body: {kwargs['json']}")
        
        # Замер времени выполнения
        start_time = time.time()
        
        try:
            response = await self.client.request(
                method=method.value,
                url=endpoint,
                **kwargs
            )
            
            # Замер времени
            elapsed_time = time.time() - start_time
            
            # Запись метрик
            self._record_metrics(
                method.value,
                endpoint,
                response.status_code,
                elapsed_time,
                response.is_success
            )
            
            # Логирование ответа
            logger.info(f"Response: {response.status_code} (took {elapsed_time:.2f}s)")
            
            if response.status_code >= 400:
                logger.warning(f"Request failed: {response.status_code} - {response.text[:200]}")
            
            # Кэширование успешных GET запросов
            if (use_cache and method == HTTPMethod.GET and 
                response.is_success and cache_key):
                self.cache_manager.set(cache_key, response, cache_ttl)
            
            return response
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            logger.error(f"Request failed: {type(e).__name__}: {str(e)} (took {elapsed_time:.2f}s)")
            raise
    
    async def get(self, endpoint: str, **kwargs) -> httpx.Response:
        """GET запрос"""
        return await self._request(HTTPMethod.GET, endpoint, **kwargs)
    
    async def post(self, endpoint: str, **kwargs) -> httpx.Response:
        """POST запрос"""
        return await self._request(HTTPMethod.POST, endpoint, **kwargs)
    
    async def put(self, endpoint: str, **kwargs) -> httpx.Response:
        """PUT запрос"""
        return await self._request(HTTPMethod.PUT, endpoint, **kwargs)
    
    async def patch(self, endpoint: str, **kwargs) -> httpx.Response:
        """PATCH запрос"""
        return await self._request(HTTPMethod.PATCH, endpoint, **kwargs)
    
    async def delete(self, endpoint: str, **kwargs) -> httpx.Response:
        """DELETE запрос"""
        return await self._request(HTTPMethod.DELETE, endpoint, **kwargs)
    
    async def head(self, endpoint: str, **kwargs) -> httpx.Response:
        """HEAD запрос"""
        return await self._request(HTTPMethod.HEAD, endpoint, **kwargs)
    
    async def options(self, endpoint: str, **kwargs) -> httpx.Response:
        """OPTIONS запрос"""
        return await self._request(HTTPMethod.OPTIONS, endpoint, **kwargs)
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Получение сводки метрик"""
        if not self.metrics:
            return {}
        
        successful = [m for m in self.metrics if m.success]
        failed = [m for m in self.metrics if not m.success]
        
        return {
            "total_requests": len(self.metrics),
            "successful_requests": len(successful),
            "failed_requests": len(failed),
            "success_rate": (len(successful) / len(self.metrics)) * 100 if self.metrics else 0,
            "avg_response_time": sum(m.response_time for m in self.metrics) / len(self.metrics),
            "requests_by_method": {
                method: len([m for m in self.metrics if m.method == method])
                for method in set(m.method for m in self.metrics)
            }
        }
    
    def clear_cache(self):
        """Очистка кэша"""
        self.cache_manager.clear()
        logger.info("Cache cleared")
    
    async def close(self):
        """Закрытие клиента"""
        await self.client.aclose()
        logger.info("API Client closed")


# Создаём синглтон клиента
_api_client_instance: Optional[APIClientV2] = None

async def get_api_client() -> APIClientV2:
    """Получение экземпляра API клиента (синглтон)"""
    global _api_client_instance
    if _api_client_instance is None:
        _api_client_instance = APIClientV2()
    return _api_client_instance

if __name__ == "__main__":
    # Пример использования
    async def example():
        client = APIClientV2(base_url="https://reqres.in")
        try:
            response = await client.get("/api/users/2")
            print(f"Status: {response.status_code}")
            print(f"Data: {response.json()}")
        finally:
            await client.close()
    
    asyncio.run(example())
