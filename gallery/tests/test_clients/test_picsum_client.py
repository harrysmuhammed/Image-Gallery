from django.test import SimpleTestCase
from unittest.mock import Mock

from gallery.clients.picsum import PicsumClient

class PicsumClientTest(SimpleTestCase):

    def test_successful_image_fetch(self):

        http_client = Mock()

        http_client.get.return_value = {
            "content_type": "image/jpeg",
            "content": b"fake-image-data"
        }

        client = PicsumClient(http_client=http_client)

        result = client.get_image(
            image_key=1,
            width=600,
            height=600,
            grayscale=False,
            blur=None,
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["content"], b"fake-image-data")
        self.assertEqual(result["content_type"], "image/jpeg")

        http_client.get.assert_called_once()

    def test_build_image_url(self):
        client = PicsumClient(
            http_client=Mock(),
            cache=Mock(),
        )

        url = client.build_image_url(
            width=600,
            height=400,
        )

        self.assertEqual(
            url,
            "https://picsum.dev/600/400",
        )

    def test_build_image_url_with_grayscale(self):
        client = PicsumClient(
            http_client=Mock(),
            cache=Mock(),
        )

        url = client.build_image_url(
            width=600,
            height=400,
            grayscale=True,
        )

        self.assertEqual(
            url,
            "https://picsum.dev/600/400?grayscale=true",
        )

    def test_build_image_url_with_blur(self):
        client = PicsumClient(
            http_client=Mock(),
            cache=Mock(),
        )

        url = client.build_image_url(
            width=600,
            height=400,
            blur=5,
        )

        self.assertEqual(
            url,
            "https://picsum.dev/600/400?blur=5",
        )

    def test_build_image_url_with_grayscale_and_blur(self):
        client = PicsumClient(
            http_client=Mock(),
            cache=Mock(),
        )

        url = client.build_image_url(
            width=600,
            height=400,
            grayscale=True,
            blur=5,
        )

        self.assertEqual(
            url,
            "https://picsum.dev/600/400?grayscale=true&blur=5",
        )

    def test_upstream_failure_returns_none(self):
        http_client = Mock()
        http_client.get.return_value = None

        cache = Mock()
        cache.get.return_value = None
        cache.get_fallback.return_value = None

        client = PicsumClient(http_client=http_client, cache=cache)
        result = client.get_image(
            image_key=1,
            width=600,
            height=600,
            grayscale=False,
            blur=None,
        )

        self.assertIsNone(result)

    def test_returns_cached_image_without_http_request(self):
        http_client = Mock()
        cache = Mock()

        cached_image = {
            "content": b"cached-image",
            "content_type": "image/jpeg",
        }

        cache.get.return_value = cached_image

        client = PicsumClient(
            http_client=http_client,
            cache=cache,
        )

        result = client.get_image(
            image_key=1,
            width=600,
            height=600,
        )

        self.assertEqual(result, cached_image)

        http_client.get.assert_not_called()

    def test_successful_image_is_cached(self):
        http_client = Mock()
        cache = Mock()

        cache.generate_key.return_value = "image-cache-key"
        cache.get.return_value = None

        http_client.get.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        client = PicsumClient(
            http_client=http_client,
            cache=cache,
        )

        client.get_image(
            image_key=1,
            width=600,
            height=600,
        )

        cache.set.assert_called_once_with(
            "image-cache-key",
            b"fake-image-data",
            "image/jpeg",
        )

    def test_cache_hit_does_not_call_upstream(self):
        http_client = Mock()
        cache = Mock()

        cache.generate_key.return_value = "image-cache-key"

        cache.get.return_value = {
            "content": b"cached-image",
            "content_type": "image/jpeg",
        }

        client = PicsumClient(
            http_client=http_client,
            cache=cache,
        )

        with self.assertLogs(
                "gallery.clients.picsum",
                level="INFO",
        ) as logs:
            result = client.get_image(
                image_key=1,
                width=600,
                height=600,
            )

        self.assertEqual(
            result["content"],
            b"cached-image",
        )

        http_client.get.assert_not_called()

        self.assertTrue(
            any(
                "image_cache_hit" in message
                for message in logs.output
            )
        )

    def test_cache_miss_calls_upstream(self):
        http_client = Mock()
        cache = Mock()

        cache.generate_key.return_value = "image-cache-key"
        cache.get.return_value = None

        http_client.get.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        client = PicsumClient(
            http_client=http_client,
            cache=cache,
        )

        with self.assertLogs(
                "gallery.clients.picsum",
                level="INFO",
        ) as logs:
            result = client.get_image(
                image_key=1,
                width=600,
                height=600,
            )

        self.assertIsNotNone(result)

        http_client.get.assert_called_once()

        self.assertTrue(
            any(
                "image_cache_miss" in message
                for message in logs.output
            )
        )

        self.assertTrue(
            any(
                "picsum_request" in message
                for message in logs.output
            )
        )

    def test_upstream_failure_uses_cache_fallback(self):
        http_client = Mock()
        cache = Mock()

        cache.generate_key.return_value = "image-cache-key"
        cache.get.return_value = None

        cache.get_fallback.return_value = {
            "content": b"fallback-image",
            "content_type": "image/jpeg",
        }

        http_client.get.return_value = None

        client = PicsumClient(
            http_client=http_client,
            cache=cache,
        )

        with self.assertLogs(
                "gallery.clients.picsum",
                level="WARNING",
        ) as logs:
            result = client.get_image(
                image_key=1,
                width=600,
                height=600,
            )

        self.assertEqual(
            result["content"],
            b"fallback-image",
        )

        self.assertTrue(
            any(
                "picsum_response_failure" in message
                for message in logs.output
            )
        )

        self.assertTrue(
            any(
                "image_cache_fallback" in message
                for message in logs.output
            )
        )

