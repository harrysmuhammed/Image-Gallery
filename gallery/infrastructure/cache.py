import hashlib
import json
import logging

from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


class ImageCache:

    def generate_key(
        self,
        data: dict,
    ) -> str:

        raw = json.dumps(
            data,
            sort_keys=True,
        )

        return (
            "image:"
            + hashlib.md5(
                raw.encode()
            ).hexdigest()
        )


    def get(
        self,
        key: str,
    ):
        value = cache.get(key)

        if value is not None:
            logger.info(
                "cache_hit",
                extra={
                    "cache_key": key,
                    "cache_type": "image",
                },
            )
        else:
            logger.info(
                "cache_miss",
                extra={
                    "cache_key": key,
                    "cache_type": "image",
                },
            )

        return value

    def set(
            self,
            key: str,
            content,
            content_type: str,
    ):
        cache.set(
            key,
            {
                "content": content,
                "content_type": content_type,
            },
            settings.CACHE_TTL,
        )

        logger.info(
            "cache_store",
            extra={
                "cache_key": key,
                "cache_type": "image",
                "ttl": settings.CACHE_TTL,
            },
        )

    def set_fallback(
            self,
            key,
            content,
            content_type,
    ):
        """
                Store stale fallback copy.

                Used when upstream service is unavailable.
                """

        fallback_key = f"fallback:{key}"

        cache.set(
            fallback_key,
            {
                "content": content,
                "content_type": content_type,
            },
            settings.STALE_CACHE_TTL,
        )

        logger.info(
            "cache_store",
            extra={
                "cache_key": fallback_key,
                "cache_type": "fallback",
                "ttl": settings.STALE_CACHE_TTL,
            },
        )

    def get_fallback(
            self,
            key,
    ):

        """
        Retrieve stale cached image.
        """

        fallback_key = f"fallback:{key}"

        value = cache.get(
            fallback_key
        )

        if value is not None:
            logger.warning(
                "fallback_cache_hit",
                extra={
                    "cache_key": fallback_key,
                    "cache_type": "fallback",
                },
            )

        else:
            logger.warning(
                "fallback_cache_miss",
                extra={
                    "cache_key": fallback_key,
                    "cache_type": "fallback",
                },
            )

        return value
