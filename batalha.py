# ============================================================
# MÓDULO DE BATALHA - REVO
# ============================================================
#
# Recursos:
#   PV (Pontos de Vida)     - saúde física
#   PS (Pontos de Stamina)  - fôlego e resistência física
#   PE (Pontos de Espírito) - capacidade mental
#
# Estatísticas de combate derivadas dos atributos:
#   Defesa          = média(Físico, Velocidade, Aceleração, Destreza)
#   Resistência     = média(Físico, Inteligência, Carisma)
#   Ataque Físico   = média(Físico, Velocidade, Aceleração)
#   Ataque Espiritual = média(Físico, Inteligência, Carisma)
#
# Resolução de ataque:
#   diferença% = ((ataque - defesa) / defesa) * 100
#
#   >= 100%   → Dano Crítico
#   >= 50%    → Dano Normal
#   >= 25%    → Dano Mitigado
#   == 0%     → Bloqueio
#   <= -25%   → Contra-ataque de Oportunidade (alvo contra-ataca)
#   <= -50%   → Contra-ataque + Ataque de Oportunidade (ignora defesa)
# ============================================================


# ============================================================
# CÁLCULO DE RECURSOS
# ============================================================

def calcular_recursos(m):
    """
    Calcula PV, PS e PE com base nos atributos e IMC do personagem.
    Os valores são adicionados diretamente na memória do personagem.

    Regras:
      PV: baseado em Físico. IMC atlético dá bônus de 10%.
          IMC fora da faixa saudável aplica penalidade de 10%.

      PS: baseado em Físico + Velocidade. Mesma penalidade/bônus do IMC.

      PE: baseado em Inteligência + Carisma. Não é afetado pelo IMC.

    PV só é afetado por PS e PE quando ambos chegam a zero.
    """

    atributos = m["atributos"]
    imc = m["imc"]

    fisico       = atributos["Físico"]["valor"]
    velocidade   = atributos["Velocidade"]["valor"]
    inteligencia = atributos["Inteligência"]["valor"]
    carisma      = atributos["Carisma"]["valor"]

    # Fator IMC: bônus para faixa atlética, penalidade para extremos
    if 18.5 <= imc <= 24.9:
        fator_imc = 1.10
    elif imc < 16 or imc >= 35:
        fator_imc = 0.85
    else:
        fator_imc = 0.95

    pv = max(1, round(fisico * 10 * fator_imc))
    ps = max(1, round((fisico + velocidade) * 5 * fator_imc))
    pe = max(1, round((inteligencia + carisma) * 5))

    m["recursos"] = {
        "pv":     pv,
        "ps":     ps,
        "pe":     pe,
        "pv_max": pv,
        "ps_max": ps,
        "pe_max": pe
    }


# ============================================================
# CÁLCULO DAS ESTATÍSTICAS DE COMBATE
# ============================================================

def calcular_combate(m):
    """
    Calcula as estatísticas de combate derivadas dos atributos.
    Os valores são adicionados diretamente na memória do personagem.
    """

    a = m["atributos"]

    fisico       = a["Físico"]["valor"]
    velocidade   = a["Velocidade"]["valor"]
    aceleracao   = a["Aceleração"]["valor"]
    destreza     = a["Destreza"]["valor"]
    inteligencia = a["Inteligência"]["valor"]
    carisma      = a["Carisma"]["valor"]

    m["combate"] = {
        "defesa"           : round((fisico + velocidade + aceleracao + destreza) / 4, 2),
        "resistencia"      : round((fisico + inteligencia + carisma) / 3, 2),
        "ataque_fisico"    : round((fisico + velocidade + aceleracao) / 3, 2),
        "ataque_espiritual": round((fisico + inteligencia + carisma) / 3, 2)
    }


# ============================================================
# RESOLUÇÃO DE ATAQUE
# ============================================================

def resolver_ataque(agressor, alvo, tipo, fator=1.0):
    """
    Resolve um ataque entre dois personagens.

    Parâmetros:
      agressor : memória do personagem que ataca
      alvo     : memória do personagem que defende
      tipo     : "fisico" ou "espiritual"
      fator    : multiplicador de poder da habilidade (padrão 1.0)

    Retorna um dicionário com:
      - tipo de ataque
      - valor do ataque (já multiplicado pelo fator)
      - valor da defesa/resistência
      - diferença percentual
      - resultado (bloqueio, dano_mitigado, etc.)
      - contra_ataque (True/False)
      - ataque_oportunidade (True/False - ignora defesa)
    """

    if tipo == "fisico":
        ataque = agressor["combate"]["ataque_fisico"] * fator
        defesa = alvo["combate"]["defesa"]
    else:
        ataque = agressor["combate"]["ataque_espiritual"] * fator
        defesa = alvo["combate"]["resistencia"]

    # Evita divisão por zero
    if defesa == 0:
        diferenca = 100.0
    else:
        diferenca = ((ataque - defesa) / defesa) * 100

    # Determinando resultado com base na diferença percentual
    contra_ataque       = False
    ataque_oportunidade = False

    if diferenca >= 100:
        resultado = "dano_critico"

    elif diferenca >= 50:
        resultado = "dano_normal"

    elif diferenca >= 25:
        resultado = "dano_mitigado"

    elif diferenca > -25:
        resultado = "bloqueio"

    elif diferenca <= -50:
        resultado = "bloqueio"
        contra_ataque = True
        ataque_oportunidade = True   # ignora defesa

    else:  # diferenca <= -25
        resultado = "bloqueio"
        contra_ataque = True

    return {
        "tipo"               : tipo,
        "ataque"             : ataque,
        "defesa"             : defesa,
        "diferenca_pct"      : round(diferenca, 2),
        "resultado"          : resultado,
        "contra_ataque"      : contra_ataque,
        "ataque_oportunidade": ataque_oportunidade
    }


# ============================================================
# APLICAÇÃO DE DANO
# ============================================================

def aplicar_dano(alvo, dano, direto=False):
    """
    Aplica dano ao alvo seguindo a hierarquia de recursos:
      1. Dano vai para PS primeiro.
      2. Se PS = 0, dano vai para PE (stun ativo).
      3. Se PS = 0 E PE = 0, dano vai para PV.

    Se direto=True (ataque de oportunidade), o dano vai direto
    para PV, ignorando PS e PE.

    Retorna um dicionário descrevendo o que aconteceu.
    """

    recursos = alvo["recursos"]
    eventos = []

    if direto:
        recursos["pv"] = max(0, recursos["pv"] - dano)
        eventos.append(f"Dano direto de {dano} em PV!")

    else:
        if recursos["ps"] > 0:
            recursos["ps"] = max(0, recursos["ps"] - dano)
            eventos.append(f"Dano de {dano} em PS.")

            if recursos["ps"] == 0:
                eventos.append("PS zerado! Personagem em STUN.")

        elif recursos["pe"] > 0:
            recursos["pe"] = max(0, recursos["pe"] - dano)
            eventos.append(f"Dano de {dano} em PE (PS já zerado).")

            if recursos["pe"] == 0:
                eventos.append("PE zerado! Perda de consciência.")

        else:
            recursos["pv"] = max(0, recursos["pv"] - dano)
            eventos.append(f"Dano de {dano} em PV (PS e PE zerados).")

    morto = recursos["pv"] == 0

    if morto:
        eventos.append(f"{alvo['nome']} foi derrotado!")

    return {
        "eventos": eventos,
        "morto"  : morto,
        "recursos": {
            "pv": recursos["pv"],
            "ps": recursos["ps"],
            "pe": recursos["pe"]
        }
    }


# ============================================================
# EXIBIÇÃO DO RESULTADO DO ATAQUE
# ============================================================

def exibir_resultado(agressor, alvo, resolucao):
    """Exibe o resultado de um ataque de forma legível."""

    tipo_label = "Físico" if resolucao["tipo"] == "fisico" else "Espiritual"

    resultados_texto = {
        "dano_critico" : "💥 DANO CRÍTICO",
        "dano_normal"  : "⚔  Dano Normal",
        "dano_mitigado": "🛡  Dano Mitigado",
        "bloqueio"     : "🔰 Bloqueio"
    }

    print(f"\n  {agressor['nome']} ataca {alvo['nome']} [{tipo_label}]")
    print(f"  Ataque: {resolucao['ataque']}  x  Defesa: {resolucao['defesa']}")
    print(f"  Diferença: {resolucao['diferenca_pct']}%")
    print(f"  Resultado: {resultados_texto.get(resolucao['resultado'], resolucao['resultado'])}")

    if resolucao["contra_ataque"]:
        print("  ↩  O alvo realiza um CONTRA-ATAQUE!")

    if resolucao["ataque_oportunidade"]:
        print("  ⚡ O alvo realiza um ATAQUE DE OPORTUNIDADE (ignora defesa)!")
