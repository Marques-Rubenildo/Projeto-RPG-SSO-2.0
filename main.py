from personagem import criar_personagem, gerar_inimigo, exibir_ficha
from batalha import calcular_recursos, calcular_combate, resolver_ataque, aplicar_dano, exibir_resultado


def main():

    # --- Criação do personagem jogador ---
    jogador = criar_personagem()

    # --- Geração do inimigo ---
    print("\nGerando inimigo...")
    inimigo = gerar_inimigo()

    # --- Calcula recursos e estatísticas de combate ---
    calcular_recursos(jogador)
    calcular_recursos(inimigo)

    calcular_combate(jogador)
    calcular_combate(inimigo)

    # --- Exibe fichas ---
    exibir_ficha(jogador)
    exibir_ficha(inimigo)

    # --- Exibe recursos ---
    print("\n  RECURSOS")
    print("  --------")
    for nome, m in [("Jogador", jogador), ("Inimigo", inimigo)]:
        r = m["recursos"]
        c = m["combate"]
        print(f"\n  {m['nome']}")
        print(f"    PV: {r['pv']}  PS: {r['ps']}  PE: {r['pe']}")
        print(f"    Ataque Físico: {c['ataque_fisico']}  "
              f"Ataque Espiritual: {c['ataque_espiritual']}")
        print(f"    Defesa: {c['defesa']}  Resistência: {c['resistencia']}")

    # --- Exemplo de rodada de combate ---
    print("\n\n========================================")
    print("           BATALHA - REVO")
    print("========================================")

    # Jogador ataca inimigo com ataque físico
    resolucao = resolver_ataque(jogador, inimigo, "fisico")
    exibir_resultado(jogador, inimigo, resolucao)

    # Aplica dano baseado no ataque físico do jogador
    dano = int(jogador["combate"]["ataque_fisico"])
    resultado_dano = aplicar_dano(inimigo, dano, direto=resolucao["ataque_oportunidade"])

    print()
    for evento in resultado_dano["eventos"]:
        print(f"  {evento}")

    # Se houve contra-ataque, inimigo responde
    if resolucao["contra_ataque"]:
        print("\n  --- CONTRA-ATAQUE ---")
        contra = resolver_ataque(inimigo, jogador, "fisico")
        exibir_resultado(inimigo, jogador, contra)
        dano_contra = int(inimigo["combate"]["ataque_fisico"])
        resultado_contra = aplicar_dano(jogador, dano_contra, direto=resolucao["ataque_oportunidade"])
        print()
        for evento in resultado_contra["eventos"]:
            print(f"  {evento}")


if __name__ == "__main__":
    main()
