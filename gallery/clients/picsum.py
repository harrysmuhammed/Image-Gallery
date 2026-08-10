import logging
from urllib.parse import urlencode
from typing import Optional

from gallery.infrastructure.cache import ImageCache
from gallery.infrastructure.http_client import HTTPClient


logger = logging.getLogger(__name__)


class PicsumClient:
    """
    Client responsible for communicating with PicSUM.
    """

    PICSUM_BASE_URL = "https://picsum.dev"

    def __init__(
            self,
            http_client=None,
            cache=None,
    ):
        self.http_client = (
            http_client or HTTPClient()
        )

        self.cache = (
            cache or ImageCache()
        )

    def build_image_url(
        self,
        width: int,
        height: int,
        grayscale: bool = False,
        blur: Optional[int] = None,
    ) -> str:

        url = (
            f"{self.PICSUM_BASE_URL}/"
            f"{width}/{height}"
        )

        params = {}

        if grayscale:
            params["grayscale"] = "true"

        if blur is not None:
            params["blur"] = str(blur)

        if params:
            url += "?" + urlencode(params)

        return url

    def get_image(
            self,
            image_key: int,
            width: int,
            height: int,
            grayscale: bool = False,
            blur: Optional[int] = None,
    ):

        url = self.build_image_url(
            width=width,
            height=height,
            grayscale=grayscale,
            blur=blur,
        )

        cache_key = self.cache.generate_key(
            {
                "image_id": image_key,
                "width": width,
                "height": height,
                "grayscale": grayscale,
                "blur": blur,
            }
        )

        cached = self.cache.get(
            cache_key
        )

        if cached:

            logger.info(
                "image_cache_hit",
                extra={
                    "image_key": image_key,
                    "cache_key": cache_key,
                    "width": width,
                    "height": height,
                    "grayscale": grayscale,
                    "blur": blur,
                },
            )

            return cached

        logger.info(
            "image_cache_miss",
            extra={
                "image_key": image_key,
                "cache_key": cache_key,
            },
        )

        logger.info(
            "picsum_request",
            extra={
                "image_key": image_key,
                "url": url,
                "width": width,
                "height": height,
                "grayscale": grayscale,
                "blur": blur,
            },
        )

        result = self.http_client.get(
            url
        )

        if result:

            logger.info(
                "picsum_response_success",
                extra={
                    "image_key": image_key,
                    "cache_key": cache_key,
                },
            )

            self.cache.set(
                cache_key,
                result["content"],
                result["content_type"],
            )

            self.cache.set_fallback(
                cache_key,
                result["content"],
                result["content_type"],
            )

            return result

        logger.warning(
            "picsum_response_failure",
            extra={
                "image_key": image_key,
                "cache_key": cache_key,
            },
        )

        fallback = self.cache.get_fallback(
            cache_key
        )

        if fallback:

            logger.warning(
                "image_cache_fallback",
                extra={
                    "image_key": image_key,
                    "cache_key": cache_key,
                },
            )

            return fallback

        logger.error(
            "image_unavailable",
            extra={
                "image_key": image_key,
                "cache_key": cache_key,
            },
        )

        return None
