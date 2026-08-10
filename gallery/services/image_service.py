from typing import List

from gallery.clients.picsum import PicsumClient
from gallery.transformations.image import get_dimensions
from gallery.services.result import ImageResult


class ImageService:
    """
    Application service responsible for image generation.
    """

    def __init__(self, client=None):
        self.client = client or PicsumClient()

    def get_image(
            self,
            image_key: int,
            options,
    ):
        dimensions = get_dimensions(
            options.size
        )

        return self.client.get_image(
            image_key=image_key,
            width=dimensions["width"],
            height=dimensions["height"],
            grayscale=options.grayscale,
            blur=options.blur,
        )

    def get_gallery_images(
            self,
            start: int,
            count: int,
            options,
    ):

        images = []

        for image_key in range(
                start,
                start + count,
        ):

            result = self.get_image(
                image_key=image_key,
                options=options,
            )

            if result:

                images.append(
                    ImageResult(
                        image_key=image_key,
                        content=result["content"],
                        content_type=result["content_type"],
                    )
                )

            else:

                images.append(
                    ImageResult(
                        image_key=image_key,
                        content=None,
                        content_type=None,
                        failed=True,
                    )
                )

        return images
