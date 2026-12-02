import os
import sys


def carregar_env(caminho=".env"):
    """Carrega as variaveis de configuracao.

    Em producao (SaveInCloud/Jelastic) as variaveis chegam pelo ambiente do
    servidor (os.environ), definidas no painel do no Python. Em
    desenvolvimento, caem para o arquivo .env local. O que vier do ambiente
    tem prioridade sobre o arquivo .env.
    """
    config = {}
    if os.path.exists(caminho):
        with open(caminho, encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if not linha or linha.startswith("#") or "=" not in linha:
                    continue
                chave, valor = linha.split("=", 1)
                config[chave.strip()] = valor.strip()

    # Variaveis do ambiente do sistema tem prioridade (ambiente de producao).
    for chave in (
        "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD",
        "FLASK_DEBUG", "FLASK_SECRET_KEY", "SESSION_TIMEOUT_MIN",
        "TLS_CERT", "TLS_KEY",
    ):
        valor = os.environ.get(chave)
        if valor is not None and valor != "":
            config[chave] = valor

    # Sem .env e sem variaveis de ambiente nao ha como conectar no banco.
    if not config.get("DB_PASSWORD") and not config.get("DB_HOST"):
        print("ERRO: configuracao nao encontrada. Em desenvolvimento, copie o")
        print(".env.example para .env. Em producao, defina as variaveis de")
        print("ambiente (DB_HOST, DB_USER, DB_PASSWORD, ...) no painel.")
        sys.exit(1)

    return config
