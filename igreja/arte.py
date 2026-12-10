"""Respingos dourados do cabecalho das paginas (mesmo sorteio do site anterior)."""
import math
from functools import lru_cache

SEMENTES = {"programacao": 11, "eventos": 29, "sobre": 47, "contato": 83}
LARGURA, ALTURA = 1200, 400


def _sorteio(semente):
    estado = semente

    def proximo():
        nonlocal estado
        estado = (estado * 1664525 + 1013904223) % 4294967296
        return estado / 4294967296

    return proximo


@lru_cache(maxsize=None)
def respingos(tema, quantidade=90):
    sortear = _sorteio(SEMENTES[tema])
    resultado = []
    for _ in range(quantidade):
        x = LARGURA * sortear() ** 0.6
        y = ALTURA * sortear() ** 0.8
        tamanho = 2 + sortear() * 6
        lados = 3 + math.floor(sortear() * 3)
        giro = sortear() * math.pi * 2
        pontos = []
        for lado in range(lados):
            angulo = giro + (lado / lados) * math.pi * 2
            raio = tamanho * (0.55 + sortear() * 0.45)
            pontos.append(f"{x + math.cos(angulo) * raio:.1f},{y + math.sin(angulo) * raio:.1f}")
        forca = 0.3 + 0.7 * (x / LARGURA)
        resultado.append((" ".join(pontos), f"{(0.25 + sortear() * 0.55) * forca:.2f}"))
    return tuple(resultado)
