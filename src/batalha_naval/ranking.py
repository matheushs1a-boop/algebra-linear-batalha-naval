"""Ranking: guarda as vitorias no arquivo ranking.json.

O ranking e um VETOR de resultados (cada resultado e um dicionario).
Menos rodadas e melhor; no empate, vence a maior precisao.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date
from typing import Any

from batalha_naval.tabuleiro import NIVEIS

Resultado = dict[str, Any]


def pasta_do_ranking() -> str:
    """Onde o ranking.json fica salvo.
    No executavel: na mesma pasta do .exe. Pelo codigo-fonte: na pasta onde o jogo foi aberto."""
    if getattr(sys, "frozen", False):  # rodando como executavel do PyInstaller
        return os.path.dirname(sys.executable)
    return os.getcwd()


ARQUIVO_RANKING = os.path.join(pasta_do_ranking(), "ranking.json")


def carregar_ranking() -> list[Resultado]:
    """Le o arquivo. Se nao existir ou estiver estragado, comeca vazio."""
    try:
        with open(ARQUIVO_RANKING, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return []
    ranking = []
    for r in dados if isinstance(dados, list) else []:
        if (
            isinstance(r, dict)
            and isinstance(r.get("nome"), str)
            and isinstance(r.get("rodadas"), int)
            and isinstance(r.get("precisao"), (int, float))
            and r.get("dificuldade") in NIVEIS
        ):
            ranking.append(r)
    return ranking


def salvar_no_ranking(nome: str, nivel: str, rodadas: int, precisao: float) -> bool:
    """Acrescenta uma vitoria no fim do vetor e grava o arquivo. Devolve True se deu certo."""
    ranking = carregar_ranking()
    ranking.append(
        {
            "nome": nome,
            "dificuldade": nivel,
            "rodadas": rodadas,
            "precisao": precisao,
            "data": date.today().isoformat(),
        }
    )
    try:
        with open(ARQUIVO_RANKING, "w", encoding="utf-8") as arquivo:
            json.dump(ranking, arquivo, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def top5(ranking: list[Resultado]) -> list[Resultado]:
    """Menos rodadas e melhor; empate: maior precisao."""
    return sorted(ranking, key=lambda r: (r["rodadas"], -r["precisao"]))[:5]
