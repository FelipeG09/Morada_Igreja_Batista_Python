from urllib.parse import urlsplit


def url_http_segura(valor):
    """So links http(s) podem virar href; "javascript:" e afins sao recusados."""
    valor = (valor or "").strip()
    try:
        partes = urlsplit(valor)
    except ValueError:
        return ""
    return valor if partes.scheme.lower() in ("http", "https") and partes.netloc else ""
