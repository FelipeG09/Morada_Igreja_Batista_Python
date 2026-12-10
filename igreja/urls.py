from django.urls import path

from . import views_painel as painel
from . import views_publico as publico

urlpatterns = [
    path("", publico.inicio, name="inicio"),
    path("cultos", publico.cultos, name="cultos"),
    path("eventos", publico.eventos, name="eventos"),
    path("eventos/<uuid:id>", publico.evento, name="evento"),
    path("sobre", publico.sobre, name="sobre"),
    path("contato", publico.contato, name="contato"),

    path("admin", painel.visao_geral, name="painel"),
    path("admin/login", painel.entrar, name="entrar"),
    path("admin/sair", painel.sair, name="sair"),
    path("admin/senha/alterar", painel.AlterarSenha.as_view(), name="senha_alterar"),
    path("admin/senha/recuperar", painel.recuperar_senha, name="senha_recuperar"),
    path("admin/senha/nova/<uidb64>/<token>", painel.NovaSenha.as_view(), name="password_reset_confirm"),
    path("admin/conteudo", painel.conteudo, name="painel_conteudo"),
    path("admin/<slug:secao>", painel.crud, name="painel_crud"),
    path("admin/<slug:secao>/<uuid:id>/excluir", painel.excluir, name="painel_excluir"),

    path("preview/<slug:tipo>", painel.preview, name="preview"),
]
