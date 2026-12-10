"""Painel administrativo: login, conteudo, cadastros e pre-visualizacao."""
import uuid
from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordChangeView, PasswordResetConfirmView
from django.core.cache import cache
from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST

from .forms import DIAS_DA_SEMANA, CultoForm, EventoForm, MarcoForm, MembroForm, PaginaForm, ServicoFixoForm
from .models import Culto, Evento, MarcoHistoria, MembroEquipe, Pagina, ServicoFixo
from .site_info import CABECALHOS


def so_admin(view):
    """Exige conta de administrador; quem nao e volta ao login com aviso."""

    @wraps(view)
    def protegida(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("entrar")
        if not request.user.is_staff:
            logout(request)
            return redirect(reverse("entrar") + "?acesso=negado")
        return view(request, *args, **kwargs)

    return protegida


def _excedeu(chave, limite):
    """Limite de tentativas por 10 minutos (contado em memoria)."""
    return cache.get(chave, 0) >= limite


def _contar(chave):
    cache.add(chave, 0, 600)
    cache.incr(chave)


def _ip(request):
    return request.META.get("REMOTE_ADDR", "")


def entrar(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("painel")
    erro = email = ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        chave = f"login:{_ip(request)}:{email}"
        if _excedeu(chave, 10):
            erro = "Muitas tentativas. Aguarde alguns minutos e tente novamente."
        else:
            usuario = authenticate(request, username=email, password=request.POST.get("senha", ""))
            if usuario and usuario.is_staff:
                cache.delete(chave)
                login(request, usuario)
                return redirect("painel")
            _contar(chave)
            erro = ("Esta conta não tem permissão de administrador." if usuario
                    else "Não foi possível entrar. Verifique e-mail e senha e tente novamente.")
    elif request.GET.get("acesso") == "negado":
        erro = "Esta conta não tem permissão de administrador."
    return render(request, "painel/login.html", {"erro": erro, "email": email})


@require_POST
def sair(request):
    logout(request)
    return redirect("entrar")


def recuperar_senha(request):
    enviado = False
    erro = ""
    form = PasswordResetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        chave = f"recuperar:{_ip(request)}"
        if _excedeu(chave, 5):
            erro = "Muitas tentativas. Aguarde alguns minutos e tente novamente."
        else:
            _contar(chave)
            # Falhas de envio vao para o log; a resposta e sempre a mesma,
            # para nao revelar se o e-mail tem conta.
            form.save(
                request=request,
                use_https=request.is_secure(),
                subject_template_name="email/senha_assunto.txt",
                email_template_name="email/senha.txt",
            )
            enviado = True
    return render(request, "painel/recuperar.html", {"enviado": enviado, "erro": erro})


class NovaSenha(PasswordResetConfirmView):
    template_name = "painel/senha_nova.html"
    success_url = reverse_lazy("entrar")

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(self.request, "Senha definida. Entre com a nova senha.")
        return resposta


@method_decorator(so_admin, name="dispatch")
class AlterarSenha(PasswordChangeView):
    template_name = "painel/senha_alterar.html"
    success_url = reverse_lazy("senha_alterar")

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(self.request, "Senha alterada.")
        return resposta


@so_admin
def visao_geral(request):
    agora = timezone.now()
    return render(request, "painel/inicio.html", {
        "proximos_eventos": Evento.objects.filter(data__gte=timezone.localdate()).count(),
        "proximo_culto": Culto.objects.filter(data_hora__gte=agora).order_by("data_hora").first(),
        "sem_gravacao": Culto.objects.filter(
            data_hora__lt=agora, data_hora__gte=agora - timedelta(days=30), link_youtube=""
        ).count(),
    })


SECOES_CONTEUDO = [
    ("inicio", "Início", "Texto institucional", "seusite.com/"),
    ("cultos", "Programação", "Texto de introdução (opcional, aparece antes dos horários)", "seusite.com/cultos"),
    ("eventos", "Eventos", "Texto de introdução (opcional, aparece antes da lista de eventos)", "seusite.com/eventos"),
    ("contato", "Contato", "Informações de contato e endereço", "seusite.com/contato"),
    ("sobre", "Sobre", "Texto de introdução (opcional, aparece antes da linha do tempo)", "seusite.com/sobre"),
]


@so_admin
def conteudo(request):
    paginas = {p.slug: p for p in Pagina.objects.all()}
    erro_em, erros, digitado = "", [], ""
    if request.method == "POST":
        slug = request.POST.get("pagina")
        titulo = {s[0]: s[1] for s in SECOES_CONTEUDO}.get(slug)
        if not titulo:
            raise Http404
        # Objeto proprio para o formulario, que o altera mesmo se falhar.
        pagina = Pagina.objects.filter(slug=slug).first() or Pagina(slug=slug)
        form = PaginaForm(request.POST, request.FILES, instance=pagina)
        if form.is_valid():
            form.save()
            messages.success(request, f"Conteúdo de {titulo} salvo.", extra_tags=slug)
            return redirect(reverse("painel_conteudo") + f"#secao-{slug}")
        erro_em, erros = slug, [e for lista in form.errors.values() for e in lista]
        digitado = request.POST.get("texto", "")
    secoes = []
    for slug, titulo, rotulo, rota in SECOES_CONTEUDO:
        pagina = paginas.get(slug) or Pagina(slug=slug)
        secoes.append({
            "slug": slug, "titulo": titulo, "rotulo": rotulo, "rota": rota, "pagina": pagina,
            "texto": digitado if erro_em == slug else pagina.texto,
            "preview": f"hero-{slug}", "erros": erros if erro_em == slug else [],
        })
    return render(request, "painel/conteudo.html", {"secoes": secoes})


CADASTROS = {
    "cultos": {"modelo": Culto, "form": CultoForm, "ordem": ["-data_hora"],
               "template": "painel/cultos.html", "sucesso": "Culto salvo."},
    "cultos-fixos": {"modelo": ServicoFixo, "form": ServicoFixoForm, "ordem": ["ordem", "nome"],
                     "template": "painel/cultos_fixos.html", "sucesso": "Culto fixo salvo."},
    "eventos": {"modelo": Evento, "form": EventoForm, "ordem": [F("data").asc(nulls_last=True)],
                "template": "painel/eventos.html", "sucesso": "Evento salvo."},
    "equipe": {"modelo": MembroEquipe, "form": MembroForm, "ordem": ["ordem", "nome"],
               "template": "painel/equipe.html", "sucesso": "Membro salvo."},
    "historia": {"modelo": MarcoHistoria, "form": MarcoForm, "ordem": ["ordem", "ano"],
                 "template": "painel/historia.html", "sucesso": "Marco salvo."},
}


def _valores(item):
    """Valores atuais do registro, no formato dos campos HTML."""
    if item is None:
        return {"ordem": "0"}
    v = {c.name: ("" if getattr(item, c.name) is None else getattr(item, c.name)) for c in item._meta.fields}
    if v.get("data_hora"):
        v["data_hora"] = timezone.localtime(v["data_hora"]).strftime("%Y-%m-%dT%H:%M")
    if v.get("data"):
        v["data"] = v["data"].isoformat()
    if "destaques" in v:
        v["destaques"] = "\n".join(v["destaques"])
    if len(v.get("cep") or "") > 5:
        v["cep"] = f"{v['cep'][:5]}-{v['cep'][5:]}"
    return v


@so_admin
def crud(request, secao):
    cfg = CADASTROS.get(secao)
    if not cfg:
        raise Http404
    modelo = cfg["modelo"]
    id_edicao = request.POST.get("id") or request.GET.get("editar")
    item = None
    if id_edicao:
        try:
            item = modelo.objects.filter(id=uuid.UUID(id_edicao)).first()
        except ValueError:
            pass
        if not item:
            raise Http404

    erros = []
    valores = _valores(item)
    if request.method == "POST":
        # Busca de novo: o ModelForm altera o objeto mesmo quando a validacao falha.
        instancia = modelo.objects.get(pk=item.pk) if item else None
        form = cfg["form"](request.POST, request.FILES, instance=instancia)
        if form.is_valid():
            form.save()
            messages.success(request, cfg["sucesso"])
            return redirect("painel_crud", secao=secao)
        erros = list(dict.fromkeys(e for lista in form.errors.values() for e in lista))
        # Mantem o que a pessoa digitou.
        valores.update({k: v for k, v in request.POST.items() if k != "csrfmiddlewaretoken"})

    return render(request, cfg["template"], {
        "secao": secao,
        "itens": modelo.objects.order_by(*cfg["ordem"]),
        "item": item,
        "v": valores,
        "erros": erros,
        "dias": DIAS_DA_SEMANA,
    })


@so_admin
@require_POST
def excluir(request, secao, id):
    cfg = CADASTROS.get(secao)
    if not cfg:
        raise Http404
    get_object_or_404(cfg["modelo"], id=id).delete()
    return redirect("painel_crud", secao=secao)


@so_admin
def preview(request, tipo):
    """Renderiza, com os mesmos templates do site, os dados ainda nao salvos."""
    d = request.POST
    if tipo == "hero-inicio":
        contexto = {"banner": d.get("imagem_url", ""), "texto": d.get("texto", "")}
    elif tipo.startswith("hero-") and tipo[5:] in CABECALHOS:
        contexto = {"cabecalho": CABECALHOS[tipo[5:]], "texto": d.get("texto", "")}
        tipo = "hero-pagina"
    elif tipo == "evento":
        try:
            data = parse_date(d.get("data", ""))
        except ValueError:
            data = None
        contexto = {"evento": {"titulo": d.get("titulo", ""), "descricao": d.get("descricao", ""),
                               "horario": d.get("horario", ""), "data": data},
                    "imagem_url": d.get("imagem_url", "")}
    elif tipo == "membro":
        nome = d.get("nome", "").strip() or "Nome do membro"
        contexto = {"membro": {"nome": nome, "cargo": d.get("cargo") or "Cargo", "bio": d.get("bio", ""),
                               "iniciais": MembroEquipe(nome=nome).iniciais},
                    "imagem_url": d.get("imagem_url", "")}
    else:
        raise Http404
    return render(request, f"preview/{tipo}.html", contexto)
