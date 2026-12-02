"""Experimento do artigo: compara as estrategias de tiro nas MESMAS frotas.

    python codigo/experimento.py

Le dados/frotas.csv (cria com semente fixa se nao existir) e grava em resultados/.
So usa a biblioteca padrao do Python.
"""

from __future__ import annotations

import csv
import random
import statistics as est
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "codigo"))

from batalha_naval.ia import (  # noqa: E402
    atualizar_memoria_pc,
    criar_memoria,
    escolher_tiro_pc,
    matriz_probabilidade,
    melhor_casa,
)
from batalha_naval.tabuleiro import (  # noqa: E402
    TAMANHOS,
    atirar,
    casas_com_id,
    casas_do_navio,
    colocar_navio,
    criar_lado,
    perdeu,
    posicionar_aleatorio,
)

SEMENTE, N = 2026, 500
DADOS, SAIDA = RAIZ / "dados" / "frotas.csv", RAIZ / "resultados"
ESTRATEGIAS = {
    "facil": "#898781",
    "medio": "#2a78d6",
    "dificil": "#eb6834",
    "dificil_vizinhanca": "#4a3aa7",
}
ROTULOS = {
    "facil": "Fácil",
    "medio": "Médio",
    "dificil": "Difícil",
    "dificil_vizinhanca": "Difícil + vizinhança",
}


def gravar(caminho: Path, linhas: list) -> None:
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(linhas)


def gerar_frotas() -> None:
    """Uma linha por navio: frota, navio, linha, coluna, horizontal (1 ou 0)."""
    random.seed(SEMENTE)
    linhas: list = [["frota", "navio", "linha", "coluna", "horizontal"]]
    for f in range(N):
        lado = criar_lado()
        posicionar_aleatorio(lado)
        for n in range(len(TAMANHOS)):
            casas = casas_com_id(lado["ids"], n)
            linhas.append([f, n, *casas[0], int(casas[0][0] == casas[1][0])])
    gravar(DADOS, linhas)


def ler_frotas() -> list:
    frotas: dict = {}
    with open(DADOS, encoding="utf-8") as arq:
        for r in csv.DictReader(arq):
            frotas.setdefault(int(r["frota"]), []).append(r)
    return list(frotas.values())


def montar(frota: list) -> dict:
    lado = criar_lado()
    for r in frota:
        n = int(r["navio"])
        colocar_navio(
            lado, n, casas_do_navio(int(r["linha"]), int(r["coluna"]), TAMANHOS[n], r["horizontal"] == "1")
        )
    return lado


def jogar(frota: list, estrategia: str) -> int:
    lado, mem, tiros = montar(frota), criar_memoria(), 0
    while not perdeu(lado["vidas"]):
        if estrategia == "dificil_vizinhanca":
            i, j = melhor_casa(matriz_probabilidade(lado, usar_vizinhanca=True), lado)
        else:
            i, j = escolher_tiro_pc(lado, mem, estrategia)
        tipo, n = atirar(lado, i, j)
        atualizar_memoria_pc(lado, mem, (i, j, tipo, n))
        tiros += 1
    return tiros


def ic95(v: list) -> float:
    return 1.96 * est.stdev(v) / len(v) ** 0.5


def svg(nome: str, largura: int, altura: int, partes: list) -> None:
    cab = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" '
        f'font-family="Arial, sans-serif" font-size="13"><rect width="100%" height="100%" fill="#fff"/>'
    )
    (SAIDA / nome).write_text(cab + "".join(partes) + "</svg>\n", encoding="utf-8")


def grafico_curvas(res: dict) -> None:
    """Porcentagem das partidas terminadas em ate x tiros."""
    x0, y0, w, h = 60, 320, 540, 280

    def px(x):
        return x0 + w * x / 64

    def py(y):
        return y0 - h * y / 100

    p = []
    for y in (0, 25, 50, 75, 100):
        p.append(f'<line x1="{x0}" x2="{x0 + w}" y1="{py(y)}" y2="{py(y)}" stroke="#e1e0d9"/>')
        p.append(f'<text x="{x0 - 8}" y="{py(y) + 4}" text-anchor="end">{y}%</text>')
    for x in range(0, 65, 8):
        p.append(f'<text x="{px(x)}" y="{y0 + 18}" text-anchor="middle">{x}</text>')
    p.append(f'<text x="{x0 + w / 2}" y="{y0 + 38}" text-anchor="middle">Tiros até afundar a frota</text>')
    tracos = ["2 3", "8 3", "", "12 3 2 3"]  # distingue tambem em preto e branco
    for k, (e, cor) in enumerate(ESTRATEGIAS.items()):
        pts = " ".join(
            f"{px(x):.1f},{py(100 * sum(t <= x for t in res[e]) / len(res[e])):.1f}" for x in range(65)
        )
        estilo = f'stroke="{cor}" stroke-width="2" stroke-dasharray="{tracos[k]}"'
        p.append(f'<polyline points="{pts}" fill="none" {estilo}/>')
        p.append(f'<line x1="{70}" x2="{100}" y1="{58 + 20 * k}" y2="{58 + 20 * k}" {estilo}/>')
        p.append(f'<text x="106" y="{62 + 20 * k}">{ROTULOS[e]}</text>')
    svg("curvas.svg", 640, 370, p)


def grafico_calor(P: list) -> None:
    maior = max(map(max, P))
    p = []
    for i in range(8):
        p.append(f'<text x="18" y="{57 + 44 * i}" text-anchor="middle">{"ABCDEFGH"[i]}</text>')
        p.append(f'<text x="{54 + 44 * i}" y="20" text-anchor="middle">{i + 1}</text>')
        for j in range(8):
            f = P[i][j] / maior
            p.append(
                f'<rect x="{33 + 44 * j}" y="{31 + 44 * i}" width="42" height="42" fill="#2a78d6" '
                f'fill-opacity="{f:.2f}"/><text x="{54 + 44 * j}" y="{57 + 44 * i}" '
                f'text-anchor="middle" fill="#111">{P[i][j]}</text>'
            )
    svg("probabilidade_inicial.svg", 395, 395, p)


def main() -> None:
    SAIDA.mkdir(exist_ok=True)
    if not DADOS.exists():
        gerar_frotas()
    frotas = ler_frotas()
    res = {}
    for e in ESTRATEGIAS:
        random.seed(SEMENTE)
        res[e] = [jogar(f, e) for f in frotas]
        print(f"{ROTULOS[e]:22} media {est.mean(res[e]):.2f}", flush=True)
    gravar(
        SAIDA / "partidas.csv",
        [["frota", *ESTRATEGIAS], *[[k, *(res[e][k] for e in res)] for k in range(len(frotas))]],
    )
    tab: list = [["estrategia", "n", "media", "ic95", "desvio", "mediana", "min", "max", "precisao_pct"]]
    for e, v in res.items():
        prec = 100 * sum(TAMANHOS) * len(v) / sum(v)
        tab.append(
            [e, len(v), f"{est.mean(v):.2f}", f"{ic95(v):.2f}", f"{est.stdev(v):.2f}"]
            + [est.median(v), min(v), max(v), f"{prec:.1f}"]
        )
    gravar(SAIDA / "resumo.csv", tab)
    pares = [("facil", "medio"), ("medio", "dificil"), ("dificil", "dificil_vizinhanca")]
    comp: list = [["antes", "depois", "diferenca_media", "ic95", "depois_melhor", "empate", "depois_pior"]]
    for a, b in pares:
        d = [x - y for x, y in zip(res[a], res[b], strict=True)]
        comp.append(
            [a, b, f"{est.mean(d):.2f}", f"{ic95(d):.2f}"]
            + [sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x < 0 for x in d)]
        )
    gravar(SAIDA / "comparacao_pareada.csv", comp)
    P = matriz_probabilidade(criar_lado())
    gravar(SAIDA / "probabilidade_inicial.csv", P)
    grafico_curvas(res)
    grafico_calor(P)
    print(f"Resultados gravados em {SAIDA}")


if __name__ == "__main__":
    main()
