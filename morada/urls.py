from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve


def imagem(request, path):
    """Imagens enviadas pelo painel. O nome muda a cada envio, entao pode ficar em cache."""
    resposta = serve(request, path, document_root=settings.MEDIA_ROOT)
    resposta["Cache-Control"] = "public, max-age=31536000, immutable"
    return resposta


urlpatterns = [
    path("", include("igreja.urls")),
    re_path(r"^media/(?P<path>.*)$", imagem),
]
