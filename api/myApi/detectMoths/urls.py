from django.urls import path
from .views import uploadView, trap_data
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("upload/", uploadView, name= "uploadView"),
    path("moths/", trap_data, name="moths"),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )