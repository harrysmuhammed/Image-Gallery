from django.http import HttpResponse, HttpResponseBadRequest, Http404

from gallery.services.image_options_service import (
    ImageOptionsService,
)
from gallery.services.image_service import ImageService


def image_view(request, image_key):

    options_service = ImageOptionsService()

    try:

        options = options_service.build(
            request.GET
        )

    except ValueError as exc:
        return HttpResponseBadRequest(str(exc))

    service = ImageService()

    result = service.get_image(
        image_key=image_key,
        options=options,
    )

    if not result:

        raise Http404(
            "Image unavailable"
        )

    return HttpResponse(
        result["content"],
        content_type=result["content_type"],
    )
