import random
from memoria import criar_memoria, calcular_imc, atualizar_atributos, eh_anormal


# ============================================================
# CRIAÇÃO DO PERSONAGEM (jogador)
# ============================================================

def criar_personagem():
    """
    Conduz o questionário de criação do personagem jogador.
    O jogador só pode ter IMC dentro da faixa normal (< 40).
    """

    m = criar_memoria()

    print("\n========================================")
    print("       CRIAÇÃO DE PERSONAGEM - REVO")
    print("========================================\n")

    m["nome"] = input("Nome do personagem: ")

    while True:
        try:
            m["peso"] = float(input("Peso (kg): "))
            if m["peso"] > 0:
                break
            print("Peso deve ser maior que zero.")
        except ValueError:
            print("Digite um número válido.")

    while True:
        try:
            m["altura"] = float(input("Altura (m): "))
            if m["altura"] > 0:
                break
            print("Altura deve ser maior que zero.")
        except ValueError:
            print("Digite um número válido.")

    m["imc"] = calcular_imc(m)

    print(f"\nIMC calculado: {round(m['imc'], 2)}")
    print("Calculando seus atributos...\n")
    print("--- QUESTIONÁRIO DE CARISMA ---")

    atualizar_atributos(m)

    return m


# ============================================================
# GERAÇÃO DO INIMIGO (automático)
# ============================================================

# Nomes para criaturas dentro do normal
_NOMES_NORMAIS = [
    "Zargoth", "Velkan", "Draven", "Mordek",
    "Kaelis", "Vorath", "Nerok", "Targus",
    "Relvak", "Shorn", "Duskren", "Valdris"
]

# Nomes para criaturas anormais (Monstro/Besta)
_NOMES_ANORMAIS = [
    "Gorvath", "Bruthas", "Koloss", "Malgur",
    "Thundrak", "Vreth", "Ozgul", "Krommak"
]


def gerar_inimigo():
    """
    Gera um inimigo automaticamente.

    Há 20% de chance de gerar uma criatura anormal (Monstro ou Besta).
    Criaturas anormais têm peso e altura que resultam em IMC >= 40,
    seguem a tabela anormal de atributos e recebem nomes distintos.

    Criaturas normais: peso 50-130kg, altura 1.55-2.05m.
    Monstro:  peso 150-300kg, altura 1.60-2.20m  → IMC ~40-59.9
    Besta:    peso 300-600kg, altura 1.70-2.50m  → IMC ~60+
    """

    m = criar_memoria()

    # Decide o tipo: 80% normal, 10% monstro, 10% besta
    sorteio = random.random()

    if sorteio < 0.80:
        # Inimigo normal
        m["nome"]   = random.choice(_NOMES_NORMAIS)
        m["peso"]   = round(random.uniform(50, 130), 1)
        m["altura"] = round(random.uniform(1.55, 2.05), 2)
        m["atributos"]["Carisma"]["regra"] = lambda mem: random.randint(5, 25)

    elif sorteio < 0.90:
        # Monstro — IMC entre ~40 e 59.9
        m["nome"]   = random.choice(_NOMES_ANORMAIS)
        m["peso"]   = round(random.uniform(150, 300), 1)
        m["altura"] = round(random.uniform(1.60, 2.20), 2)
        # Carisma anormal: 1-10 (presença imponente, comunicação primitiva)
        m["atributos"]["Carisma"]["regra"] = lambda mem: random.randint(1, 10)

    else:
        # Besta — IMC >= 60
        m["nome"]   = random.choice(_NOMES_ANORMAIS)
        m["peso"]   = round(random.uniform(300, 600), 1)
        m["altura"] = round(random.uniform(1.70, 2.50), 2)
        # Carisma anormal: 1-5 (quase incapaz de interação)
        m["atributos"]["Carisma"]["regra"] = lambda mem: random.randint(1, 5)

    m["imc"] = calcular_imc(m)

    atualizar_atributos(m)

    return m


# ============================================================
# EXIBIÇÃO DA FICHA
# ============================================================

def exibir_ficha(m):
    """Imprime a ficha completa do personagem."""

    from memoria import classificacao_imc

    print("\n========================================")
    print(f"  FICHA: {m['nome']}")
    print("========================================")
    print(f"  Peso          : {m['peso']} kg")
    print(f"  Altura        : {m['altura']} m")
    print(f"  IMC           : {round(m['imc'], 2)}")
    print(f"  Classificação : {classificacao_imc(m)}")
    print("\n  ATRIBUTOS")
    print("  ---------")

    for nome, atributo in m["atributos"].items():
        print(f"  {nome:<14}: {atributo['valor']}")

    print("========================================")
