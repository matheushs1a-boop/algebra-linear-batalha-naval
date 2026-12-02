# Vetores e matrizes no Batalha Naval

Este documento mostra **onde** e **como** cada vetor e cada matriz aparecem no código.
A ideia do trabalho é que o jogo inteiro seja feito só com essas duas estruturas:

- **Vetor**: uma lista de valores, acessada por um índice (`vidas[2]`).
- **Matriz**: uma lista de listas, ou seja, um vetor de vetores, acessada por linha e coluna (`tabuleiro[2][3]`).

A biblioteca `rich` só desenha na tela. Toda a regra do jogo está nas matrizes e nos vetores.

---

## 1. O tabuleiro é uma matriz 8×8

`codigo/batalha_naval/tabuleiro.py`

```python
def criar_matriz(valor):
    """Cria uma MATRIZ TAMANHO x TAMANHO preenchida com 'valor'."""
    matriz = []
    for _i in range(TAMANHO):
        linha = []  # cada linha e um VETOR
        for _j in range(TAMANHO):
            linha.append(valor)
        matriz.append(linha)
    return matriz
```

A casa `C4` é a linha 2 e a coluna 3 (o índice começa em 0):

```
           coluna j →
           0   1   2   3   4   5   6   7
         ┌───┬───┬───┬───┬───┬───┬───┬───┐
linha  0 │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │  A
  i    1 │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │  B
  ↓    2 │ ~ │ ~ │ ~ │ X │ ~ │ ~ │ ~ │ ~ │  C   ← tabuleiro[2][3]  (casa C4)
       3 │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │ ~ │  D
         └───┴───┴───┴───┴───┴───┴───┴───┘
```

A conversão entre o texto que o jogador digita e os índices é feita por `ler_casa("C4") → (2, 3)`
e por `nome_casa(2, 3) → "C4"`.

## 2. Cada mar tem 3 matrizes e 1 vetor

```python
def criar_lado():
    return {
        "tabuleiro": criar_matriz(AGUA),  # o que tem em cada casa: ~  N  X  o
        "ids": criar_matriz(-1),          # QUAL navio está em cada casa (-1 = nenhum)
        "tiros": criar_matriz(False),     # essa casa já levou tiro?
        "vidas": TAMANHOS.copy(),         # vetor: casas inteiras de cada navio
    }
```

As três matrizes são "camadas" sobre a mesma posição `(i, j)`:

```
   tabuleiro            ids                 tiros
 ~ ~ ~ ~ ~ ~        -1 -1 -1 -1 -1       F F F F F
 ~ N N N N ~        -1  0  0  0  0       F F T F F
 ~ ~ ~ ~ ~ ~   +    -1 -1 -1 -1 -1   +   F F F F F
 ~ ~ ~ ~ o ~        -1 -1 -1 -1 -1       F F F F T
```

O jogo usa uma matriz para cada pergunta: "tem navio aqui?" (`tabuleiro`), "de qual navio
é esta casa?" (`ids`) e "já atirei aqui?" (`tiros`).

## 3. Vetores paralelos dos navios

```python
NOMES_NAVIOS = ["Porta-avioes", "Encouracado", "Submarino", "Destroyer"]
TAMANHOS = [4, 3, 3, 2]
```

O índice `n` representa o mesmo navio nos dois vetores, e também no vetor `vidas` e na matriz `ids`:

```
 índice n       0              1             2           3
 NOMES      Porta-avioes   Encouracado   Submarino   Destroyer
 TAMANHOS        4              3            3           2
 vidas           4              1            3           0     ← 0 = afundou
```

## 4. Um navio é um vetor de posições

Um navio começa numa casa e anda `k` passos numa direção. Horizontal é a direção `(0, 1)` e
vertical é `(1, 0)`. Cada casa do navio é **origem + k · direção**:

```python
def casas_do_navio(linha, col, tamanho, horizontal):
    d = E2 if horizontal else matriz_vetor(R, E2)  # R·(0, 1) = (1, 0)
    return [(linha + k * d[0], col + k * d[1]) for k in range(tamanho)]
```

```
casas_do_navio(1, 1, 4, True)  →  [(1,1), (1,2), (1,3), (1,4)]

    0 1 2 3 4 5
 0  ~ ~ ~ ~ ~ ~
 1  ~ ■ ■ ■ ■ ~      origem (1,1), direção (0,1), k = 0, 1, 2, 3
 2  ~ ~ ~ ~ ~ ~
```

## 5. Submatriz 3×3: navios não podem encostar

`pode_colocar` olha a submatriz 3×3 em volta de cada casa do navio novo. Se alguma dessas
casas da matriz `ids` já tiver outro navio, a posição é recusada (até na diagonal):

```
 submatriz_3x3(2, 2)

    0 1 2 3 4
 0  . . . . .
 1  . # # # .
 2  . # ■ # .      as 9 casas em volta de (2, 2), incluindo ela mesma
 3  . # # # .
 4  . . . . .
```

Na borda, a submatriz é cortada para não sair da matriz (`dentro(i, j)`).

## 6. Atirar muda as matrizes e o vetor `vidas`

```python
def atirar(lado, i, j):
    lado["tiros"][i][j] = True
    if lado["tabuleiro"][i][j] == NAVIO:
        lado["tabuleiro"][i][j] = ACERTO
        n = lado["ids"][i][j]          # a matriz ids diz QUAL navio foi atingido
        lado["vidas"][n] -= 1          # tira uma vida do vetor
        if lado["vidas"][n] == 0:
            return "afundou", n
        return "acerto", n
    ...
```

Para saber se alguém perdeu, basta somar o vetor de vidas: `perdeu(vidas) = sum(vidas) == 0`.

## 7. Estatísticas: contar valores numa matriz

```python
tiros   = soma_entradas(T)               # T: 1 onde já houve tiro
acertos = soma_entradas(hadamard(N, T))  # N: 1 onde há navio
precisao = 100 * acertos / tiros
```

## 8. A inteligência do computador

`codigo/batalha_naval/ia.py`

### Fácil: vetor embaralhado

Todas as 64 casas vão para um vetor, que é embaralhado. A cada turno, o computador tira a última:

```python
alvos = [(i, j) for i in range(TAMANHO) for j in range(TAMANHO)]
random.shuffle(alvos)
```

### Médio: caça e alvo com um vetor-fila

Depois de um acerto em `(i, j)`, as 4 vizinhas entram numa fila. Elas são `(i, j)` somado a
cada um dos vetores `(-1, 0)`, `(1, 0)`, `(0, -1)` e `(0, 1)`:

```
        (i-1, j)
           ↑
(i, j-1) ← X → (i, j+1)
           ↓
        (i+1, j)
```

Quando o navio afunda, a fila é refeita só com os acertos que ainda não afundaram.

### Difícil: matriz de probabilidade

Para cada navio que ainda não afundou, o computador testa **todas** as posições possíveis no
tabuleiro: cada casa inicial e cada direção. Uma posição é impossível se passar por água já
atingida ou por um navio já afundado. Cada posição possível soma 1 em todas as casas que ela cobre:

```
P[i][j] = número de posições possíveis de navio que passam pela casa (i, j)
```

No código, isso é um produto de matriz por vetor (`algebra.py`). Cada linha da matriz de
incidência `A` é uma posição do navio, e cada coluna é uma das 64 casas. Com `m` = casas
impossíveis e `h` = acertos abertos, `A·m` acha as posições proibidas, `A·h` conta os acertos
cobertos e `Aᵀ·w` soma os pesos `w` em cada casa. No fim, `∘ (J − T)` zera as casas já atingidas.

Exemplo com o mar vazio (só o Destroyer, de 2 casas, num tabuleiro reduzido 4×4):

```
 2 3 3 2
 3 4 4 3      o meio tem valores maiores, porque mais navios cabem passando por ali
 3 4 4 3
 2 3 3 2
```

O computador atira na casa com o **maior** valor (`melhor_casa`). Se ele já acertou um navio que
ainda não afundou, só contam as posições que passam por esse acerto, com peso 10. É assim que ele
"persegue" o navio.

O computador nunca olha o seu tabuleiro: ele usa só a matriz `tiros`, o que aconteceu em cada
tiro e o anúncio de quais navios afundaram.

## 9. Outros vetores

| Vetor | Onde | Para que serve |
|---|---|---|
| `historico` | `interface.guardar_mensagem` | As 3 últimas mensagens. Entra uma no fim e sai a mais antiga |
| `fila` | `ia.atualizar_memoria_pc` | Casas vizinhas que o nível médio ainda vai testar |
| ranking | `ranking.carregar_ranking`, `top5` | Vetor de resultados, ordenado por rodadas e depois por precisão |
| `quadros` | `interface.quadros_resultado` | Quadros da animação do tiro, cada um com seu tempo |

## 10. Até o título é uma matriz

Cada letra grande do menu é uma matriz de 5 linhas de caracteres:

```python
"A": [" ██ ",
      "█  █",
      "████",
      "█  █",
      "█  █"],
```

`titulo_grande("NAVAL")` junta a linha 0 de todas as letras, depois a linha 1, e assim por diante.
Isso é o mesmo que colocar as matrizes das letras lado a lado.
