from django.urls import path
from django.contrib import admin

from .views.health import health_check
from .views.gallery import gallery_view
from .views.image import image_view
from .views.detail import image_detail_view



urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name="health_check"),
    path(
        "",
        gallery_view,
        name="gallery",
    ),
    path(
        "images/<int:image_key>/",
        image_view,
        name="image",
    ),
    path(
        "images/<int:image_key>/detail/",
        image_detail_view,
        name="image-detail",
    ),

]