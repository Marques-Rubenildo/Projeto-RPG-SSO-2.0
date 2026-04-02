import json
import os
import random
from datetime import datetime
from data_paths import (
    PASTA_HABILIDADES, PASTA_IMAGENS_HAB,
    caminho_habilidade, garantir_pastas
)

garantir_pastas()

# Alias de compatibilidade
PASTA_IMAGENS = PASTA_IMAGENS_HAB

TAMANHO_IMAGEM = (128, 128)   # padrão único para todas as imagens de habilidade


def _garantir_pillow():
    """Tenta importar Pillow. Se não estiver instalado, instala automaticamente."""
    try:
        import PIL
        return True
    except ImportError:
        import subprocess, sys
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "Pillow", "-q"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except Exception:
            return False


def _redimensionar_crop(img, tamanho):
    """Redimensiona mantendo proporção com crop centralizado (sem distorção)."""
    from PIL import Image as _Img
    alvo_w, alvo_h = tamanho
    orig_w, orig_h = img.size
    escala = max(alvo_w / orig_w, alvo_h / orig_h)
    novo_w = int(orig_w * escala)
    novo_h = int(orig_h * escala)
    img = img.resize((novo_w, novo_h), _Img.LANCZOS)
    esq  = (novo_w - alvo_w) // 2
    topo = (novo_h - alvo_h) // 2
    return img.crop((esq, topo, esq + alvo_w, topo + alvo_h))


def converter_imagem_webp(origem: str, nome_habilidade: str) -> str:
    """
    Converte PNG ou JPEG para WebP em tamanho padronizado 128x128px.
    Retorna o caminho do arquivo gerado.
    Instala Pillow automaticamente se necessário.
    Lança ValueError se o formato não for suportado ou Pillow não puder ser instalado.
    """
    if not _garantir_pillow():
        raise ValueError(
            "A biblioteca Pillow não está instalada e não foi possível instalá-la "
            "automaticamente.\n\nInstale manualmente executando no terminal:\n"
            "    pip install Pillow"
        )

    from PIL import Image

    ext = os.path.splitext(origem)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError(f"Formato não suportado: {ext}. Use PNG ou JPEG.")

    os.makedirs(PASTA_IMAGENS, exist_ok=True)

    import re, time
    nome_seg = re.sub(r"[^a-zA-Z0-9_]", "_", nome_habilidade)[:30]
    ts = int(time.time())
    destino = os.path.join(PASTA_IMAGENS, f"{nome_seg}_{ts}.webp")

    with Image.open(origem) as img_orig:
        if img_orig.mode not in ("RGB", "RGBA"):
            img_orig = img_orig.convert("RGBA")
        img = _redimensionar_crop(img_orig, TAMANHO_IMAGEM)
        img.save(destino, "WEBP", quality=85, method=6)

    return destino



# ============================================================
# TABELAS DE REFERÊNCIA
# ============================================================

TIERS = {
    1: {"nivel_min": 1,  "nivel_max": 5,  "dados": 3},
    2: {"nivel_min": 6,  "nivel_max": 10, "dados": 4},
    3: {"nivel_min": 11, "nivel_max": 15, "dados": 5},
    4: {"nivel_min": 16, "nivel_max": 20, "dados": 6},
    5: {"nivel_min": 21, "nivel_max": 25, "dados": 7},
    6: {"nivel_min": 26, "nivel_max": 30, "dados": 8},
    7: {"nivel_min": 31, "nivel_max": 35, "dados": 9},
}

CUSTOS = {
    # Categoria
    "categoria": {"Física": 3, "Espiritual": 5},

    # Tipo
    "tipo": {"Ativa": 2, "Passiva": 5, "Reação": 3},

    # Recurso consumido
    "recurso": {"PV": 1, "PS": 2, "PE": 3, "PC": 3},

    # Alcance
    # alcance: chave = "distância|unidade"
    "alcance": {
        "Corpo a corpo": 0,
        "Curto (2 unidades)": 1,
        "Médio (4 unidades)": 2,
        "Longo (6 unidades)": 3,
        "Muito longo (8+ unidades)": 4,
    },

    # Área de efeito
    "area": {
        "Si mesmo": 0,
        "Alvo único": 0,
        "Linha": 2,
        "Cone": 3,
        "Área pequena (2 unidades)": 3,
        "Área grande (3+ unidades)": 5,
    },

    # Poder
    "poder": {
        "Fraco (50%)": 1,
        "Normal (100%)": 3,
        "Forte (150%)": 5,
        "Muito forte (200%)": 8,
    },

    # Limitações (reduzem custo)
    "limitacoes": {
        "Castar: 1 turno": -1,
        "Castar: 2 turnos": -2,
        "Recarga: 2 turnos": -1,
        "Recarga: 4 turnos": -2,
        "Requer arma específica": -1,
        "Só funciona em alvo ferido": -2,
    },
}

# Origem da habilidade
ORIGENS_FISICAS = [
    "Técnica de Combate",
    "Técnica de Arma",
    "Arte Marcial",
    "Acrobacia",
    "Liderança",
    "Tática",
]

ORIGENS_ESPIRITUAIS = [
    "Magia",
    "Aura",
    "Cosmo",
    "Energia Espiritual",
    "Invocação",
    "Chakra",
]

ESCOLAS_MAGIA = ["Alteração", "Criação", "Destruição"]

# Efeitos primários por família
EFEITOS_PRIMARIOS = {
    "Ataque":    ["Golpear", "Cortar", "Perfurar", "Esmagar", "Disparar projétil", "Incendiar", "Congelar", "Eletrocutar", "Corroer", "Desintegrar"],
    "Controle":  [
        # Físico
        "Empurrar", "Puxar", "Derrubar", "Imobilizar", "Atrair", "Repelir",
        # Mental
        "Aprisionar", "Redirecionar", "Influenciar", "Iludir", "Confundir",
        "Aterrorizar", "Atormentar", "Hipnotizar", "Prisão mental",
        "Implantar memória", "Redefinir mente", "Telepatia", "Induzir",
    ],
    "Movimento": ["Avançar", "Saltar", "Teleportar", "Deslocar alvo", "Levitar", "Acelerar"],
    "Defesa":    ["Proteger", "Criar barreira", "Criar escudo", "Endurecer", "Reflectir dano", "Anular magia"],
    "Suporte":   ["Curar", "Fortalecer", "Restaurar energia", "Purificar", "Invocar", "Regenerar"],
}

# Efeitos secundários
EFEITOS_SECUNDARIOS = [
    "Nenhum", "Explodir", "Rebater", "Atravessar alvo", "Ricochetear",
    "Criar área", "Expandir impacto", "Drenar energia", "Romper defesa",
    "Cegar", "Silenciar", "Confundir",
]

# Status possíveis
STATUS_POSSIVEIS = [
    "Nenhum",
    # Físicos
    "Sangramento", "Fratura", "Desequilíbrio", "Atordoamento",
    # Elementais
    "Queimadura", "Congelamento", "Choque", "Envenenamento",
    # Mentais/Espirituais
    "Confusão", "Silêncio", "Medo", "Maldição",
    # Positivos
    "Regeneração", "Fortalecimento",
]

# Status compatíveis por efeito primário individual
_S_FIS  = ["Nenhum", "Sangramento", "Fratura", "Desequilíbrio", "Atordoamento"]
_S_ELE  = ["Nenhum", "Queimadura", "Congelamento", "Choque", "Envenenamento"]
_S_MEN  = ["Nenhum", "Confusão", "Silêncio", "Medo", "Maldição"]
_S_POS  = ["Nenhum", "Regeneração", "Fortalecimento"]
_S_MOV  = ["Nenhum", "Desequilíbrio", "Atordoamento", "Fortalecimento"]

STATUS_POR_EFEITO = {
    # Ataque — físicos + elementais
    "Golpear":           _S_FIS + _S_ELE[1:],
    "Cortar":            _S_FIS + _S_ELE[1:],
    "Perfurar":          _S_FIS + _S_ELE[1:],
    "Esmagar":           _S_FIS + _S_ELE[1:],
    "Disparar projétil": _S_FIS + _S_ELE[1:],
    "Incendiar":         ["Nenhum", "Queimadura"],
    "Congelar":          ["Nenhum", "Congelamento"],
    "Eletrocutar":       ["Nenhum", "Choque"],
    "Corroer":           ["Nenhum", "Envenenamento", "Fratura"],
    "Desintegrar":       _S_FIS + _S_ELE[1:],
    # Controle físico
    "Empurrar":          _S_FIS,
    "Puxar":             _S_FIS,
    "Derrubar":          ["Nenhum", "Desequilíbrio", "Atordoamento"],
    "Imobilizar":        ["Nenhum", "Desequilíbrio", "Atordoamento"],
    "Atrair":            _S_FIS,
    "Repelir":           _S_FIS,
    # Controle mental
    "Aprisionar":        _S_FIS + _S_MEN[1:],
    "Redirecionar":      _S_MEN,
    "Influenciar":       _S_MEN,
    "Iludir":            _S_MEN,
    "Confundir":         _S_MEN,
    "Aterrorizar":       _S_MEN,
    "Atormentar":        _S_MEN,
    "Hipnotizar":        _S_MEN,
    "Prisão mental":     _S_MEN,
    "Implantar memória": _S_MEN,
    "Redefinir mente":   _S_MEN,
    "Telepatia":         _S_MEN,
    "Induzir":           _S_MEN,
    # Movimento — Desequilíbrio, Atordoamento, Fortalecimento
    "Avançar":           _S_MOV,
    "Saltar":            _S_MOV,
    "Teleportar":        _S_MOV,
    "Deslocar alvo":     _S_MOV,
    "Levitar":           _S_MOV,
    "Acelerar":          _S_MOV,
    # Defesa — Fortalecimento
    "Proteger":          _S_POS,
    "Criar barreira":    _S_POS,
    "Criar escudo":      _S_POS,
    "Endurecer":         _S_POS,
    "Reflectir dano":    _S_POS,
    "Anular magia":      _S_POS,
    # Suporte — positivos
    "Curar":             _S_POS,
    "Fortalecer":        _S_POS,
    "Restaurar energia": _S_POS,
    "Purificar":         _S_POS,
    "Invocar":           _S_POS,
    "Regenerar":         _S_POS,
}

# Custo dos efeitos especiais
CUSTO_EFEITOS = {
    "Empurrar": 1, "Puxar": 1, "Rebater": 1,
    "Derrubar": 2, "Atravessar alvo": 2, "Expandir impacto": 2,
    "Drenar energia": 3, "Criar área": 3, "Romper defesa": 3,
    "Atordoar": 4, "Cegar": 3, "Silenciar": 3, "Confundir": 3,
    "Teleportar": 5, "Explodir": 4, "Ricochetear": 2,
    "Invocar": 5, "Anular magia": 4,
}

# Custo dos status
CUSTO_STATUS = {
    "Nenhum": 0,
    "Sangramento": 2, "Fratura": 3, "Desequilíbrio": 1, "Atordoamento": 4,
    "Queimadura": 2, "Congelamento": 3, "Choque": 2, "Envenenamento": 3,
    "Confusão": 3, "Silêncio": 2, "Medo": 2, "Maldição": 4,
    "Regeneração": 3, "Fortalecimento": 2,
}

# Tipos de efeito
TIPOS_EFEITO = [
    "Efeito Imediato",
    "Efeito de Duração (Buff/Debuff)",
    "Efeito Periódico (DoT/HoT)",
    "Efeito Condicional",
    "Efeito Reativo",
    "Efeito Canalizado",
    "Efeito Acumulativo (Stack)",
]

# Tipos que exibem campo de duração (turnos)
EFEITO_COM_DURACAO = {
    "Efeito de Duração (Buff/Debuff)",
    "Efeito Periódico (DoT/HoT)",
}

# Tipos que exibem campo de condição
EFEITO_COM_CONDICAO = {
    "Efeito Condicional",
    "Efeito Reativo",
}

# Tipos que permitem Status Aplicado aninhado
EFEITO_COM_STATUS = {
    "Efeito Periódico (DoT/HoT)",
    "Efeito de Duração (Buff/Debuff)",
    "Efeito Acumulativo (Stack)",
}

# Unidades de distância disponíveis
UNIDADES_DISTANCIA = ["Tiles", "Hexágonos", "Metros", "Metros²"]

# Limite de efeitos secundários por Tier
LIMITE_EFEITOS_TIER = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4}

# Raridades de habilidade — bônus de PCn e custo em Pontos de Habilidade (PH)
RARIDADES = ["Comum", "Incomum", "Épica", "Lendária", "Mítica"]

BONUS_PCN_RARIDADE = {
    "Comum":   0,
    "Incomum": 0,   # sem bônus de PCn — diferencial é o custo em PH
    "Épica":   0,
    "Lendária":0,
    "Mítica":  0,
}

CUSTO_PH_RARIDADE = {
    "Comum":   1,
    "Incomum": 2,
    "Épica":   3,
    "Lendária":5,
    "Mítica":  8,
}

# Poder máximo permitido por Tier (percentual do atributo)
PODER_MAX_TIER = {
    1:  50,
    2:  75,
    3: 100,
    4: 125,
    5: 150,
    6: 175,
    7: 200,
}

# Nível máximo do personagem
NIVEL_MAXIMO = 88

def pontos_por_nivel(nivel: int) -> dict:
    """Retorna os pontos ganhos ao atingir determinado nível."""
    nivel = max(1, min(nivel, NIVEL_MAXIMO))
    return {
        "pontos_habilidade": nivel,   # 1 PH por nível, acumulado
        "pontos_linhagem":   nivel,   # 1 PL por nível, acumulado
    }

# ============================================================
# ESTRUTURA DE HABILIDADE
# ============================================================

def habilidade_vazia():
    """Retorna o dicionário base de uma habilidade."""
    return {
        "id":               None,          # UUID gerado ao salvar
        "nome":             "",
        "descricao":        "",
        "tier":             1,
        "pontos_max":       0,
        "pontos_usados":    0,

        # Construção
        "categoria":        None,          # "Física" | "Espiritual"
        "tipo":             None,          # "Ativa" | "Passiva" | "Reação"
        "origem":           None,          # string de ORIGENS_*
        "escola":           None,          # só se origem == "Magia"
        "recurso":          None,          # "PV" | "PS" | "PE" | "PC"
        "custo_recurso":    0,             # quantidade consumida
        "alcance":          "Corpo a corpo",
        "unidade_distancia": "Tiles",      # Tiles | Hexágonos | Metros | Metros²
        "area":             "Alvo único",
        "imagem_path":      None,          # caminho do .webp salvo
        "poder":            "Normal (100%)",
        "efeito_primario":  None,
        "efeito_secundario":"Nenhum",
        "limitacoes":       [],            # lista de strings
        # Tipo de efeito por bloco (prim / sec)
        "tipo_efeito_prim":  "Efeito Imediato",
        "duracao_prim":      0,
        "condicao_prim":     "",
        "status_prim":       "Nenhum",
        "tipo_efeito_status_prim": "Efeito Imediato",
        "duracao_status_prim":     0,
        "tipo_efeito_sec":   "Efeito Imediato",
        "duracao_sec":       0,
        "condicao_sec":      "",
        "status_sec":        "Nenhum",
        "tipo_efeito_status_sec":  "Efeito Imediato",
        "duracao_status_sec":      0,

        # Raridade
        "raridade":         "Comum",       # Comum | Incomum | Épica | Lendária | Mítica

        # Vínculo com personagem de linhagem
        "personagem_id":    "",            # ID do personagem dono desta habilidade

        # Metadados
        "criada_em":        "",
        "equipada":         False,
        "slot":             None,          # 0-11 (12 slots ativos)
        "passiva_slot":     None,          # slot da passiva vinculada (mesmo índice da ativa)
        "passiva_ativa_id": None,          # ID da habilidade ativa que originou esta passiva
    }


# ============================================================
# CÁLCULO DE PONTOS
# ============================================================

def tier_do_nivel(nivel: int) -> int:
    """Retorna o Tier correspondente ao nível do personagem."""
    nivel = max(1, int(nivel))
    for t, info in TIERS.items():
        if info["nivel_min"] <= nivel <= info["nivel_max"]:
            return t
    return 7  # acima do nível máximo da tabela


def rolar_pontos(tier: int) -> int:
    """Rola os dados do tier e retorna o total de pontos disponíveis."""
    dados = TIERS[tier]["dados"]
    return sum(random.randint(1, 6) for _ in range(dados))


def calcular_pontos_usados(h: dict) -> int:
    """Recalcula os pontos gastos com base nas escolhas da habilidade."""
    total = 0

    if h["categoria"]:
        total += CUSTOS["categoria"].get(h["categoria"], 0)
    if h["tipo"]:
        total += CUSTOS["tipo"].get(h["tipo"], 0)
    if h["recurso"]:
        total += CUSTOS["recurso"].get(h["recurso"], 0)

    total += CUSTOS["alcance"].get(h["alcance"], 0)
    total += CUSTOS["area"].get(h["area"], 0)
    total += CUSTOS["poder"].get(h["poder"], 0)

    # Efeito secundário
    total += CUSTO_EFEITOS.get(h["efeito_secundario"], 0)

    # Status aninhados (prim e sec)
    total += CUSTO_STATUS.get(h.get("status_prim", "Nenhum"), 0)
    total += CUSTO_STATUS.get(h.get("status_sec",  "Nenhum"), 0)

    # Limitações (reduzem)
    for lim in h["limitacoes"]:
        total += CUSTOS["limitacoes"].get(lim, 0)

    return total


def pontos_restantes(h: dict) -> int:
    return h["pontos_max"] - calcular_pontos_usados(h)


def habilidade_valida(h: dict) -> tuple[bool, str]:
    """Retorna (True, '') ou (False, mensagem de erro)."""
    if not h["nome"].strip():
        return False, "Nome da habilidade não pode ser vazio."
    if not h["categoria"]:
        return False, "Escolha uma categoria."
    if not h["tipo"]:
        return False, "Escolha um tipo."
    if not h["recurso"]:
        return False, "Escolha um recurso consumido."
    if not h["efeito_primario"]:
        return False, "Escolha um efeito primário."
    if calcular_pontos_usados(h) > h["pontos_max"]:
        return False, f"Pontos insuficientes: usando {calcular_pontos_usados(h)}, máximo {h['pontos_max']}."
    if calcular_pontos_usados(h) <= 0:
        return False, "A habilidade precisa usar pelo menos 1 ponto."
    return True, ""


# ============================================================
# PERSISTÊNCIA — UM ARQUIVO .JSON POR HABILIDADE
# ============================================================

def salvar_habilidade(h: dict) -> str:
    """Salva uma habilidade em seu próprio arquivo. Retorna o ID."""
    import uuid
    if not h["id"]:
        h["id"] = str(uuid.uuid4())[:8].upper()
        h["criada_em"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    h["editada_em"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    h["pontos_usados"] = calcular_pontos_usados(h)
    path = caminho_habilidade(h["id"])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=2)
    return h["id"]


def listar_habilidades() -> list:
    """Retorna todas as habilidades salvas, ordenadas por nome."""
    result = []
    if not os.path.isdir(PASTA_HABILIDADES):
        return result
    for fname in os.listdir(PASTA_HABILIDADES):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(PASTA_HABILIDADES, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                result.append(json.load(f))
        except (json.JSONDecodeError, IOError):
            pass
    result.sort(key=lambda h: h.get("nome", ""))
    return result


def buscar_habilidade(hid: str) -> dict | None:
    """Retorna uma habilidade pelo ID, ou None se não existir."""
    path = caminho_habilidade(hid)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def deletar_habilidade(hid: str):
    """Remove o arquivo da habilidade."""
    path = caminho_habilidade(hid)
    if os.path.exists(path):
        os.remove(path)


def habilidades_equipadas() -> list:
    """Retorna as habilidades atualmente equipadas, ordenadas por slot."""
    todas = listar_habilidades()
    equipadas = [h for h in todas if h.get("equipada") and h.get("slot") is not None]
    equipadas.sort(key=lambda h: h["slot"])
    return equipadas


def equipar_habilidade(hid: str, slot: int):
    """
    Equipa uma habilidade em um slot ativo (0-11).
    Remove qualquer outra habilidade que estivesse nesse slot.
    Desativa também a passiva vinculada ao slot anterior se houver.
    """
    dados = _carregar_arquivo()
    for h in dados["habilidades"]:
        if h.get("slot") == slot:
            h["equipada"] = False
            h["slot"] = None
    for h in dados["habilidades"]:
        if h["id"] == hid:
            h["equipada"] = True
            h["slot"] = slot
    _salvar_arquivo(dados)


def desequipar_habilidade(hid: str):
    """Remove uma habilidade ativa de seu slot e desativa a passiva vinculada."""
    dados = _carregar_arquivo()
    slot_liberado = None
    for h in dados["habilidades"]:
        if h["id"] == hid:
            slot_liberado = h.get("slot")
            h["equipada"] = False
            h["slot"] = None
    # Desativa passiva vinculada ao slot
    if slot_liberado is not None:
        for h in dados["habilidades"]:
            if h.get("passiva_slot") == slot_liberado:
                h["equipada"] = False
                h["passiva_slot"] = None
                h["passiva_ativa_id"] = None
    _salvar_arquivo(dados)


def equipar_passiva(hid_passiva: str, hid_ativa: str):
    """
    Vincula uma habilidade passiva a uma habilidade ativa já equipada.
    A passiva herda o slot da ativa e fica desativada se a ativa for removida.
    Só pode haver uma passiva por slot ativo.
    """
    dados = _carregar_arquivo()
    # Encontra slot da ativa
    slot_ativa = None
    for h in dados["habilidades"]:
        if h["id"] == hid_ativa and h.get("equipada") and h.get("slot") is not None:
            slot_ativa = h["slot"]
            break
    if slot_ativa is None:
        return  # ativa não está equipada

    # Remove passiva anterior do mesmo slot
    for h in dados["habilidades"]:
        if h.get("passiva_slot") == slot_ativa:
            h["equipada"] = False
            h["passiva_slot"] = None
            h["passiva_ativa_id"] = None

    # Equipa nova passiva
    for h in dados["habilidades"]:
        if h["id"] == hid_passiva:
            h["equipada"] = True
            h["passiva_slot"] = slot_ativa
            h["passiva_ativa_id"] = hid_ativa
    _salvar_arquivo(dados)


def desequipar_passiva(hid_passiva: str):
    """Remove a passiva de seu slot vinculado."""
    dados = _carregar_arquivo()
    for h in dados["habilidades"]:
        if h["id"] == hid_passiva:
            h["equipada"] = False
            h["passiva_slot"] = None
            h["passiva_ativa_id"] = None
    _salvar_arquivo(dados)


def passivas_do_slot(slot: int) -> list:
    """Retorna as passivas disponíveis (equipadas) para um slot ativo."""
    todas = listar_habilidades()
    return [h for h in todas
            if h.get("tipo") == "Passiva" and h.get("passiva_slot") == slot]


def custo_ph(h: dict) -> int:
    """Retorna o custo em Pontos de Habilidade para equipar esta habilidade."""
    return CUSTO_PH_RARIDADE.get(h.get("raridade", "Comum"), 1)


def ph_total_equipadas() -> int:
    """Soma o custo PH de todas as habilidades ativas equipadas."""
    return sum(custo_ph(h) for h in habilidades_equipadas())
