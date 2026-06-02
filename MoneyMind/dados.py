import json
import os

ARQUIVO = "dados.json"


def carregar_dados():
    """Lê o arquivo JSON e retorna a lista de movimentações."""

    if not os.path.exists(ARQUIVO):
        return []

    try:
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            conteudo = f.read().strip()

            if not conteudo:
                return []

            return json.loads(conteudo)

    except (json.JSONDecodeError, OSError):
        return []


def salvar_dados(lista):
    """Salva a lista de movimentações no arquivo JSON."""

    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=4)