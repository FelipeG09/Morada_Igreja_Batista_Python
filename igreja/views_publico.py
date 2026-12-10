"""Paginas publicas."""
from urllib.parse import quote

from django.db.models import F, Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from . import datas
from .models import Culto, Evento, MarcoHistoria, MembroEquipe, Pagina, ServicoFixo
from .site_info import CABECALHOS, IGREJA

LIMITE_GRAVACOES = 8


def _pagina(slug):
    return Pagina.objects.filter(slug=slug).first() or Pagina(slug=slug)


def _eventos_de_hoje_em_diante():
    return Evento.objects.filter(Q(data__gte=timezone.localdate()) | Q(data__isnull=True)).order_by(
        F("data").asc(nulls_last=True), "horario"
    )


def _agrupar_por_dia(cultos):
    grupos = {}
    for culto in cultos:
        grupos.setdefault(datas.culto_dia(culto.data_hora), []).append(culto)
    return list(grupos.items())


def inicio(request):
    endereco = IGREJA["endereco"]
    faixa = [f"{s.dia_semana} . {s.horario} {s.nome}" for s in ServicoFixo.objects.all()]
    faixa.append(f"{endereco['logradouro']} - {endereco['complemento']}")
    return render(request, "publico/inicio.html", {
        "pagina": _pagina("inicio"),
        "proximo_culto": Culto.objects.filter(data_hora__gte=timezone.now()).order_by("data_hora").first(),
        "eventos": _eventos_de_hoje_em_diante()[:3],
        "faixa": faixa,
    })


def cultos(request):
    agora = timezone.now()
    todas = request.GET.get("gravacoes") == "todas"
    gravacoes = Culto.objects.filter(data_hora__lt=agora).order_by("-data_hora")
    # Busca um a mais que o limite so para saber se mostra "Ver todas".
    gravacoes = list(gravacoes if todas else gravacoes[: LIMITE_GRAVACOES + 1])
    proximos = Culto.objects.filter(data_hora__gte=agora).order_by("data_hora")
    return render(request, "publico/cultos.html", {
        "cabecalho": CABECALHOS["cultos"],
        "pagina": _pagina("cultos"),
        "servicos": ServicoFixo.objects.all(),
        "proximos": _agrupar_por_dia(proximos),
        "gravacoes": _agrupar_por_dia(gravacoes if todas else gravacoes[:LIMITE_GRAVACOES]),
        "ha_mais": not todas and len(gravacoes) > LIMITE_GRAVACOES,
        "todas": todas,
    })


def eventos(request):
    return render(request, "publico/eventos.html", {
        "cabecalho": CABECALHOS["eventos"],
        "pagina": _pagina("eventos"),
        "eventos": _eventos_de_hoje_em_diante(),
    })


def evento(request, id):
    item = get_object_or_404(Evento, id=id)
    return render(request, "publico/evento.html", {
        "evento": item,
        "cabecalho": {"arte": "eventos", "kicker": "Evento", "titulo": item.titulo,
                      "subtitulo": datas.evento_longa(item.data)},
        "descricao_curta": " ".join(item.descricao.split())[:160],
        "imagem_social": request.build_absolute_uri(item.imagem_capa.url) if item.imagem_capa else "",
        "ja_aconteceu": bool(item.data and item.data < timezone.localdate()),
        "mapa_url": f"https://www.google.com/maps/search/?api=1&query={quote(item.local)}" if item.local else "",
    })


def sobre(request):
    return render(request, "publico/sobre.html", {
        "cabecalho": CABECALHOS["sobre"],
        "pagina": _pagina("sobre"),
        "marcos": MarcoHistoria.objects.all(),
        "equipe": MembroEquipe.objects.all(),
    })


def contato(request):
    return render(request, "publico/contato.html", {
        "cabecalho": CABECALHOS["contato"],
        "pagina": _pagina("contato"),
    })
