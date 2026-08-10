from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase

from gallery.infrastructure.http_client import HTTPClient


class HTTPClientTest(SimpleTestCase):

    def setUp(self):
        self.client = HTTPClient()

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_successful_response_returns_image_data(
        self,
        mock_get,
    ):

        response = Mock()

        response.status_code = 200
        response.content = b"fake-image-data"
        response.headers = {
            "Content-Type": "image/jpeg",
        }

        mock_get.return_value = response

        result = self.client.get(
            "https://picsum.dev/600/600"
        )

        self.assertEqual(
            result,
            {
                "content": b"fake-image-data",
                "content_type": "image/jpeg",
            },
        )

        mock_get.assert_called_once()

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_non_success_response_returns_none(
        self,
        mock_get,
    ):

        response = Mock()
        response.status_code = 404

        mock_get.return_value = response

        result = self.client.get(
            "https://picsum.dev/invalid"
        )

        self.assertIsNone(
            result
        )

        mock_get.assert_called_once()

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_timeout_is_retried(
        self,
        mock_get,
    ):

        mock_get.side_effect = [
            requests.exceptions.Timeout(),
            Mock(
                status_code=200,
                content=b"image-data",
                headers={
                    "Content-Type": "image/jpeg",
                },
            ),
        ]

        result = self.client.get(
            "https://picsum.dev/600/600"
        )

        self.assertEqual(
            result["content"],
            b"image-data",
        )

        self.assertEqual(
            mock_get.call_count,
            2,
        )

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_exhausted_timeout_returns_none(
        self,
        mock_get,
    ):

        mock_get.side_effect = (
            requests.exceptions.Timeout()
        )

        result = self.client.get(
            "https://picsum.dev/600/600"
        )

        self.assertIsNone(
            result
        )

        self.assertGreater(
            mock_get.call_count,
            1,
        )

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_connection_error_is_retried(
        self,
        mock_get,
    ):

        mock_get.side_effect = [
            requests.exceptions.ConnectionError(),
            Mock(
                status_code=200,
                content=b"image-data",
                headers={
                    "Content-Type": "image/jpeg",
                },
            ),
        ]

        result = self.client.get(
            "https://picsum.dev/600/600"
        )

        self.assertEqual(
            result["content"],
            b"image-data",
        )

        self.assertEqual(
            mock_get.call_count,
            2,
        )

    @patch(
        "gallery.infrastructure.http_client.requests.get"
    )
    def test_server_error_is_retried(
        self,
        mock_get,
    ):

        server_error = Mock()
        server_error.status_code = 500

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.content = b"image-data"
        successful_response.headers = {
            "Content-Type": "image/jpeg",
        }

        mock_get.side_effect = [
            server_error,
            successful_response,
        ]

        result = self.client.get(
            "https://picsum.dev/600/600"
        )

        self.assertEqual(
            result["content"],
            b"image-data",
        )

        self.assertEqual(
            mock_get.call_count,
            2,
        )
