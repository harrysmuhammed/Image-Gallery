import logging

import requests
from django.conf import settings
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential


logger = logging.getLogger(__name__)


class HTTPClient:

    @retry(
        retry=retry_if_exception_type(
            (
                    requests.exceptions.Timeout,
                    requests.exceptions.ConnectionError,
                    requests.exceptions.HTTPError,
            )
        ),
        stop=stop_after_attempt(
            settings.PICSUM_MAX_RETRIES
        ),
        wait=wait_exponential(
            multiplier=1,
            min=1,
            max=5,
        ),
        reraise=True,
    )
    def _request(
            self,
            url: str,
    ):

        logger.info(
            "upstream_request",
            extra={
                "url": url,
            },
        )

        response = requests.get(
            url,
            timeout=settings.PICSUM_TIMEOUT,
        )

        if response.status_code >= 500:
            logger.warning(
                "upstream_server_error",
                extra={
                    "status_code": response.status_code,
                    "url": url,
                },
            )

            raise requests.exceptions.HTTPError(
                f"Upstream returned {response.status_code}"
            )

        return response

    def get(
            self,
            url: str,
    ):

        try:

            response = self._request(url)

        except (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError,
        ) as exc:

            logger.error(
                "upstream_request_failed",
                extra={
                    "url": url,
                    "error": type(exc).__name__,
                },
            )

            return None

        if response.status_code != 200:
            logger.warning(
                "upstream_non_success",
                extra={
                    "status_code": response.status_code,
                    "url": url,
                },
            )

            return None

        logger.info(
            "upstream_response_success",
            extra={
                "status_code": response.status_code,
                "url": url,
            },
        )

        return {
            "content": response.content,
            "content_type": response.headers.get(
                "Content-Type",
                "image/jpeg",
            ),
        }
