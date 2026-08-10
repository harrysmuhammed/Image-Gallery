from unittest.mock import Mock

from django.test import SimpleTestCase

from gallery.services.image_service import ImageService
from gallery.transformations.options import ImageOptions


class ImageServiceTest(SimpleTestCase):

    def test_get_image_returns_client_result(self):

        client = Mock()

        client.get_image.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        service = ImageService(
            client=client,
        )

        options = ImageOptions(
            size="medium",
            grayscale=False,
            blur=None,
        )

        result = service.get_image(
            image_key=1,
            options=options,
        )

        self.assertEqual(
            result["content"],
            b"fake-image-data",
        )

        self.assertEqual(
            result["content_type"],
            "image/jpeg",
        )

    def test_get_image_passes_correct_dimensions(self):

        client = Mock()

        client.get_image.return_value = {
            "content": b"fake-image-data",
            "content_type": "image/jpeg",
        }

        service = ImageService(
            client=client,
        )

        options = ImageOptions(
            size="medium",
            grayscale=True,
            blur=4,
        )

        service.get_image(
            image_key=7,
            options=options,
        )

        client.get_image.assert_called_once()

        call_kwargs = (
            client.get_image.call_args.kwargs
        )

        self.assertEqual(
            call_kwargs["image_key"],
            7,
        )

        self.assertEqual(
            call_kwargs["grayscale"],
            True,
        )

        self.assertEqual(
            call_kwargs["blur"],
            4,
        )

    def test_get_gallery_images_returns_requested_images(self):
        client = Mock()

        client.get_image.side_effect = [
            {
                "content": b"image-1",
                "content_type": "image/jpeg",
            },
            {
                "content": b"image-2",
                "content_type": "image/jpeg",
            },
            {
                "content": b"image-3",
                "content_type": "image/jpeg",
            },
        ]

        service = ImageService(
            client=client,
        )

        options = ImageOptions(
            size="medium",
            grayscale=False,
            blur=None,
        )

        result = service.get_gallery_images(
            start=1,
            count=3,
            options=options,
        )

        self.assertEqual(
            len(result),
            3,
        )

        self.assertEqual(
            result[0].image_key,
            1,
        )

        self.assertEqual(
            result[1].image_key,
            2,
        )

        self.assertEqual(
            result[2].image_key,
            3,
        )

        self.assertEqual(
            result[0].content,
            b"image-1",
        )

    def test_get_gallery_images_marks_failed_images(self):
        client = Mock()

        client.get_image.return_value = None

        service = ImageService(
            client=client,
        )

        options = ImageOptions(
            size="medium",
            grayscale=False,
            blur=None,
        )

        result = service.get_gallery_images(
            start=1,
            count=2,
            options=options,
        )

        self.assertEqual(
            len(result),
            2,
        )

        self.assertTrue(
            result[0].failed
        )

        self.assertTrue(
            result[1].failed
        )

        self.assertIsNone(
            result[0].content
        )

    def test_get_gallery_images_requests_correct_image_ids(self):
        client = Mock()

        client.get_image.return_value = {
            "content": b"fake-image",
            "content_type": "image/jpeg",
        }

        service = ImageService(
            client=client,
        )

        options = ImageOptions(
            size="medium",
            grayscale=False,
            blur=None,
        )

        service.get_gallery_images(
            start=11,
            count=3,
            options=options,
        )

        image_keys = [
            call.kwargs["image_key"]
            for call in client.get_image.call_args_list
        ]

        self.assertEqual(
            image_keys,
            [11, 12, 13],
        )
