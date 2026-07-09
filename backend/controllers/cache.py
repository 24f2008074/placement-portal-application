from flask_caching import Cache

cache = Cache(config={
    'CACHE_TYPE': 'RedisCache',
    'CACHE_REDIS_HOST': 'localhost',
    'CACHE_REDIS_PORT': 6379,
    'CACHE_REDIS_DB': 1, # Using DB 1 to keep it separate from Celery (which uses DB 0)
    'CACHE_DEFAULT_TIMEOUT': 60
})