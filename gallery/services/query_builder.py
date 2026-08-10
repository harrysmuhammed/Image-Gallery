from urllib.parse import urlencode


class GalleryQueryBuilder:
    """
    Builds pagination URLs while preserving filters.
    """


    def build(
        self,
        page,
        count,
        options,
    ):

        params = {
            "page": page,
            "count": count,
            "size": options.size,
        }


        if options.grayscale:

            params["grayscale"] = "true"


        if options.blur not in (None, ""):

            params["blur"] = options.blur


        return (
            "?"
            +
            urlencode(params)
        )
