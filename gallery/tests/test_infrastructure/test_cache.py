from unittest.mock import ANY, patch

from django.conf import settings
from django.test import SimpleTestCase

from gallery.infrastructure.cache import ImageCache


class ImageCacheTest(SimpleTestCase):

    def setUp(self):
        self.cache = ImageCache()

    def test_generate_key_is_deterministic(self):

        data = {
            "image_id": 1,
            "width": 600,
            "height": 600,
            "grayscale": False,
            "blur": None,
        }

        first = self.cache.generate_key(data)
        second = self.cache.generate_key(data)

        self.assertEqual(
            first,
            second,
        )

    def test_generate_key_changes_for_different_parameters(self):

        first = self.cache.generate_key({
            "image_id": 1,
            "width": 600,
            "height": 600,
            "grayscale": False,
            "blur": None,
        })

        second = self.cache.generate_key({
            "image_id": 1,
            "width": 600,
            "height": 600,
            "grayscale": True,
            "blur": None,
        })

        self.assertNotEqual(
            first,
            second,
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_get_returns_cached_value(
        self,
        cache_backend,
    ):

        cached_value = {
            "content": b"image",
            "content_type": "image/jpeg",
        }

        cache_backend.get.return_value = cached_value

        result = self.cache.get(
            "image-key"
        )

        self.assertEqual(
            result,
            cached_value,
        )

        cache_backend.get.assert_called_once_with(
            "image-key"
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_get_returns_none_on_cache_miss(
        self,
        cache_backend,
    ):

        cache_backend.get.return_value = None

        result = self.cache.get(
            "image-key"
        )

        self.assertIsNone(
            result
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_set_stores_image_with_ttl(
        self,
        cache_backend,
    ):

        self.cache.set(
            "image-key",
            b"image-data",
            "image/jpeg",
        )

        cache_backend.set.assert_called_once_with(
            "image-key",
            {
                "content": b"image-data",
                "content_type": "image/jpeg",
            },
            settings.CACHE_TTL,
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_set_fallback_uses_fallback_key_and_ttl(
        self,
        cache_backend,
    ):

        self.cache.set_fallback(
            "image-key",
            b"image-data",
            "image/jpeg",
        )

        cache_backend.set.assert_called_once_with(
            "fallback:image-key",
            {
                "content": b"image-data",
                "content_type": "image/jpeg",
            },
            settings.STALE_CACHE_TTL,
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_get_fallback_returns_cached_value(
        self,
        cache_backend,
    ):

        cached_value = {
            "content": b"fallback-image",
            "content_type": "image/jpeg",
        }

        cache_backend.get.return_value = cached_value

        result = self.cache.get_fallback(
            "image-key"
        )

        self.assertEqual(
            result,
            cached_value,
        )

        cache_backend.get.assert_called_once_with(
            "fallback:image-key"
        )

    @patch(
        "gallery.infrastructure.cache.cache"
    )
    def test_get_fallback_returns_none_when_unavailable(
        self,
        cache_backend,
    ):

        cache_backend.get.return_value = None

        result = self.cache.get_fallback(
            "image-key"
        )

        self.assertIsNone(
            result
        )
