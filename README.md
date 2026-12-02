<div align="center">

<img src="assets/icon.png" width="96" alt="Ícone do Batalha Naval">

# Batalha Naval com Vetores e Matrizes

**Jogo de Batalha Naval no terminal, feito em Python, em que o tabuleiro, os navios e a
inteligência do computador são construídos só com vetores e matrizes.**

[![CI](https://github.com/matheushs1a-boop/batalha-naval-algebra-linear/actions/workflows/ci.yml/badge.svg)](https://github.com/matheushs1a-boop/batalha-naval-algebra-linear/actions/workflows/ci.yml)
[![Versão](https://img.shields.io/github/v/release/matheushs1a-boop/batalha-naval-algebra-linear?label=vers%C3%A3o)](https://github.com/matheushs1a-boop/batalha-naval-algebra-linear/releases/latest)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](LICENSE)

<img src="assets/demo.gif" alt="Demonstração de uma partida no terminal" width="720">

[![Baixar o jogo](https://img.shields.io/badge/%E2%AC%87%20Baixar%20o%20jogo-Windows%20%7C%20Linux-FF6A00?style=for-the-badge)](https://github.com/matheushs1a-boop/batalha-naval-algebra-linear/releases/latest)

</div>

---

## Sobre o projeto

Este é um trabalho da disciplina de **Álgebra Linear** do curso de Engenharia de Software da
**UniCatólica do Rio Grande do Norte** (semestre 2026.2).

O objetivo é mostrar, num jogo que todo mundo conhece, como **vetores** e **matrizes** resolvem
problemas reais de programação:

- cada mar é uma **matriz 8×8**;
- cada navio é um **vetor de posições**: origem + k · direção;
- as vidas da frota são um **vetor**, e quem zera a soma dele perde;
- no nível difícil, o computador monta uma **matriz de probabilidade** para decidir onde atirar.

A biblioteca [rich](https://github.com/Textualize/rich) é usada só para desenhar a tela.
Toda a regra do jogo fica nas listas e nas listas de listas do Python, sem classes nem
bibliotecas que escondam os conceitos.

O repositório também tem uma versão do jogo para o navegador, em [`site/`](site/).

## Baixar e jogar

1. Abra a [página da última versão](https://github.com/matheushs1a-boop/batalha-naval-algebra-linear/releases/latest).
2. Baixe o arquivo do seu sistema:
   - **Windows:** `batalha-naval-windows.exe`. Dê dois cliques ou rode no terminal.
   - **Linux:** `batalha-naval-linux`. No terminal, rode `chmod +x batalha-naval-linux` e depois `./batalha-naval-linux`.
3. Não precisa instalar o Python.

> No Windows, o SmartScreen pode avisar que o programa é de um "editor desconhecido", porque o
> executável não tem assinatura digital. Clique em **Mais informações → Executar assim mesmo**.

## Como jogar

Posicione seus 4 navios (à mão ou sorteados) e troque tiros com o computador. Na sua vez,
digite uma casa como `C4`. Quem afundar a frota inteira primeiro vence.

| Símbolo | Significado |
|---|---|
| `~` | água |
| `■` | seu navio |
| `X` | acerto |
| `•` | tiro na água |
| `#` | navio afundado |

As regras completas, os níveis e o ranking estão em **[docs/como-jogar.md](docs/como-jogar.md)**.

## Funcionalidades

| | |
|---|---|
| **Menu** com título em letras grandes (cada letra é uma matriz) | ![Menu](assets/screenshots/menu.svg) |
| **Posicionamento manual** com prévia e confirmação, ou aleatório | ![Posicionar a frota](assets/screenshots/posicionar.svg) |
| **Dois mares lado a lado**, placar da frota, estatísticas e os últimos turnos | ![Partida em andamento](assets/screenshots/partida.svg) |
| **Animações**: suspense no tiro, BOOM ou splash, navio afundado piscando | ![Navio afundado](assets/screenshots/afundou.svg) |
| **Tela de vitória** com o mar inimigo revelado e ranking (top 5) | ![Vitória](assets/screenshots/vitoria.svg) |

Também tem:
- **3 níveis**: Fácil (ao acaso), Médio (caça e alvo) e Difícil (matriz de probabilidade);
- **entradas validadas**, com avisos que não apagam a tela;
- **`Ctrl+C`** fecha o jogo sem mostrar erro.

## Vetores e matrizes no projeto

| Conceito | Onde | Uso no jogo |
|---|---|---|
| Matriz 8×8 | `criar_matriz`, `criar_lado` | Cada mar tem 3 matrizes: `tabuleiro`, `ids` e `tiros` |
| Vetores paralelos | `NOMES_NAVIOS`, `TAMANHOS`, `vidas` | O índice `n` é o mesmo navio em todos |
| Vetor de posições | `casas_do_navio` | Navio = origem + k · (0, 1) ou (1, 0) |
| Submatriz 3×3 | `submatriz_3x3`, `pode_colocar` | Impede navios encostados |
| Vizinhança | `vizinhos` | Nível médio: testa as 4 vizinhas de um acerto |
| Matriz de probabilidade | `matriz_probabilidade` | Nível difícil: atira onde cabem mais navios |
| Contagem em matriz | `contar`, `estatisticas` | Tiros, acertos e precisão |

A explicação completa, com trechos do código e desenhos, está em
**[docs/vetores-e-matrizes.md](docs/vetores-e-matrizes.md)**.

## Rodar pelo código-fonte

É preciso ter o Python 3.10 ou mais novo.

```bash
git clone https://github.com/matheushs1a-boop/batalha-naval-algebra-linear.git
cd batalha-naval-algebra-linear
pip install -e .          # instala o jogo e a biblioteca rich
batalha-naval             # ou: python -m batalha_naval
```

Sem instalar o pacote:

```bash
pip install -r requirements.txt
cd src
python -m batalha_naval
```

### Testes e padrão do código

```bash
pip install -r requirements-dev.txt
pytest          # testes
ruff check .    # padrão do código
```

### Gerar o executável

```bash
pip install -r requirements-dev.txt
pyinstaller batalha_naval.spec
```

O executável aparece em `dist/`. Cada sistema gera o seu: o `.exe` precisa ser gerado no Windows.

Para publicar uma versão, atualize o [CHANGELOG.md](CHANGELOG.md) e crie uma tag. O GitHub Actions
gera os executáveis de Windows e Linux e publica a Release sozinho:

```bash
git tag v1.0.1
git push origin v1.0.1
```

## Estrutura de pastas

```
batalha-naval-algebra-linear/
├── src/batalha_naval/       código do jogo
│   ├── tabuleiro.py         matrizes, vetores, posicionar navios e tiros
│   ├── ia.py                computador: fácil, médio e difícil
│   ├── interface.py         tela (rich), animações e entradas
│   ├── ranking.py           ranking.json
│   └── main.py              menu e fluxo da partida
├── tests/                   testes com pytest
├── docs/                    vetores e matrizes, como jogar, arquitetura
├── assets/                  screenshots, demo.gif e ícone
├── data/                    ranking de exemplo
├── tools/gerar_midia.py     gera as imagens a partir das telas reais
├── site/                    versão do jogo para o navegador
├── .github/workflows/       CI e Release
├── batalha_naval.spec       configuração do PyInstaller
└── pyproject.toml           dados do projeto, ruff e pytest
```

A arquitetura e os diagramas estão em [docs/arquitetura.md](docs/arquitetura.md).

## Tecnologias

- **Python 3.10+**
- **[rich](https://github.com/Textualize/rich)**: cores, tabelas e animações no terminal
- **pytest**: testes
- **ruff**: padrão do código
- **PyInstaller**: executável de arquivo único
- **GitHub Actions**: CI e publicação das Releases

## Autores

- **Matheus Honório Silva**, Engenharia de Software, UniCatólica do Rio Grande do Norte
- **[Andre-Ember](https://github.com/Andre-Ember)**

Quer contribuir? Leia o [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
