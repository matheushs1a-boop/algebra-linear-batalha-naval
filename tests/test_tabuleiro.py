"""Testes das matrizes e vetores do tabuleiro: posicionar, atirar e afundar."""

import pytest

from batalha_naval.tabuleiro import (
    ACERTO,
    AGUA,
    ERRO,
    NAVIO,
    TAMANHO,
    TAMANHOS,
    atirar,
    casas_com_id,
    casas_do_navio,
    colocar_navio,
    contar,
    criar_lado,
    criar_matriz,
    estatisticas,
    ler_casa,
    nome_casa,
    perdeu,
    pode_colocar,
    posicionar_aleatorio,
    submatriz_3x3,
    vizinhos,
)


def test_criar_matriz_tem_8_linhas_de_8_colunas():
    m = criar_matriz(0)
    assert len(m) == TAMANHO
    assert all(len(linha) == TAMANHO for linha in m)


def test_linhas_da_matriz_sao_vetores_independentes():
    m = criar_matriz(0)
    m[0][0] = 5
    assert m[1][0] == 0  # mudar uma linha nao muda as outras


def test_criar_lado_tem_tres_matrizes_e_vetor_vidas():
    lado = criar_lado()
    assert contar(lado["tabuleiro"], AGUA) == TAMANHO * TAMANHO
    assert contar(lado["ids"], -1) == TAMANHO * TAMANHO
    assert contar(lado["tiros"], False) == TAMANHO * TAMANHO
    assert lado["vidas"] == TAMANHOS
    assert lado["vidas"] is not TAMANHOS  # e uma copia


def test_casas_do_navio_horizontal_e_vertical():
    assert casas_do_navio(2, 3, 3, True) == [(2, 3), (2, 4), (2, 5)]
    assert casas_do_navio(2, 3, 3, False) == [(2, 3), (3, 3), (4, 3)]


def test_submatriz_3x3_corta_na_borda():
    assert len(submatriz_3x3(4, 4)) == 9
    assert sorted(submatriz_3x3(0, 0)) == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_vizinhos_no_canto_e_no_meio():
    assert sorted(vizinhos(0, 0)) == [(0, 1), (1, 0)]
    assert len(vizinhos(3, 3)) == 4


def test_pode_colocar_recusa_navio_fora_do_tabuleiro():
    lado = criar_lado()
    ok, motivo = pode_colocar(lado["ids"], casas_do_navio(0, 6, 4, True))
    assert not ok and "sai do tabuleiro" in motivo


def test_pode_colocar_recusa_navio_encostado_ate_na_diagonal():
    lado = criar_lado()
    colocar_navio(lado, 0, casas_do_navio(0, 0, 4, True))  # A1-A4
    assert not pode_colocar(lado["ids"], casas_do_navio(1, 0, 3, True))[0]  # logo abaixo
    assert not pode_colocar(lado["ids"], casas_do_navio(1, 4, 2, True))[0]  # na diagonal
    assert pode_colocar(lado["ids"], casas_do_navio(2, 0, 3, True))[0]  # com uma linha de folga


def test_posicionar_aleatorio_coloca_todos_os_navios_sem_encostar():
    for _ in range(50):
        lado = criar_lado()
        posicionar_aleatorio(lado)
        assert contar(lado["tabuleiro"], NAVIO) == sum(TAMANHOS)
        for n, tamanho in enumerate(TAMANHOS):
            casas = casas_com_id(lado["ids"], n)
            assert len(casas) == tamanho
            # nenhuma casa vizinha (3x3) pertence a OUTRO navio
            for i, j in casas:
                for a, b in submatriz_3x3(i, j):
                    assert lado["ids"][a][b] in (-1, n)


def test_atirar_na_agua_marca_erro():
    lado = criar_lado()
    assert atirar(lado, 5, 5) == ("agua", -1)
    assert lado["tabuleiro"][5][5] == ERRO
    assert lado["tiros"][5][5] is True


def test_atirar_no_navio_tira_vida_e_afunda():
    lado = criar_lado()
    colocar_navio(lado, 3, casas_do_navio(7, 0, 2, True))  # destroyer em H1-H2
    assert atirar(lado, 7, 0) == ("acerto", 3)
    assert lado["vidas"][3] == 1
    assert lado["tabuleiro"][7][0] == ACERTO
    assert atirar(lado, 7, 1) == ("afundou", 3)
    assert lado["vidas"][3] == 0


def test_perdeu_quando_vetor_vidas_zera():
    assert not perdeu([0, 0, 0, 1])
    assert perdeu([0, 0, 0, 0])


def test_estatisticas_contam_na_matriz():
    lado = criar_lado()
    colocar_navio(lado, 0, casas_do_navio(0, 0, 4, True))
    atirar(lado, 0, 0)
    atirar(lado, 5, 5)
    assert estatisticas(lado) == (2, 1, 50.0)
    assert estatisticas(criar_lado()) == (0, 0, 0.0)


@pytest.mark.parametrize("texto, casa", [("A1", (0, 0)), ("C4", (2, 3)), ("H8", (7, 7))])
def test_ler_casa_valida(texto, casa):
    assert ler_casa(texto) == casa
    assert nome_casa(*casa) == texto


@pytest.mark.parametrize(
    "texto, erro",
    [("", "letra"), ("4C", "letra"), ("I3", "A a H"), ("A0", "1 a 8"), ("A9", "1 a 8")],
)
def test_ler_casa_invalida(texto, erro):
    with pytest.raises(ValueError, match=erro):
        ler_casa(texto)
