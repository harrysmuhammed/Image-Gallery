from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(
    DEFAULT_IMAGE_COUNT_PER_PAGE=10,
    DEFAULT_IMAGE_SIZE="medium",
)
class GalleryViewTest(TestCase):

    @patch("gallery.views.gallery.GalleryService")
    def test_gallery_page_loads_successfully(self, mock_service):
        mock_service.return_value.build_gallery.return_value = {
            "page": 1,
            "count": 10,
            "images": [
                SimpleNamespace(image_key=1, url=None),
                SimpleNamespace(image_key=2, url=None),
            ],
            "errors": [],
        }

        response = self.client.get(
            reverse("gallery")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "gallery/index.html",
        )

        self.assertEqual(response.context["page"], 1)
        self.assertEqual(response.context["count"], 10)

        mock_service.return_value.build_gallery.assert_called_once()
