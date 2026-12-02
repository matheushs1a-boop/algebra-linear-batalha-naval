"""Configuracao comum dos testes: sem animacao, tela em memoria e ranking num arquivo temporario."""

import io
import random

import pytest
from rich.console import Console

from batalha_naval import interface, main, ranking


@pytest.fixture(autouse=True)
def ambiente_de_teste(tmp_path, monkeypatch):
    random.seed(1234)  # sorteios repetiveis
    monkeypatch.setattr(interface, "ANIMACAO", False)
    saida = io.StringIO()
    console = Console(file=saida, width=80, force_terminal=False, highlight=False)
    monkeypatch.setattr(interface, "console", console)
    monkeypatch.setattr(main, "console", console)
    monkeypatch.setattr(ranking, "ARQUIVO_RANKING", str(tmp_path / "ranking.json"))
    return saida
