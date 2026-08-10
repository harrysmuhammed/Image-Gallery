from django.test import SimpleTestCase

from gallery.validators.image import (
    validate_size,
    validate_blur,
    validate_grayscale,
)


class ImageValidatorTests(
    SimpleTestCase
):


    def test_valid_size(self):

        result = validate_size(
            "medium"
        )

        self.assertEqual(
            result,
            "medium",
        )


    def test_invalid_size(self):

        with self.assertRaises(
            ValueError
        ):

            validate_size(
                "extra-large"
            )


    def test_valid_blur(self):

        result = validate_blur(
            "5"
        )

        self.assertEqual(
            result,
            5,
        )


    def test_invalid_blur_range(self):

        with self.assertRaises(
            ValueError
        ):

            validate_blur(
                "20"
            )


    def test_grayscale_true(self):

        result = validate_grayscale(
            "true"
        )

        self.assertTrue(
            result
        )
