from django.conf import settings

from gallery.transformations.options import ImageOptions
from gallery.validators.image import (
    validate_blur,
    validate_grayscale,
    validate_size,
)


class ImageOptionsService:
    """
    Builds validated ImageOptions from request parameters.
    """

    def build(self, params):

        size = validate_size(
            params.get(
                "size",
                settings.DEFAULT_IMAGE_SIZE,
            )
        )

        blur = validate_blur(
            params.get("blur")
        )

        grayscale = validate_grayscale(
            params.get("grayscale")
        )

        return ImageOptions(
            size=size,
            grayscale=grayscale,
            blur=blur,
        )
