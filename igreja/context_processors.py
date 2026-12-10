from django.utils import timezone

from .site_info import IGREJA, MENU_PAINEL, MENU_SITE


def igreja(request):
    return {
        "igreja": IGREJA,
        "menu_site": MENU_SITE,
        "menu_painel": MENU_PAINEL,
        "ano_atual": timezone.localdate().year,
    }
