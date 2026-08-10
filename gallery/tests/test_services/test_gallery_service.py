from types import SimpleNamespace
from unittest.mock import Mock

from django.test import SimpleTestCase

from gallery.services.gallery_service import GalleryService


class GalleryServiceTest(SimpleTestCase):

    def test_build_gallery_uses_defaults(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        query_builder.build.return_value = (
            "?page=2&count=10&size=medium"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({})

        self.assertEqual(
            result["page"],
            1,
        )

        self.assertEqual(
            result["count"],
            10,
        )

        self.assertEqual(
            len(result["images"]),
            10,
        )

        self.assertEqual(
            result["images"][0].image_key,
            1,
        )

        self.assertEqual(
            result["images"][-1].image_key,
            10,
        )

    def test_second_page_starts_at_image_11(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({
            "page": "2",
            "count": "10",
        })

        image_keys = [
            image.image_key
            for image in result["images"]
        ]

        self.assertEqual(
            image_keys,
            list(range(11, 21)),
        )

    def test_custom_count_is_respected(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({
            "count": "5",
        })

        image_keys = [
            image.image_key
            for image in result["images"]
        ]

        self.assertEqual(
            image_keys,
            [1, 2, 3, 4, 5],
        )

    def test_invalid_page_defaults_to_page_one(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({
            "page": "invalid",
        })

        self.assertEqual(
            result["page"],
            1,
        )

        self.assertIn(
            "Invalid page number",
            result["errors"][0],
        )

    def test_invalid_count_uses_default(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({
            "count": "100",
        })

        self.assertEqual(
            result["count"],
            10,
        )

        self.assertIn(
            "Invalid image count",
            result["errors"][0],
        )

    def test_previous_url_is_generated_for_page_two(self):

        url_builder = Mock()
        query_builder = Mock()

        url_builder.build_image_url.side_effect = (
            lambda image_key, options:
            f"/images/{image_key}/"
        )

        url_builder.build_detail_url.side_effect = (
            lambda image_key, options, page, count:
            f"/images/{image_key}/detail/"
        )

        query_builder.build.side_effect = (
            lambda page, count, options:
            f"?page={page}&count={count}"
        )

        service = GalleryService(
            url_builder=url_builder,
            query_builder=query_builder,
        )

        result = service.build_gallery({
            "page": "2",
            "count": "10",
        })

        self.assertEqual(
            result["previous_url"],
            "?page=1&count=10",
        )

        self.assertEqual(
            result["next_url"],
            "?page=3&count=10",
        )
