# ============================================================
# linhagem.py — Sistema de Linhagem
# Projeto REVO RPG — AR Softworks™
# ============================================================

import os, json, uuid
from datetime import datetime
from data_paths import PASTA_LINHAGENS, caminho_linhagem, garantir_pastas
from personagem_linhagem import (
    buscar_personagem, calcular_bonus_total, custo_pl,
    TIPOS_RELACAO, RARIDADES, bonus_pct, ATRIBUTOS_BONUS
)

garantir_pastas()

# ============================================================
# ESTRUTURA
# ============================================================

def relacao_vazia(tipo: str) -> dict:
    """Uma entrada de relação com múltiplas opções e flag de exclusividade."""
    return {
        "tipo":      tipo,
        "opcoes":    [],    # lista de opcao_vazia()
        "exclusivas": True, # se True, jogador só pode escolher 1 das opções
    }

def opcao_vazia() -> dict:
    """Uma opção dentro de uma relação."""
    return {
        "personagem_id":   None,
        "personagem_nome": "",   # nome manual se ID ainda não existe
    }

def linhagem_vazia() -> dict:
    return {
        "id":               None,
        "nome":             "",
        "descricao":        "",
        # Personagem base (obrigatório)
        "personagem_base_id":   None,
        "personagem_base_nome": "",
        # Relações (dict tipo → relacao_vazia)
        "relacoes": {t: relacao_vazia(t) for t in TIPOS_RELACAO},
        # Metadados
        "criado_em":  "",
        "editado_em": "",
    }


# ============================================================
# CÁLCULOS DE BÔNUS CONSOLIDADOS
# ============================================================

def _bonus_de(pid) -> dict:
    """Retorna o bônus de um personagem pelo ID, ou vazio."""
    if not pid:
        return {}
    p = buscar_personagem(pid)
    if not p:
        return {}
    return calcular_bonus_total(p)

def bonus_consolidado(lin: dict) -> dict:
    """
    Soma os bônus de todos os personagens da linhagem:
    personagem_base + todas as opções de cada relação.
    Formato: {"Cosmo": total_pct, "Físico": total_pct, ...}
    """
    totais: dict = {}
    def _acumula(d):
        for k, v in d.items():
            totais[k] = totais.get(k, 0) + v

    _acumula(_bonus_de(lin.get("personagem_base_id")))
    for tipo, rel in lin.get("relacoes", {}).items():
        for op in rel.get("opcoes", []):
            _acumula(_bonus_de(op.get("personagem_id")))
    return totais

def custo_pl_total(lin: dict) -> int:
    """Soma o custo PL de todos os personagens da linhagem."""
    total = 0
    pid_base = lin.get("personagem_base_id")
    p_base = buscar_personagem(pid_base) if pid_base else None
    if p_base:
        total += custo_pl(p_base)
    for tipo, rel in lin.get("relacoes", {}).items():
        for op in rel.get("opcoes", []):
            pid = op.get("personagem_id")
            p = buscar_personagem(pid) if pid else None
            if p:
                total += custo_pl(p)
    return total


# ============================================================
# VALIDAÇÃO
# ============================================================

def linhagem_valida(lin: dict) -> tuple:
    if not lin["nome"].strip():
        return False, "Nome da linhagem não pode ser vazio."
    if not lin.get("personagem_base_id") and not lin.get("personagem_base_nome","").strip():
        return False, "Defina o personagem base da linhagem."
    return True, ""


# ============================================================
# PERSISTÊNCIA — UM ARQUIVO POR LINHAGEM
# ============================================================

def salvar_linhagem(lin: dict) -> str:
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not lin["id"]:
        lin["id"] = str(uuid.uuid4())[:8].upper()
        lin["criado_em"] = agora
    lin["editado_em"] = agora
    with open(caminho_linhagem(lin["id"]), "w", encoding="utf-8") as f:
        json.dump(lin, f, ensure_ascii=False, indent=2)
    return lin["id"]

def listar_linhagens() -> list:
    result = []
    if not os.path.isdir(PASTA_LINHAGENS):
        return result
    for fname in sorted(os.listdir(PASTA_LINHAGENS)):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(PASTA_LINHAGENS,fname),"r",encoding="utf-8") as f:
                    result.append(json.load(f))
            except Exception:
                pass
    result.sort(key=lambda l: l.get("nome",""))
    return result

def buscar_linhagem(lid: str):
    if not lid: return None
    path = caminho_linhagem(lid)
    if not os.path.exists(path): return None
    try:
        with open(path,"r",encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def deletar_linhagem(lid: str):
    path = caminho_linhagem(lid)
    if os.path.exists(path):
        os.remove(path)
