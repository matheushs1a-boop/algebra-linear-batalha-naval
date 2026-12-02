"""Main: o fluxo do jogo (menu, partida e turnos).

Junta os outros modulos:
  tabuleiro (matrizes) + ia (computador) + interface (tela) + ranking (arquivo).
"""

from __future__ import annotations

import signal
import sys

from batalha_naval import interface as tela
from batalha_naval.ia import atualizar_memoria_pc, criar_memoria, escolher_tiro_pc
from batalha_naval.interface import Estado, console
from batalha_naval.ranking import salvar_no_ranking
from batalha_naval.tabuleiro import (
    NOMES_NAVIOS,
    Casa,
    atirar,
    criar_lado,
    estatisticas,
    nome_casa,
    perdeu,
    posicionar_aleatorio,
)


def criar_estado(nivel: str) -> Estado:
    """Tudo de uma partida guardado num dicionario."""
    return {
        "jogador": criar_lado(),
        "pc": criar_lado(),
        "nivel": nivel,
        "rodada": 1,
        "historico": [],  # vetor das 3 ultimas mensagens
        "mem_pc": criar_memoria(),  # o que o computador lembra
    }


# ============================================================
#  EXECUTAR UM TIRO (vale para o jogador e para o computador)
# ============================================================
def executar_tiro(estado: Estado, casa: Casa, quem: str) -> tuple[int, int, str, int]:
    """Aplica um tiro normal. quem = "jogador" (ataca o mar do pc)
    ou "pc" (ataca o mar do jogador). Devolve (i, j, tipo, n)."""
    mar = "pc" if quem == "jogador" else "jogador"
    alvo = estado[mar]
    rotulo = "Voce" if quem == "jogador" else "Computador"
    cor_rotulo = "bold yellow" if quem == "jogador" else "bold magenta"
    i, j = casa
    tipo, n = atirar(alvo, i, j)
    # o jogador tem suspense ". . ."; o computador ja teve o spinner
    acao = "Disparando" if quem == "jogador" else "Computador dispara"
    tela.efeito_resultado(f"{acao} em {nome_casa(i, j)}", tipo, quem == "jogador")
    texto = {
        "agua": "[blue]agua.[/]",
        "acerto": "[bold red]ACERTOU![/]",
        "afundou": f"[{tela.COR_AFUNDADO}] AFUNDOU o {NOMES_NAVIOS[n]}! [/]",
    }[tipo]
    tela.guardar_mensagem(
        estado["historico"], f"[{cor_rotulo}]{rotulo}[/] em [yellow]{nome_casa(i, j)}[/]: {texto}"
    )
    if tipo == "afundou":
        tela.piscar_navio(estado, mar, n)
    return (i, j, tipo, n)


def turno_computador(estado: Estado) -> None:
    """Spinner 'Computador mirando...' e depois a jogada dele."""
    tela.desenhar(estado)
    casa = escolher_tiro_pc(estado["jogador"], estado["mem_pc"], estado["nivel"])
    if tela.ANIMACAO:
        with console.status("[bold]Computador mirando...[/]", spinner="dots"):
            tela.pausa(0.8)
    resultado = executar_tiro(estado, casa, "pc")
    atualizar_memoria_pc(estado["jogador"], estado["mem_pc"], resultado)


def fim_de_jogo(estado: Estado, venceu: bool) -> None:
    """Tela de VITORIA/DERROTA; na vitoria, salva no ranking."""
    console.clear()
    if venceu:
        tela.fogos()
    console.print(tela.tela_final(estado, venceu))
    if venceu:
        nome = tela.perguntar_nome()
        _, _, precisao = estatisticas(estado["pc"])
        if salvar_no_ranking(nome, estado["nivel"], estado["rodada"], precisao):
            console.print(f"[green]  Salvo no ranking: {nome}, {estado['rodada']} rodadas, {precisao:g}%.[/]")
        else:
            tela.aviso("Nao consegui salvar o ranking.json (pasta sem permissao?).")


# ============================================================
#  PARTIDA
# ============================================================
def partida(nivel: str) -> None:
    """Uma partida inteira: posicionar, trocar tiros ate alguem perder."""
    estado = criar_estado(nivel)
    posicionar_aleatorio(estado["pc"])
    tela.posicionar_jogador(estado["jogador"])

    while True:
        tela.desenhar(estado)
        casa = tela.ler_comando(estado)
        executar_tiro(estado, casa, "jogador")
        if perdeu(estado["pc"]["vidas"]):
            fim_de_jogo(estado, True)
            return
        turno_computador(estado)
        if perdeu(estado["jogador"]["vidas"]):
            fim_de_jogo(estado, False)
            return
        estado["rodada"] += 1


# ============================================================
#  MENU
# ============================================================
def main() -> None:
    """Menu principal. Ctrl+C sai sem mostrar erro."""
    config = {"nivel": "medio"}
    # saida em UTF-8 mesmo quando redirecionada para arquivo no Windows (os desenhos usam █ ■ •)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        while True:
            console.clear()
            console.print(tela.painel_menu(config))
            opcao = tela.perguntar_opcao("Escolha uma opcao (1-5): ", ["1", "2", "3", "4", "5"])
            if opcao == "1":
                while True:
                    partida(config["nivel"])
                    if not tela.perguntar_sim_nao("Jogar de novo? (S/N): "):
                        break
            elif opcao == "2":
                tela.escolher_dificuldade(config)
            elif opcao == "3":
                tela.como_jogar()
            elif opcao == "4":
                tela.mostrar_ranking()
            else:
                break
        console.print("[cyan]Ate a proxima, almirante![/]")
    except (KeyboardInterrupt, EOFError):
        # no executavel o Ctrl+C pode chegar 2 vezes; o segundo e ignorado
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        console.print("\n[grey50]Jogo encerrado.[/]")
    finally:
        console.show_cursor(True)  # garante o cursor visivel, mesmo com Ctrl+C


if __name__ == "__main__":
    main()
