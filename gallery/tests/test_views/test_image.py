from unittest.mock import Mock, patch

from django.test import SimpleTestCase


class ImageViewTest(SimpleTestCase):

    @patch(
        "gallery.views.image.ImageService"
    )
    def test_image_view_returns_image_response(
        self,
        service_class,
    ):

        service = service_class.return_value

        service.get_image.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        response = self.client.get(
            "/images/1/?size=medium"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            response.content,
            b"fake-image-data",
        )

        self.assertEqual(
            response["Content-Type"],
            "image/jpeg",
        )

    @patch(
        "gallery.views.image.ImageService"
    )
    def test_image_view_returns_404_when_image_unavailable(
        self,
        service_class,
    ):

        service = service_class.return_value

        service.get_image.return_value = None

        response = self.client.get(
            "/images/1/?size=medium"
        )

        self.assertEqual(
            response.status_code,
            404,
        )

    def test_invalid_blur_returns_400(self):
        response = self.client.get(
            "/images/1/?size=medium&blur=invalid"
        )

        self.assertEqual(
            response.status_code,
            400,
        )

    def test_invalid_size_returns_400(self):
        response = self.client.get(
            "/images/1/?size=invalid"
        )

        self.assertEqual(
            response.status_code,
            400,
        )

    def test_invalid_grayscale_returns_400(self):
        response = self.client.get(
            "/images/1/?grayscale=invalid"
        )

        self.assertEqual(
            response.status_code,
            400,
        )

    @patch(
        "gallery.views.image.ImageService"
    )
    def test_valid_transformations_are_passed_to_service(
            self,
            service_class,
    ):
        service = service_class.return_value

        service.get_image.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        response = self.client.get(
            "/images/7/?"
            "size=large&"
            "grayscale=true&"
            "blur=5"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        options = (
            service.get_image.call_args.kwargs[
                "options"
            ]
        )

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
