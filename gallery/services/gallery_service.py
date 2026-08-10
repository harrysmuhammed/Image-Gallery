from types import SimpleNamespace

from django.conf import settings

from gallery.services.url_builder import ImageURLBuilder
from gallery.services.query_builder import GalleryQueryBuilder
from gallery.transformations.options import ImageOptions
from gallery.validators.image import VALID_SIZES, MAX_BLUR
from gallery.services.image_options_service import (
    ImageOptionsService,
)



class GalleryService:
    """
    Prepares gallery data for presentation.

    This service does not download images.
    It generates the image and navigation URLs required
    by the gallery page.
    """

    BLUR_VALUES = range(
        1,
        MAX_BLUR + 1,
    )

    def __init__(
            self,
            url_builder=None,
            query_builder=None,
            options_service=None,
    ):
        self.url_builder = (
                url_builder or ImageURLBuilder()
        )

        self.query_builder = (
                query_builder or GalleryQueryBuilder()
        )

        self.options_service = (
                options_service or ImageOptionsService()
        )

    def build_gallery(
        self,
        params,
    ):
        page, page_error = self._get_page(params)

        count, count_error = self._get_count(params)

        options, options_error = self._get_options(params)

        errors = [
            error
            for error in (
                page_error,
                count_error,
                options_error,
            )
            if error
        ]

        start = (
            (page - 1) * count
        ) + 1

        images = [
            SimpleNamespace(
                image_key=image_key,
                url=self.url_builder.build_image_url(
                    image_key,
                    options,
                ),
                detail_url=self.url_builder.build_detail_url(
                    image_key,
                    options,
                    page=page,
                    count=count,
                ),
            )
            for image_key in range(
                start,
                start + count,
            )
        ]

        previous_url = None

        if page > 1:
            previous_url = (
                self.query_builder.build(
                    page - 1,
                    count,
                    options,
                )
            )

        next_url = (
            self.query_builder.build(
                page + 1,
                count,
                options,
            )
        )

        return {
            "images": images,
            "page": page,
            "count": count,
            "options": options,
            "previous_url": previous_url,
            "next_url": next_url,
            "errors": errors,
            "image_sizes": VALID_SIZES,
            "blur_values": self.BLUR_VALUES,
        }

    def _get_page(self, params):

        raw_page = params.get(
            "page",
            "1",
        )

        try:

            page = int(raw_page)

            if page < 1:
                raise ValueError

            return page, None

        except (ValueError, TypeError):

            return (
                1,
                "Invalid page number. Showing page 1.",
            )

    def _get_count(self, params):

        raw_count = params.get(
            "count",
            settings.DEFAULT_IMAGE_COUNT_PER_PAGE,
        )

        try:

            count = int(raw_count)

            if (
                count < 1
                or count > settings.MAX_IMAGE_COUNT_PER_PAGE
            ):
                raise ValueError

            return count, None

        except (ValueError, TypeError):

            return (
                settings.DEFAULT_IMAGE_COUNT_PER_PAGE,
                f"Images per page should be between 1 and {settings.MAX_IMAGE_COUNT_PER_PAGE}. "
                f"Setting to default ({settings.DEFAULT_IMAGE_COUNT_PER_PAGE}).",
            )

    def _default_options(self):
        return ImageOptions(
            size=settings.DEFAULT_IMAGE_SIZE,
            grayscale=False,
            blur=None,
        )

    def _get_options(self, params):

        try:
            return (
                self.options_service.build(
                    params
                ),
                None,
            )

        except ValueError as exc:
            return (
                self._default_options(),
                str(exc),
            )

