from django.urls import path
from .views import uploadView, trap_data, LoginView, get_algorithmic_insight
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("upload/", uploadView, name= "uploadView"),
    path("moths/", trap_data, name="moths"),
    path("login", LoginView, name="login" ),
    path("recommend" , get_algorithmic_insight, name="recommend")
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )