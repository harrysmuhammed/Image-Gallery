from urllib.parse import urlencode
from django.urls import reverse


class ImageURLBuilder:
    """
    Generates internal application URLs.
    """

    def _build_query_params(self, options):

        params = {
            "size": options.size,
        }

        if options.grayscale:
            params["grayscale"] = "true"

        if options.blur not in (None, ""):
            params["blur"] = options.blur

        return params

    def build_image_url(
            self,
            image_key,
            options,
    ):

        url = reverse(
            "image",
            args=[image_key],
        )

        params = self._build_query_params(options)

        return f"{url}?{urlencode(params)}"

    def build_detail_url(
            self,
            image_key,
            options,
            page=None,
            count=None,
    ):

        url = reverse(
            "image-detail",
            args=[image_key],
        )

        params = self._build_query_params(options)

        if page is not None:
            params["page"] = page

        if count is not None:
            params["count"] = count

        return f"{url}?{urlencode(params)}"