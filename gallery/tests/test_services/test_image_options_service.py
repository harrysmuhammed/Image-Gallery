from django.test import SimpleTestCase

from gallery.services.image_options_service import (
    ImageOptionsService,
)


class ImageOptionsServiceTest(SimpleTestCase):

    def test_build_uses_default_values(self):

        service = ImageOptionsService()

        options = service.build({})

        self.assertEqual(
            options.size,
            "medium",
        )

        self.assertFalse(
            options.grayscale
        )

        self.assertIsNone(
            options.blur
        )

    def test_build_accepts_valid_transformations(self):

        service = ImageOptionsService()

        options = service.build({
            "size": "large",
            "grayscale": "true",
            "blur": "5",
        })

        self.assertEqual(
            options.size,
            "large",
        )

        self.assertTrue(
            options.grayscale
        )

        self.assertEqual(
            options.blur,
            5,
        )

    def test_build_rejects_invalid_blur(self):

        service = ImageOptionsService()

        with self.assertRaises(ValueError):

            service.build({
                "blur": "abc",
            })
