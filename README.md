# Batalha Naval com Vetores e Matrizes

Trabalho de Álgebra Linear: o jogo Batalha Naval em duas versões, uma no navegador
e outra no terminal. Nas duas, o jogo é feito de **matrizes** (os tabuleiros) e
**vetores** (navios, tiros, vidas).

| Versão | Arquivo | Tabuleiro |
|---|---|---|
| Site | `index.html` | 10×10, 5 navios |
| Terminal (Python + rich) | `batalha_naval.py` | 8×8, 4 navios |

## Site (`index.html`)

Basta abrir o `index.html` no navegador. Não precisa instalar nada.

- Jogar contra o computador nos níveis fácil, médio e difícil
- Caixa de dicas: uma conta de álgebra linear cuja resposta é a posição de um navio inimigo
- Modo exibição: computador contra computador
- Painel de álgebra linear ao vivo (P₀ + k·d, matriz de troca, produto de Hadamard)
- Tutorial ilustrado (imagens na pasta `imagens/`)

## Jogo no terminal (`batalha_naval.py`)

### Instalar e rodar

Precisa do Python 3.8 ou mais novo.

```bash
pip install rich          # ou: pip install -r requirements.txt
python batalha_naval.py   # no Linux pode ser: python3 batalha_naval.py
```

No Windows, use o **Windows Terminal** ou o PowerShell para ver as cores e os símbolos
direitinho. Para testar sem animações, troque `ANIMACAO = True` por `False` no topo do arquivo.

### O que tem

- Menu: Jogar, Dificuldade, Como jogar, Ranking e Sair
- Posicionamento manual (casa inicial + H/V, prévia e confirmação) ou aleatório
- Computador em 3 níveis: aleatório, caça e alvo, matriz de probabilidade
- Tabuleiros lado a lado com cores, placar da frota, estatísticas e painel com os últimos turnos
- Animações: spinner do computador, suspense no tiro, BOOM ou splash, navio afundado piscando,
  fogos na vitória
- Ranking (top 5) salvo em `ranking.json`

### Onde estão os vetores e as matrizes

| Conceito | Onde no código | Para que serve |
|---|---|---|
| Matrizes `tabuleiro`, `ids`, `tiros` | `criar_matriz`, `criar_lado` | Cada mar é uma matriz 8×8: o que tem na casa, qual navio está nela e se ela já levou tiro |
| Vetores `NOMES_NAVIOS`, `TAMANHOS`, `vidas` | topo do arquivo, `criar_lado`, `atirar` | Vetores paralelos: o índice `n` é o mesmo navio em todos eles. Cada acerto tira 1 de `vidas[n]` |
| Navio como vetor de posições | `casas_do_navio` | Origem + k passos na direção (0, 1) ou (1, 0) |
| Submatriz 3×3 | `submatriz_3x3`, `pode_colocar` | Um navio não pode encostar em outro: olha a vizinhança 3×3 de cada casa |
| Vizinhos (cima, baixo, esquerda, direita) | `vizinhos`, `atualizar_memoria_pc` | Nível médio: depois de um acerto, as 4 vizinhas entram num vetor-fila |
| Vetor embaralhado de alvos | `partida` (`alvos_pc`), `escolher_tiro_pc` | Nível fácil: tira casas de um vetor embaralhado |
| Matriz de probabilidade | `matriz_probabilidade`, `melhor_casa` | Nível difícil: `P[i][j]` conta quantas posições possíveis de navio passam por cada casa; atira no maior valor |
| Contagem na matriz | `contar`, `estatisticas`, `acertos_abertos` | Tiros = soma da matriz `tiros`; acertos = casas `X` |
| Busca na matriz | `casas_com_id` | Acha as casas do navio que afundou, para fazê-las piscar |
| Vetor de mensagens | `guardar_mensagem`, `painel_historico` | Guarda só as 3 últimas mensagens |
| Letras grandes | `FONTE`, `titulo_grande` | Cada letra do título é uma matriz de caracteres |
| Ranking | `carregar_ranking`, `top5` | Vetor de resultados ordenado por rodadas e depois por precisão |
