"""Datas em portugues, no horario de Brasilia, sem depender do idioma do servidor."""
from django.utils import timezone

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def evento_curta(data):
    return f"{data.day:02d} de {MESES[data.month - 1][:3]}." if data else ""


def evento_longa(data):
    if not data:
        return ""
    texto = f"{DIAS[data.weekday()]}, {data.day} de {MESES[data.month - 1]} de {data.year}"
    return texto[0].upper() + texto[1:]


def culto_dia(momento):
    d = timezone.localtime(momento)
    return f"{DIAS[d.weekday()]}, {d.day:02d} de {MESES[d.month - 1]} de {d.year}"


def culto_hora(momento):
    return timezone.localtime(momento).strftime("%H:%M")


def culto_proximo(momento):
    d = timezone.localtime(momento)
    return f"{DIAS[d.weekday()]}, {d.day:02d} de {MESES[d.month - 1]} às {d:%H:%M}"


def data_hora_curta(momento):
    return timezone.localtime(momento).strftime("%d/%m/%Y, %H:%M")
