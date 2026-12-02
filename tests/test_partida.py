"""Testes da tela e de uma partida inteira, com respostas automaticas no lugar do teclado."""

import builtins

import pytest

from batalha_naval import interface, main, ranking
from batalha_naval.tabuleiro import LETRAS


def responder(saida, monkeypatch, filas):
    """Troca o input() por respostas prontas. Para saber qual pergunta foi feita,
    olha a ultima pergunta escrita na tela."""
    filas = {chave: iter(valores) for chave, valores in filas.items()}
    fixas = {"Jogar de novo": "N", "nome para o ranking": "Tester", "ENTER": ""}

    def falso_input(_prompt=""):
        linha = saida.getvalue().rstrip(" ").split("\n")[-1]
        chaves = list(filas) + list(fixas)
        ultima = max(chaves, key=lambda c: linha.rfind(c))
        if linha.rfind(ultima) < 0:
            raise AssertionError("pergunta inesperada: " + linha)
        return fixas[ultima] if ultima in fixas else next(filas[ultima])

    monkeypatch.setattr(builtins, "input", falso_input)


TODAS_AS_CASAS = [f"{letra}{c}" for letra in LETRAS for c in range(1, 9)]


@pytest.mark.parametrize("nivel", ["1", "2", "3"])
def test_partida_completa_com_entradas_erradas(ambiente_de_teste, monkeypatch, nivel):
    responder(
        ambiente_de_teste,
        monkeypatch,
        {
            "Escolha uma opcao": ["9", "2", "1", "3", "4", "5"],
            "Escolha 1, 2 ou 3": [nivel],
            "Como posicionar": ["X", "M"],
            "Casa inicial": ["Z9", "A7", "A1", "A1", "B1", "C1", "C3", "H7"],
            "Direcao": ["Q", "H", "H", "H", "V", "V", "H", "H"],
            "Confirmar": ["N", "S", "S", "S", "S"],
            "Sua jogada": ["abc", "I3", "A0", "A1", "A1"] + TODAS_AS_CASAS[1:],
        },
    )
    main.main()
    texto = ambiente_de_teste.getvalue()
    for esperado in [
        "Escolha uma das opcoes",
        "sai do tabuleiro",
        "encosta em outro navio",
        "Use letra + numero",
        "A linha vai de A a H",
        "A coluna vai de 1 a 8",
        "Voce ja atirou em A1",
        "COMO JOGAR",
        "RANKING - TOP 5",
        "Ate a proxima",
    ]:
        assert esperado in texto
    venceu = "afundou toda a frota" in texto
    perdeu = "afundou sua frota" in texto
    assert venceu != perdeu  # a partida terminou com exatamente um resultado
    assert (len(ranking.carregar_ranking()) == 1) == venceu


def test_posicionamento_aleatorio(ambiente_de_teste, monkeypatch):
    responder(ambiente_de_teste, monkeypatch, {"Como posicionar": ["A"], "Usar esta posicao": ["N", "S"]})
    lado = main.criar_lado()
    interface.posicionar_jogador(lado)
    assert sum(1 for linha in lado["tabuleiro"] for c in linha if c == "N") == 12


def test_historico_guarda_so_as_3_ultimas():
    historico = []
    for k in range(5):
        interface.guardar_mensagem(historico, f"m{k}")
    assert historico == ["m2", "m3", "m4"]


def test_titulo_grande_tem_5_linhas_do_mesmo_tamanho():
    linhas = interface.titulo_grande("BATALHA")
    assert len(linhas) == 5 and len(set(map(len, linhas))) == 1


def test_tela_de_jogo_cabe_em_80_colunas(ambiente_de_teste):
    estado = main.criar_estado("medio")
    interface.console.print(interface.tela_jogo(estado))
    assert max(len(linha) for linha in ambiente_de_teste.getvalue().split("\n")) <= 80
