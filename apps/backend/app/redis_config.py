import redis
from django.conf import settings

def get_redis_connection():
    """Get Redis connection with appropriate SSL configuration."""
    if settings.ENVIRONMENT != 'local':
        return redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            username='default',
            password=settings.REDIS_PASSWORD,
            ssl=True,
            db=0
        )
        
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        username='default',
        password=settings.REDIS_PASSWORD,
        db=0
    )

def get_channel_layer_config():
    """Get Django Channels layer configuration."""
    if settings.ENVIRONMENT != 'local':
        redis_url = f"rediss://:{settings.REDIS_PASSWORD}@{settings.REDIS_HOST}:{settings.REDIS_PORT}/0"
    else:
        redis_url = f"redis://:{settings.REDIS_PASSWORD}@{settings.REDIS_HOST}:{settings.REDIS_PORT}/0"

    return {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                "hosts": [redis_url],
            },
        }
    }
