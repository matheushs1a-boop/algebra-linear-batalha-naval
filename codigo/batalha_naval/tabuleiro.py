"""Tabuleiro: as MATRIZES e os VETORES que formam o "cerebro" do jogo.

Cada mar (o seu e o do computador) e um "lado", com:
  - matriz tabuleiro : o que existe em cada casa (agua, navio, acerto, erro)
  - matriz ids       : QUAL navio esta em cada casa (-1 = nenhum)
  - matriz tiros     : onde esse mar ja levou tiro (True / False)
  - vetor vidas      : quantas casas inteiras cada navio ainda tem

Este modulo nao desenha nada na tela: so guarda e muda as matrizes.
"""

from __future__ import annotations

import random
import re
from typing import Any

from batalha_naval.algebra import E2, R, hadamard, matriz_vetor, soma_entradas

# ============================================================
#  CONFIGURACOES
# ============================================================
TAMANHO = 8  # tabuleiro 8x8
LETRAS = "ABCDEFGH"  # vetor com o nome das linhas

# VETORES paralelos: o indice n de um corresponde ao indice n do outro
NOMES_NAVIOS = ["Porta-avioes", "Encouracado", "Submarino", "Destroyer"]
TAMANHOS = [4, 3, 3, 2]

# Simbolos guardados DENTRO da matriz tabuleiro
AGUA = "~"
NAVIO = "N"
ACERTO = "X"
ERRO = "o"

# Niveis de dificuldade (chave -> nome mostrado na tela)
NIVEIS = {"facil": "Facil", "medio": "Medio", "dificil": "Dificil"}

# Apelidos de tipos, so para deixar as dicas de tipo mais faceis de ler
Matriz = list[list[Any]]  # lista de listas
Casa = tuple[int, int]  # (linha, coluna)
Lado = dict[str, Any]  # as 3 matrizes + o vetor vidas de um mar


# ============================================================
#  MATRIZES E VETORES BASICOS
# ============================================================
def criar_matriz(valor: Any) -> Matriz:
    """Cria uma MATRIZ TAMANHO x TAMANHO preenchida com 'valor'."""
    matriz = []
    for _i in range(TAMANHO):
        linha = []  # cada linha e um VETOR
        for _j in range(TAMANHO):
            linha.append(valor)
        matriz.append(linha)
    return matriz


def criar_lado() -> Lado:
    """Um 'lado' do jogo = 3 matrizes + 1 vetor, guardados juntos num dicionario."""
    return {
        "tabuleiro": criar_matriz(AGUA),  # matriz de simbolos
        "ids": criar_matriz(-1),  # matriz: qual navio esta em cada casa
        "tiros": criar_matriz(False),  # matriz: casas que ESTE mar ja recebeu tiro
        "vidas": TAMANHOS.copy(),  # vetor de vidas (copia dos tamanhos)
    }


def dentro(i: int, j: int) -> bool:
    """A posicao (i, j) esta dentro da matriz?"""
    return 0 <= i < TAMANHO and 0 <= j < TAMANHO


def contar(matriz: Matriz, valor: Any) -> int:
    """Conta quantas casas da matriz tem esse valor (percorre linhas e colunas)."""
    total = 0
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if matriz[i][j] == valor:
                total += 1
    return total


def casas_do_navio(linha: int, col: int, tamanho: int, horizontal: bool) -> list[Casa]:
    """VETOR com as posicoes de um navio. Cada casa e a origem + k passos
    na direcao (0, 1) se horizontal, ou (1, 0) se vertical."""
    d = E2 if horizontal else matriz_vetor(R, E2)  # R gira a direcao: R.(0, 1) = (1, 0)
    return [(linha + k * d[0], col + k * d[1]) for k in range(tamanho)]


def submatriz_3x3(linha: int, col: int) -> list[Casa]:
    """VETOR com as posicoes da submatriz 3x3 em volta de (linha, col),
    cortando o que sair do tabuleiro."""
    casas = []
    for i in range(linha - 1, linha + 2):
        for j in range(col - 1, col + 2):
            if dentro(i, j):
                casas.append((i, j))
    return casas


def vizinhos(linha: int, col: int) -> list[Casa]:
    """As 4 casas vizinhas: cima, baixo, esquerda, direita."""
    casas = []
    for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        if dentro(linha + di, col + dj):
            casas.append((linha + di, col + dj))
    return casas


def casas_com_id(ids: Matriz, n: int) -> list[Casa]:
    """Procura o numero n dentro da matriz ids e devolve um VETOR com as posicoes."""
    casas = []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if ids[i][j] == n:
                casas.append((i, j))
    return casas


def nome_casa(i: int, j: int) -> str:
    """(2, 3) vira 'C4'."""
    return f"{LETRAS[i]}{j + 1}"


def ler_casa(texto: str) -> Casa:
    """'C4' vira (2, 3). Se for invalido, levanta ValueError com a explicacao."""
    if not re.fullmatch(r"[A-Z][0-9]+", texto):
        raise ValueError("Use letra + numero, por exemplo C4.")
    if texto[0] not in LETRAS:
        raise ValueError(f"A linha vai de A a {LETRAS[-1]}.")
    col = int(texto[1:]) - 1
    if not 0 <= col < TAMANHO:
        raise ValueError(f"A coluna vai de 1 a {TAMANHO}.")
    return LETRAS.index(texto[0]), col


# ============================================================
#  POSICIONAR NAVIOS
# ============================================================
def pode_colocar(ids: Matriz, casas: list[Casa]) -> tuple[bool, str]:
    """Verifica se o navio cabe. Devolve (True, "") ou (False, motivo).
    Regra: nao pode sair do tabuleiro nem encostar em outro navio
    (olha a submatriz 3x3 em volta de cada casa)."""
    for i, j in casas:
        if not dentro(i, j):
            return False, "o navio sai do tabuleiro"
    for i, j in casas:
        for a, b in submatriz_3x3(i, j):
            if ids[a][b] != -1:
                return False, "o navio encosta em outro navio"
    return True, ""


def colocar_navio(lado: Lado, n: int, casas: list[Casa]) -> None:
    """Grava o navio n nas matrizes tabuleiro e ids."""
    for i, j in casas:
        lado["tabuleiro"][i][j] = NAVIO
        lado["ids"][i][j] = n


def posicionar_aleatorio(lado: Lado) -> None:
    """Coloca todos os navios em posicoes aleatorias validas."""
    while True:
        lado["tabuleiro"] = criar_matriz(AGUA)
        lado["ids"] = criar_matriz(-1)
        conseguiu = True
        for n in range(len(TAMANHOS)):
            colocado = False
            for _ in range(500):  # 500 tentativas por navio
                horizontal = random.choice([True, False])
                casas = casas_do_navio(
                    random.randrange(TAMANHO), random.randrange(TAMANHO), TAMANHOS[n], horizontal
                )
                if pode_colocar(lado["ids"], casas)[0]:
                    colocar_navio(lado, n, casas)
                    colocado = True
                    break
            if not colocado:
                conseguiu = False  # muito raro: recomeca do zero
                break
        if conseguiu:
            return


# ============================================================
#  TIROS
# ============================================================
def atirar(lado: Lado, i: int, j: int) -> tuple[str, int]:
    """Aplica um tiro na casa (i, j) das matrizes desse lado.
    Devolve (tipo, n): tipo e "agua", "acerto" ou "afundou"; n e o navio atingido."""
    lado["tiros"][i][j] = True
    if lado["tabuleiro"][i][j] == NAVIO:
        lado["tabuleiro"][i][j] = ACERTO
        n = lado["ids"][i][j]
        lado["vidas"][n] -= 1  # tira uma vida do VETOR vidas
        if lado["vidas"][n] == 0:
            return "afundou", n
        return "acerto", n
    if lado["tabuleiro"][i][j] == AGUA:
        lado["tabuleiro"][i][j] = ERRO
    return "agua", -1


def perdeu(vidas: list[int]) -> bool:
    """Perde quem tiver todas as posicoes do vetor de vidas zeradas."""
    return sum(vidas) == 0


def acertos_abertos(lado: Lado) -> list[Casa]:
    """Casas atingidas de navios que AINDA NAO afundaram.
    (O afundamento e anunciado, entao o atacante sabe disso.)"""
    casas = []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if lado["tabuleiro"][i][j] == ACERTO and lado["vidas"][lado["ids"][i][j]] > 0:
                casas.append((i, j))
    return casas


def estatisticas(lado_atacado: Lado) -> tuple[int, int, float]:
    """Tiros = soma das entradas de T; acertos = soma das entradas de N o T (Hadamard)."""
    T = [[int(x) for x in linha] for linha in lado_atacado["tiros"]]
    N = [[int(x != -1) for x in linha] for linha in lado_atacado["ids"]]
    tiros = soma_entradas(T)
    acertos = soma_entradas(hadamard(N, T))
    precisao = round(100 * acertos / tiros, 1) if tiros > 0 else 0.0
    return tiros, acertos, precisao
