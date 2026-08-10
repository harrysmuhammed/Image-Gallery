from django.shortcuts import render
from django.contrib import messages
from django.conf import settings
from django.urls import reverse

from gallery.transformations.options import ImageOptions
from gallery.services.url_builder import ImageURLBuilder
from gallery.services.query_builder import GalleryQueryBuilder
from gallery.validators.image import (
    validate_size,
    validate_blur,
    validate_grayscale,
)



def image_detail_view(
    request,
    image_key,
):
    try:
        size = validate_size(
            request.GET.get(
                "size",
                settings.DEFAULT_IMAGE_SIZE,
            )
        )
        blur = validate_blur(
            request.GET.get(
                "blur"
            )
        )
        grayscale = validate_grayscale(
            request.GET.get(
                "grayscale"
            )
        )
    except ValueError as exc:
        messages.error(
            request,
            str(exc),
        )

        size = settings.DEFAULT_IMAGE_SIZE
        blur = None
        grayscale = False

    options = ImageOptions(
        size=size,
        grayscale=grayscale,
        blur=blur,
    )

    # Preserve gallery pagination state.
    page = request.GET.get(
        "page",
        "1",
    )

    count = request.GET.get(
        "count",
        settings.DEFAULT_IMAGE_COUNT_PER_PAGE,
    )

    try:
        page = int(page)
        if page < 1:
            raise ValueError
    except (TypeError, ValueError):
        page = 1

    try:
        count = int(count)
        if count < 1 or count > 50:
            raise ValueError
    except (TypeError, ValueError):
        count = settings.DEFAULT_IMAGE_COUNT_PER_PAGE

    url_builder = ImageURLBuilder()

    image_url = (
        url_builder.build_image_url(
            image_key,
            options,
        )
    )

    query_builder = GalleryQueryBuilder()
    gallery_url = reverse("gallery")
    query_params = query_builder.build(
        page,
        count,
        options,
    )
    back_url = gallery_url + query_params

    return render(
        request,
        "gallery/detail.html",
        {
            "image_key": image_key,
            "options": options,
            "image_url": image_url,
            "back_url": back_url,
        },
    )
