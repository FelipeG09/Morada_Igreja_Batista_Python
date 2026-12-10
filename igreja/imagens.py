"""Regras das imagens enviadas pelo painel: so JPEG, PNG ou WebP de ate 10 MB."""
import io
import time
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageOps

FORMATOS = {"JPEG", "PNG", "WEBP"}
TAMANHO_MAXIMO = 10 * 1024 * 1024
LADO_MAXIMO = 1920


def caminho_imagem(instancia, nome):
    p = Path(nome)
    return f"{int(time.time() * 1000)}-{slugify(p.stem) or 'imagem'}{p.suffix.lower()}"


def preparar_imagem(arquivo):
    """Valida o envio, reduz fotos grandes e grava em WebP, para o site continuar rapido.

    Regravar tambem apaga os metadados da foto (como a localizacao de onde foi tirada).
    """
    if arquivo.size > TAMANHO_MAXIMO:
        raise ValidationError("A imagem precisa ter no máximo 10 MB.")
    try:
        arquivo.seek(0)
        imagem = Image.open(arquivo)
        formato = imagem.format
        if formato not in FORMATOS:
            raise ValidationError("Envie uma imagem JPEG, PNG ou WebP.")
        imagem = ImageOps.exif_transpose(imagem)
        imagem.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        if imagem.mode not in ("RGB", "RGBA"):
            imagem = imagem.convert("RGBA" if "transparency" in imagem.info or "A" in imagem.mode else "RGB")
        saida = io.BytesIO()
        imagem.save(saida, "WEBP", quality=85, method=6)
    except ValidationError:
        raise
    except Exception as erro:  # arquivo corrompido ou que nao e imagem
        raise ValidationError("Envie uma imagem JPEG, PNG ou WebP.") from erro
    nome = f"{Path(arquivo.name).stem}.webp"
    return ContentFile(saida.getvalue(), name=nome)
