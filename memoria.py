import random

# ============================================================
# ROLAGEM DE DADOS
# ============================================================

def rolar_dados(qtd, lados=6):
    """Rola qtd dados de 'lados' faces e retorna a soma total."""
    total = 0
    for _ in range(qtd):
        total += random.randint(1, lados)
    return total


# ============================================================
# CÁLCULO DE IMC
# ============================================================

def calcular_imc(m):
    """Calcula o IMC a partir do peso e altura salvos na memória."""
    return m["peso"] / (m["altura"] ** 2)


# ============================================================
# DETECÇÃO DE FAIXA ANORMAL
# ============================================================

def eh_anormal(m):
    """
    Retorna True se o IMC está na faixa anormal (>= 40).
    Criaturas anormais (Monstro/Besta) seguem tabela própria
    e só podem ser geradas como inimigos — nunca como jogador.
    """
    return m["imc"] >= 40


def classificacao_imc(m):
    """
    Retorna a classificação textual do IMC.
    Usada para exibição na ficha e no log de batalha.
    """
    imc = m["imc"]

    if imc < 16:     return "Anorexia"
    elif imc < 17:   return "Magreza"
    elif imc < 18.5: return "Desnutrição"
    elif imc < 25:   return "Atlético"
    elif imc < 30:   return "Sobrepeso"
    elif imc < 35:   return "Obesidade"
    elif imc < 40:   return "Adiposidade"
    elif imc < 60:   return "Monstro"
    else:            return "Besta"


# ============================================================
# PONTUAÇÃO DE FÍSICO
# ============================================================

def pontuacao_fisico(m):
    """
    Retorna a pontuação para rolagem de Físico (Nd6).

    Tabela NORMAL (IMC < 40) — curva em sino:
      Anorexia      (< 16)        → 1d6
      Magreza       (16 - 16.9)   → 2d6
      Desnutrição   (17 - 18.4)   → 3d6
      Atlético      (18.5 - 24.9) → 5d6
      Sobrepeso     (25 - 29.9)   → 3d6
      Obesidade     (30 - 34.9)   → 2d6
      Adiposidade   (35 - 39.9)   → 1d6

    Tabela ANORMAL (IMC >= 40):
      Monstro       (40 - 59.9)   → 6d6
      Besta         (60+)         → 7d6
    """
    imc = m["imc"]

    if imc >= 60:  return 7
    if imc >= 40:  return 6

    for minimo, maximo, pontos in m["tabela_imc"]:
        if minimo <= imc < maximo:
            return pontos

    return 1


# ============================================================
# PONTUAÇÃO DE VELOCIDADE E ACELERAÇÃO
# ============================================================

def pontuacao_vel_acel(m):
    """
    Retorna a pontuação para rolagem de Velocidade e Aceleração (Nd6).

    Criaturas NORMAIS usam a mesma tabela do Físico.

    Criaturas ANORMAIS têm penalidade (massa excessiva limita movimento):
      Monstro  (40-59.9) → 2d6
      Besta    (60+)     → 1d6
    """
    if eh_anormal(m):
        return 2 if m["imc"] < 60 else 1

    return pontuacao_fisico(m)


# ============================================================
# PONTUAÇÃO DE INTELIGÊNCIA
# ============================================================

def pontuacao_inteligencia(m):
    """
    Retorna o valor de Inteligencia rolando Nd6, onde N vem da tabela de IMC.
    Minimo: 1. Maximo: 5d6 = 30.

    Tabela NORMAL:
      Anorexia      (< 16)        -> 1d6
      Magreza       (16 - 16.9)   -> 4d6
      Desnutricao   (17 - 18.4)   -> 5d6
      Atletico      (18.5 - 24.9) -> 3d6
      Sobrepeso     (25 - 29.9)   -> 5d6
      Obesidade     (30 - 34.9)   -> 4d6
      Adiposidade   (35 - 39.9)   -> 1d6

    Tabela ANORMAL:
      Monstro       (40 - 59.9)   -> 2d6
      Besta         (60+)         -> 1d6
    """
    imc = m["imc"]

    if imc >= 60:           dados = 1
    elif imc >= 40:         dados = 2
    elif imc < 16:          dados = 1
    elif 16 <= imc < 17:    dados = 4
    elif 17 <= imc < 18.5:  dados = 5
    elif 18.5 <= imc < 25:  dados = 3
    elif 25 <= imc < 30:    dados = 5
    elif 30 <= imc < 35:    dados = 4
    else:                   dados = 1

    return rolar_dados(dados)


# ============================================================
# BONUS/PENALIDADE DE DESTREZA POR IMC
# ============================================================

def bonus_destreza(m):
    """
    Rola dados e aplica bonus (positivo) ou penalidade (negativo)
    na Destreza com base no IMC. Resultado somado apos o calculo base.

    Tabela:
      Anorexia      (< 16)        -> -5d6
      Magreza       (16 - 16.9)   -> +5d6
      Desnutricao   (17 - 18.4)   -> +3d6
      Atletico      (18.5 - 24.9) -> +5d6
      Sobrepeso     (25 - 29.9)   -> -1d6
      Obesidade     (30 - 34.9)   -> -3d6
      Adiposidade   (35 - 39.9)   -> -5d6

    Criaturas anormais (>= 40) nao recebem bonus nem penalidade.
    """
    imc = m["imc"]

    if imc >= 40:           return 0

    if imc < 16:            sinal, qtd = -1, 5
    elif 16 <= imc < 17:    sinal, qtd =  1, 5
    elif 17 <= imc < 18.5:  sinal, qtd =  1, 3
    elif 18.5 <= imc < 25:  sinal, qtd =  1, 5
    elif 25 <= imc < 30:    sinal, qtd = -1, 1
    elif 30 <= imc < 35:    sinal, qtd = -1, 3
    else:                   sinal, qtd = -1, 5

    return sinal * rolar_dados(qtd)


# ============================================================
# QUESTIONARIO DE CARISMA (jogador)
# ============================================================

def calcular_carisma():
    """
    Calcula o Carisma através de 5 perguntas (1-5 cada).
    Apenas para o jogador — inimigos têm Carisma sorteado.
    """
    perguntas = [
        "1. Quão confiante você é em situações sociais?\n"
        "   (1) Muito inseguro  (2) Pouco confiante  (3) Moderado  "
        "(4) Bastante confiante  (5) Extremamente confiante",

        "2. Como você se sai ao convencer os outros?\n"
        "   (1) Raramente persuasivo  (2) Às vezes  (3) Geralmente  "
        "(4) Frequentemente  (5) Altamente persuasivo",

        "3. Você se considera uma pessoa carismática?\n"
        "   (1) Nada  (2) Um pouco  (3) Moderadamente  "
        "(4) Muito  (5) Extremamente carismática",

        "4. Quão confortável você se sente liderando um grupo?\n"
        "   (1) Muito desconfortável  (2) Um pouco  (3) Moderado  "
        "(4) Bastante  (5) Extremamente confortável",

        "5. Com que frequência você lê as emoções dos outros?\n"
        "   (1) Raramente  (2) Ocasionalmente  (3) Frequentemente  "
        "(4) Quase sempre  (5) Sempre"
    ]

    total = 0
    for pergunta in perguntas:
        while True:
            print("\n" + pergunta)
            try:
                valor = int(input("Sua resposta (1-5): "))
                if 1 <= valor <= 5:
                    total += valor
                    break
                else:
                    print("Digite um número entre 1 e 5.")
            except ValueError:
                print("Entrada inválida. Digite um número.")

    return total


# ============================================================
# ATUALIZAÇÃO DE ATRIBUTOS
# ============================================================

def atualizar_atributos(m):
    """
    Aplica a regra de cálculo de cada atributo na ordem correta.
    Destreza depende de Físico e Inteligência — esses dois
    precisam ser calculados antes.
    """
    ordem = [
        "Físico",
        "Velocidade",
        "Aceleração",
        "Inteligência",
        "Destreza",
        "Carisma"
    ]

    for nome in ordem:
        atributo = m["atributos"][nome]
        atributo["valor"] = atributo["regra"](m)

    # Remove as regras após calcular — evita re-execução acidental
    # (rolagens de dados seriam refeitas, corrompendo os valores)
    for atributo in m["atributos"].values():
        atributo.pop("regra", None)


# ============================================================
# CRIAÇÃO DA MEMÓRIA
# ============================================================

def criar_memoria():
    """
    Cria e retorna o dicionário principal da memória do jogo.

    Tabela IMC normal: (mínimo_inclusivo, máximo_exclusivo, pontuação)
    As faixas anormais (>= 40) são tratadas diretamente nas funções
    pontuacao_fisico, pontuacao_vel_acel e pontuacao_inteligencia.
    """

    memoria = {

        "nome":   "",
        "peso":   0.0,
        "altura": 0.0,
        "imc":    0.0,

        # Tabela IMC NORMAL — faixas [min, max)
        "tabela_imc": [
            (0,    16.0,  1),   # Anorexia
            (16.0, 17.0,  2),   # Magreza
            (17.0, 18.5,  3),   # Desnutrição
            (18.5, 25.0,  5),   # Atlético
            (25.0, 30.0,  3),   # Sobrepeso
            (30.0, 35.0,  2),   # Obesidade
            (35.0, 40.0,  1),   # Adiposidade
        ],

        "atributos": {

            "Físico": {
                "valor": 0,
                "regra": lambda m: rolar_dados(pontuacao_fisico(m))
            },

            "Velocidade": {
                "valor": 0,
                "regra": lambda m: rolar_dados(pontuacao_vel_acel(m))
            },

            "Aceleração": {
                "valor": 0,
                "regra": lambda m: rolar_dados(pontuacao_vel_acel(m))
            },

            "Inteligência": {
                "valor": 0,
                "regra": lambda m: pontuacao_inteligencia(m)
            },

            "Destreza": {
                "valor": 0,
                "regra": lambda m: max(1,
                    (
                        (m["atributos"]["Físico"]["valor"] +
                         m["atributos"]["Velocidade"]["valor"] +
                         m["atributos"]["Aceleração"]["valor"]) // 3
                        + m["atributos"]["Inteligência"]["valor"]
                    ) // 2
                    + bonus_destreza(m)
                )
            },

            "Carisma": {
                "valor": 0,
                "regra": lambda m: calcular_carisma()
            }
        }
    }

    return memoria
