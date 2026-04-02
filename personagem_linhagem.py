# ============================================================
# personagem_linhagem.py
# Projeto REVO RPG — AR Softworks™
# ============================================================

import os, json, uuid
from datetime import datetime
from data_paths import PASTA_PERSONAGENS, caminho_personagem, garantir_pastas

garantir_pastas()

CLASSES_LINHAGEM = [
    "Velocista","Pyromancer","Bodhisatva","Venomancer",
    "Ilusionista","Bardo","Monge","Titã",
    "Cryomancer","Shinigami","Necromancer","Psiônico",
]

RARIDADES = {
    "D":  {"label":"D  — Comum",    "custo_pl": 3, "bonus_pct": 1,  "max_atributos":1},
    "C":  {"label":"C  — Incomum",  "custo_pl": 5, "bonus_pct": 2,  "max_atributos":2},
    "B":  {"label":"B  — Raro",     "custo_pl": 7, "bonus_pct": 3,  "max_atributos":3},
    "A":  {"label":"A  — Épico",    "custo_pl": 8, "bonus_pct": 5,  "max_atributos":4},
    "S":  {"label":"S  — Lendário", "custo_pl": 9, "bonus_pct": 8,  "max_atributos":5},
    "SS": {"label":"SS — Mítico",   "custo_pl":12, "bonus_pct":13,  "max_atributos":6},
}

GRAUS_ORDENADOS = ["D","C","B","A","S","SS"]

ATRIBUTOS_BONUS = ["Físico","Velocidade","Aceleração","Inteligência","Carisma","Destreza"]

TIPOS_RELACAO = ["Mestre","Antecessor","Sucessor","Rival","Parceiro de Treino"]


def personagem_vazio() -> dict:
    return {
        "id":              None,
        "nome":            "",
        "titulo":          "",
        "classe":          "",
        "descricao":       "",
        "raridade":        "D",
        "imagem_path":     None,
        "atributos_bonus": [],   # lista de strings, max = max_atributos(raridade)
        "habilidades":     [],   # IDs de habilidades vinculadas
        "criado_em":       "",
        "editado_em":      "",
    }


def bonus_pct(p: dict) -> float:
    return float(RARIDADES.get(p.get("raridade","D"),{}).get("bonus_pct",1))

def max_atributos(p: dict) -> int:
    return RARIDADES.get(p.get("raridade","D"),{}).get("max_atributos",1)

def custo_pl(p: dict) -> int:
    return RARIDADES.get(p.get("raridade","D"),{}).get("custo_pl",3)

def calcular_bonus_total(p: dict) -> dict:
    """Retorna bônus do personagem: Cosmo automático + atributos escolhidos."""
    pct = bonus_pct(p)
    result = {"Cosmo": pct}
    for atr in p.get("atributos_bonus",[]):
        if atr in ATRIBUTOS_BONUS:
            result[atr] = pct
    return result

def aplicar_bonus(p: dict, atributos_jogador: dict) -> dict:
    resultado = dict(atributos_jogador)
    for atr, pct in calcular_bonus_total(p).items():
        if atr == "Cosmo":
            resultado["cosmo_max"] = resultado.get("cosmo_max",100) * (1+pct/100)
        elif atr in resultado:
            resultado[atr] = resultado[atr] * (1+pct/100)
    return resultado

def personagem_valido(p: dict) -> tuple:
    if not p["nome"].strip():
        return False, "Nome não pode ser vazio."
    if p["raridade"] not in RARIDADES:
        return False, f"Raridade inválida."
    limite = max_atributos(p)
    if len(p.get("atributos_bonus",[])) > limite:
        return False, f"Raridade {p['raridade']} permite no máximo {limite} atributo(s)."
    return True, ""


# ── Persistência ──────────────────────────────────────────

def salvar_personagem(p: dict) -> str:
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not p["id"]:
        p["id"] = str(uuid.uuid4())[:8].upper()
        p["criado_em"] = agora
    p["editado_em"] = agora
    with open(caminho_personagem(p["id"]), "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
    return p["id"]

def listar_personagens() -> list:
    result = []
    if not os.path.isdir(PASTA_PERSONAGENS):
        return result
    for fname in sorted(os.listdir(PASTA_PERSONAGENS)):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(PASTA_PERSONAGENS,fname),"r",encoding="utf-8") as f:
                    result.append(json.load(f))
            except Exception:
                pass
    result.sort(key=lambda p: p.get("nome",""))
    return result

def buscar_personagem(pid: str):
    if not pid: return None
    path = caminho_personagem(pid)
    if not os.path.exists(path): return None
    try:
        with open(path,"r",encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def deletar_personagem(pid: str):
    path = caminho_personagem(pid)
    if os.path.exists(path):
        os.remove(path)

def resolver_nome(pid, fallback="—") -> str:
    if pid:
        p = buscar_personagem(pid)
        if p: return p["nome"]
    return fallback

def pl_total_equipados(ids: list) -> int:
    return sum(custo_pl(p) for pid in ids if (p := buscar_personagem(pid)))
