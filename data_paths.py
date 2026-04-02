# ============================================================
# data_paths.py — Caminhos centralizados de dados
# Projeto REVO RPG — AR Softworks™
# ============================================================

import os

# Raiz do projeto (pasta onde ficam os .py)
BASE = os.path.dirname(os.path.abspath(__file__))

# Pasta raiz de dados
DATA = os.path.join(BASE, "data")

# Subpastas
PASTA_HABILIDADES  = os.path.join(DATA, "habilidades")   # um .json por habilidade
PASTA_PERSONAGENS  = os.path.join(DATA, "personagens")   # um .json por personagem de linhagem
PASTA_LINHAGENS    = os.path.join(DATA, "linhagens")     # um .json por linhagem
PASTA_IMAGENS_HAB  = os.path.join(DATA, "imagens", "habilidades")  # .webp das habilidades
PASTA_IMAGENS_PERS = os.path.join(DATA, "imagens", "personagens")  # imagens dos personagens


def garantir_pastas():
    """Cria todas as pastas necessárias se não existirem."""
    for pasta in (
        PASTA_HABILIDADES,
        PASTA_PERSONAGENS,
        PASTA_LINHAGENS,
        PASTA_IMAGENS_HAB,
        PASTA_IMAGENS_PERS,
    ):
        os.makedirs(pasta, exist_ok=True)


def caminho_habilidade(hid: str) -> str:
    return os.path.join(PASTA_HABILIDADES, f"{hid}.json")


def caminho_personagem(pid: str) -> str:
    return os.path.join(PASTA_PERSONAGENS, f"{pid}.json")


def caminho_linhagem(lid: str) -> str:
    return os.path.join(PASTA_LINHAGENS, f"{lid}.json")


# Chama ao importar para garantir que as pastas existam
garantir_pastas()
