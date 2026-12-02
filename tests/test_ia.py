"""Testes da inteligencia do computador nos 3 niveis."""

import pytest

from batalha_naval.ia import (
    atualizar_memoria_pc,
    criar_memoria,
    escolher_tiro_pc,
    matriz_probabilidade,
)
from batalha_naval.tabuleiro import (
    TAMANHO,
    TAMANHOS,
    atirar,
    casas_do_navio,
    colocar_navio,
    criar_lado,
    perdeu,
    posicionar_aleatorio,
)


def jogar_ate_afundar(nivel):
    """O computador atira ate afundar uma frota aleatoria. Devolve o numero de tiros."""
    alvo = criar_lado()
    posicionar_aleatorio(alvo)
    mem = criar_memoria()
    tiros = 0
    while not perdeu(alvo["vidas"]):
        i, j = escolher_tiro_pc(alvo, mem, nivel)
        assert not alvo["tiros"][i][j], "o computador nunca repete uma casa"
        tipo, n = atirar(alvo, i, j)
        atualizar_memoria_pc(alvo, mem, (i, j, tipo, n))
        tiros += 1
        assert tiros <= TAMANHO * TAMANHO
    return tiros


@pytest.mark.parametrize("nivel", ["facil", "medio", "dificil"])
def test_computador_termina_a_partida_sem_repetir_casa(nivel):
    for _ in range(10):
        assert sum(TAMANHOS) <= jogar_ate_afundar(nivel) <= TAMANHO * TAMANHO


def test_dificil_precisa_de_menos_tiros_que_facil():
    facil = sum(jogar_ate_afundar("facil") for _ in range(30)) / 30
    dificil = sum(jogar_ate_afundar("dificil") for _ in range(30)) / 30
    assert dificil < facil


def test_medio_coloca_as_vizinhas_na_fila_depois_de_acertar():
    alvo = criar_lado()
    colocar_navio(alvo, 0, casas_do_navio(3, 3, 4, True))  # D4-D7
    mem = criar_memoria()
    tipo, n = atirar(alvo, 3, 3)
    atualizar_memoria_pc(alvo, mem, (3, 3, tipo, n))
    assert sorted(mem["fila"]) == [(2, 3), (3, 2), (3, 4), (4, 3)]
    assert escolher_tiro_pc(alvo, mem, "medio") in [(2, 3), (3, 2), (3, 4), (4, 3)]


def test_matriz_probabilidade_e_zero_onde_ja_teve_tiro():
    alvo = criar_lado()
    posicionar_aleatorio(alvo)
    atirar(alvo, 0, 0)
    P = matriz_probabilidade(alvo)
    assert P[0][0] == 0
    assert max(max(linha) for linha in P) > 0


def test_matriz_probabilidade_e_maior_no_meio_que_no_canto():
    P = matriz_probabilidade(criar_lado())  # mar sem nenhum tiro
    assert P[3][3] > P[0][0]


def test_dificil_persegue_navio_atingido():
    alvo = criar_lado()
    colocar_navio(alvo, 0, casas_do_navio(3, 2, 4, True))  # D3-D6
    atirar(alvo, 3, 3)
    i, j = escolher_tiro_pc(alvo, criar_memoria(), "dificil")
    assert abs(i - 3) + abs(j - 3) <= 3 and (i == 3 or j == 3)  # na mesma linha ou coluna do acerto
