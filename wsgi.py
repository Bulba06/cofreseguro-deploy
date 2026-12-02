"""Ponto de entrada WSGI para producao (SaveInCloud/Jelastic).

O servidor de aplicacao (gunicorn) importa o objeto `application` deste
arquivo. O bloco __main__ do app.py - servidor de desenvolvimento do Flask
com certificado autoassinado - NAO e usado em producao: quem termina o TLS
e o balanceador Nginx da plataforma, e o Flask roda atras dele em HTTP
interno.
"""
import os

from werkzeug.middleware.proxy_fix import ProxyFix

from app import app

# O Nginx (balanceador) termina o HTTPS e encaminha a requisicao para o no
# Python por HTTP interno, adicionando os cabecalhos X-Forwarded-*. O ProxyFix
# faz o Flask confiar nesses cabecalhos (1 proxy na frente), de modo que o
# esquema HTTPS seja reconhecido - necessario para o cookie Secure e para
# redirects/url_for gerarem URLs https.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

# Endurecimento do cookie de sessao em producao (servido sempre sob HTTPS).
app.config.update(
    SESSION_COOKIE_SECURE=True,     # o cookie so e enviado em conexoes HTTPS
    SESSION_COOKIE_HTTPONLY=True,   # inacessivel ao JavaScript (anti-XSS)
    SESSION_COOKIE_SAMESITE="Lax",  # mitiga CSRF entre sites
)

# mod_wsgi/gunicorn procuram por um objeto chamado "application".
application = app


if __name__ == "__main__":
    # Permite rodar o artefato de producao localmente, se necessario.
    porta = int(os.environ.get("PORT", "8080"))
    application.run(host="0.0.0.0", port=porta)

# Adaptador WSGI->ASGI (o engine de producao usa worker ASGI/uvicorn).
from asgiref.wsgi import WsgiToAsgi
asgi_app = WsgiToAsgi(application)
