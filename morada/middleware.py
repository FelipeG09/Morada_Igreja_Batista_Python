"""Cabecalhos de seguranca (os mesmos do site anterior)."""

CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob: https:",
        "font-src 'self'",
        "connect-src 'self' https://viacep.com.br",
        "frame-src 'self' https://www.google.com https://maps.google.com",
        "frame-ancestors 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
    ]
)


class CabecalhosDeSeguranca:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        resposta = self.get_response(request)
        resposta["Content-Security-Policy"] = CSP
        resposta["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
        if request.path.startswith(("/admin", "/preview")):
            resposta["Cache-Control"] = "no-store"
            resposta["X-Robots-Tag"] = "noindex, nofollow"
        return resposta
