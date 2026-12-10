"""Icones, botoes, datas e arte usados nos templates."""
from django import template
from django.utils.safestring import mark_safe

from .. import arte, datas
from ..links import url_http_segura

register = template.Library()

_T = 'stroke="currentColor" stroke-width="1.6"'
_R = 'stroke-linecap="round" stroke-linejoin="round"'
_OLHO = f'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z" {_T} stroke-linejoin="round"/>'
ICONES = {
    "instagram": f'<rect x="3" y="3" width="18" height="18" rx="5" {_T}/><circle cx="12" cy="12" r="4.2" {_T}/><circle cx="17.2" cy="6.8" r="1.1" fill="currentColor"/>',
    "youtube": f'<rect x="2.5" y="5.5" width="19" height="13" rx="4" {_T}/><path d="M10.5 9.5l5 2.5-5 2.5v-5z" fill="currentColor"/>',
    "pin": f'<path d="M12 21s-7-6.1-7-11.2C5 5.9 8.1 3 12 3s7 2.9 7 6.8C19 14.9 12 21 12 21z" {_T}/><circle cx="12" cy="9.8" r="2.4" {_T}/>',
    "telefone": f'<path d="M6.5 4h3l1.5 4-2 1.5a11 11 0 0 0 5.5 5.5L16 13l4 1.5v3a2 2 0 0 1-2.2 2A16 16 0 0 1 4.5 6.2 2 2 0 0 1 6.5 4z" {_T} stroke-linejoin="round"/>',
    "email": f'<rect x="3.5" y="5.5" width="17" height="13" rx="2.5" {_T}/><path d="M4.5 7l7.5 6 7.5-6" {_T} {_R}/>',
    "check": f'<path d="M5 12.5l4.2 4.2L19 7" {_T} {_R}/>',
    "alerta": f'<circle cx="12" cy="12" r="8.5" {_T}/><path d="M12 7.8v5" {_T} stroke-linecap="round"/><circle cx="12" cy="16" r="1" fill="currentColor"/>',
    "calendario": f'<rect x="3.5" y="5" width="17" height="15.5" rx="2.5" {_T}/><path d="M3.5 10h17M8 3v4M16 3v4" {_T} stroke-linecap="round"/>',
    "relogio": f'<circle cx="12" cy="12" r="8.5" {_T}/><path d="M12 7.5V12l3 2" {_T} {_R}/>',
    "ingresso": f'<path d="M4 7.5h16v3a1.5 1.5 0 0 0 0 3v3H4v-3a1.5 1.5 0 0 0 0-3v-3z" {_T} stroke-linejoin="round"/><path d="M14.5 8v8" {_T} stroke-linecap="round" stroke-dasharray="1.5 2.5"/>',
    "seta": f'<path d="M5 12h14m-5-5l5 5-5 5" {_T} {_R}/>',
    "pausa": f'<path d="M9 6v12M15 6v12" {_T} stroke-linecap="round"/>',
    "tocar": f'<path d="M8 5.5l10 6.5-10 6.5v-13z" {_T} stroke-linejoin="round"/>',
    "olho": f'{_OLHO}<circle cx="12" cy="12" r="2.8" {_T}/>',
    "olho-fechado": f'{_OLHO}<path d="M4 4l16 16" {_T} stroke-linecap="round"/>',
}


@register.simple_tag
def icone(nome, classe="h-5 w-5"):
    return mark_safe(
        f'<svg viewBox="0 0 24 24" class="{classe}" fill="none" aria-hidden="true">{ICONES[nome]}</svg>'
    )


_BASE = "inline-flex min-h-[44px] items-center justify-center gap-2 px-6 text-base font-semibold tracking-wide transition-[color,background-color,border-color,transform] duration-150 active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-morada-gold focus-visible:ring-offset-2 focus-visible:ring-offset-morada-bg disabled:cursor-not-allowed disabled:opacity-50 disabled:active:scale-100 rounded-control shadow-none"
_VARIANTES = {
    "primary": "bg-morada-gold text-morada-ink hover:bg-morada-gold-soft",
    "secondary": "border border-morada-gold text-morada-gold hover:bg-morada-gold hover:text-morada-ink",
    "ghost": "text-morada-muted hover:bg-morada-surface-2 hover:text-morada-text",
    "danger": "border border-morada-danger/40 text-morada-danger hover:bg-morada-danger/10",
}


@register.simple_tag
def botao(variante="primary", extra=""):
    return f"{_BASE} {_VARIANTES[variante]} {extra}".strip()


_CAMPO = "min-h-[44px] rounded-control border bg-morada-surface px-3 text-base text-morada-text placeholder:text-morada-muted focus:outline-none focus:ring-2 border-morada-border-strong focus:border-morada-gold focus:ring-morada-gold"
_AREA = "rounded-control border border-morada-border-strong bg-morada-surface px-3 py-2 text-base text-morada-text placeholder:text-morada-muted focus:border-morada-gold focus:outline-none focus:ring-2 focus:ring-morada-gold"


@register.simple_tag
def campo(extra=""):
    return f"{_CAMPO} {extra}".strip()


@register.simple_tag
def area():
    return _AREA


register.filter("evento_curta", datas.evento_curta)
register.filter("evento_longa", datas.evento_longa)
register.filter("culto_dia", datas.culto_dia)
register.filter("culto_hora", datas.culto_hora)
register.filter("culto_proximo", datas.culto_proximo)
register.filter("data_hora_curta", datas.data_hora_curta)
register.filter("url_segura", url_http_segura)


@register.simple_tag
def respingos(tema):
    return arte.respingos(tema)


@register.simple_tag(takes_context=True)
def ativo(context, href):
    """O item do menu corresponde a pagina atual (ou a uma subpagina dela)?"""
    request = context.get("request")
    caminho = request.path if request else ""
    if href in ("/", "/admin"):
        return caminho == href
    return caminho == href or caminho.startswith(f"{href}/")
