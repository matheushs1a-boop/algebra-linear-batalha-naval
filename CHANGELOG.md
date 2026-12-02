# Changelog

As mudanças de cada versão ficam aqui. O formato segue o
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e as versões seguem o
[Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado
- Módulo `algebra.py` e matriz de probabilidade calculada por matrizes de incidência.
- Experimento reproduzível com 500 frotas (`codigo/experimento.py`).
- Jogo publicado no GitHub Pages e ambiente para o GitHub Codespaces.

### Alterado
- Pastas `src/` e `data/` agora são `codigo/` e `dados/`.

## [1.0.0] - 2026-12-01

### Adicionado
- Jogo de Batalha Naval no terminal, num tabuleiro 8×8, contra o computador.
- Menu com Jogar, Dificuldade, Como jogar, Ranking e Sair.
- Posicionamento da frota manual (com prévia e confirmação) ou aleatório.
- Três níveis: Fácil (ao acaso), Médio (caça e alvo) e Difícil (matriz de probabilidade).
- Tela com os dois mares lado a lado, placar da frota, estatísticas e os últimos turnos.
- Animações: computador mirando, suspense no tiro, BOOM, splash, navio afundado piscando e fogos na vitória.
- Ranking com as 5 melhores vitórias, salvo em `ranking.json`.
- Executáveis de arquivo único para Windows e Linux.
- Documentação sobre vetores e matrizes, regras e arquitetura.
- Versão do jogo para o navegador, na pasta `site/`.

[Não lançado]: https://github.com/matheushs1a-boop/algebra-linear-batalha-naval/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/matheushs1a-boop/algebra-linear-batalha-naval/releases/tag/v1.0.0
