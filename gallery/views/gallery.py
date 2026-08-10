from django.contrib import messages
from django.shortcuts import render

from gallery.services.gallery_service import GalleryService


def gallery_view(request):

    service = GalleryService()

    gallery = service.build_gallery(
        request.GET,
    )

    for error in gallery["errors"]:
        messages.error(
            request,
            error,
        )

    return render(
        request,
        "gallery/index.html",
        gallery,
    )
