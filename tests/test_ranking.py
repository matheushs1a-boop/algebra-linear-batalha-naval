"""Testes do ranking (arquivo ranking.json)."""

import json

from batalha_naval import ranking


def test_ranking_vazio_quando_nao_existe_arquivo():
    assert ranking.carregar_ranking() == []


def test_salvar_e_carregar():
    assert ranking.salvar_no_ranking("Ana", "dificil", 20, 60.0)
    dados = ranking.carregar_ranking()
    assert len(dados) == 1
    assert dados[0]["nome"] == "Ana" and dados[0]["rodadas"] == 20


def test_arquivo_estragado_vira_ranking_vazio():
    with open(ranking.ARQUIVO_RANKING, "w", encoding="utf-8") as f:
        f.write("isto nao e json")
    assert ranking.carregar_ranking() == []


def test_ignora_registros_invalidos():
    with open(ranking.ARQUIVO_RANKING, "w", encoding="utf-8") as f:
        json.dump([{"nome": "Ok", "dificuldade": "facil", "rodadas": 30, "precisao": 40}, {"nome": 5}], f)
    assert [r["nome"] for r in ranking.carregar_ranking()] == ["Ok"]


def test_top5_ordena_por_rodadas_e_depois_precisao():
    dados = [
        {"nome": "A", "rodadas": 30, "precisao": 50.0},
        {"nome": "B", "rodadas": 20, "precisao": 40.0},
        {"nome": "C", "rodadas": 20, "precisao": 70.0},
        {"nome": "D", "rodadas": 25, "precisao": 10.0},
        {"nome": "E", "rodadas": 40, "precisao": 99.0},
        {"nome": "F", "rodadas": 50, "precisao": 99.0},
    ]
    assert [r["nome"] for r in ranking.top5(dados)] == ["C", "B", "D", "A", "E"]


def test_ranking_exemplo_do_repositorio_e_valido():
    from pathlib import Path

    exemplo = Path(__file__).parent.parent / "dados" / "ranking_exemplo.json"
    ranking.ARQUIVO_RANKING = str(exemplo)  # o conftest restaura depois do teste
    assert len(ranking.carregar_ranking()) >= 5
