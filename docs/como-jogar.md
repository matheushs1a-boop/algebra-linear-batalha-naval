# Como jogar

## Objetivo

Afundar os 4 navios do computador antes que ele afunde os seus. O tabuleiro tem 8×8 casas:
as linhas vão de **A** a **H** e as colunas de **1** a **8**.

| Navio | Tamanho |
|---|---|
| Porta-aviões | 4 casas |
| Encouraçado | 3 casas |
| Submarino | 3 casas |
| Destroyer | 2 casas |

## Menu

| Opção | O que faz |
|---|---|
| 1 Jogar | Começa uma partida |
| 2 Dificuldade | Fácil, Médio ou Difícil (o padrão é Médio) |
| 3 Como jogar | Mostra as regras dentro do jogo |
| 4 Ranking | As 5 melhores vitórias |
| 5 Sair | Fecha o jogo |

## Posicionar a frota

- **M (manual):** para cada navio, digite a casa inicial (ex.: `B3`) e a direção:
  `H` vai para a direita e `V` vai para baixo. O jogo mostra uma prévia e pede confirmação (`S`/`N`).
- **A (aleatório):** o jogo sorteia as posições. Se não gostar, digite `N` para sortear de novo.

Os navios não podem sair do tabuleiro nem encostar em outro navio, nem na diagonal.

## Jogada

Na sua vez, digite a casa do tiro, por exemplo `C4`. Depois o computador responde com o tiro dele.

O jogo avisa sem apagar a tela quando a entrada é inválida: letra fora de A–H, número fora de 1–8,
formato errado ou casa repetida.

## Símbolos

| Símbolo | Significado |
|---|---|
| `~` azul | Água (ou casa ainda desconhecida no mar inimigo) |
| `■` verde | Seu navio |
| `X` vermelho | Acerto |
| `•` cinza | Tiro na água |
| `#` branco no vermelho | Navio afundado |

Abaixo de cada mar aparece o placar da frota: cada navio com as casas inteiras (`■`), as atingidas
(`x`) e, quando afunda, riscado.

## Níveis

| Nível | Como o computador atira |
|---|---|
| Fácil | Ao acaso: tira casas de um vetor embaralhado |
| Médio | Caça e alvo: depois de acertar, testa as 4 vizinhas até afundar o navio |
| Difícil | Matriz de probabilidade: atira onde cabem mais posições de navio |

Na média, o computador precisa de uns 60 tiros no Fácil, 45 no Médio e 30 no Difícil para afundar
a frota inteira.

## Fim de jogo e ranking

No fim aparece a tela de **VITÓRIA** ou **DERROTA**, com o mar inimigo revelado e as estatísticas.
Se você vencer, o jogo pede seu nome e salva o resultado em `ranking.json`:

- no executável, o arquivo fica na mesma pasta do executável;
- pelo código-fonte, fica na pasta de onde o jogo foi aberto.

O ranking mostra as 5 melhores vitórias: **menos rodadas** vence; no empate, vence a **maior precisão**.

## Dicas

- `Ctrl+C` fecha o jogo a qualquer momento, sem erro.
- Para jogar sem animações, mude `ANIMACAO = True` para `False` em `codigo/batalha_naval/interface.py`.
  `VELOCIDADE = 2.0` deixa as animações duas vezes mais rápidas.
