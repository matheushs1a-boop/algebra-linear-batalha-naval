# Arquitetura

O jogo é um pacote Python (`codigo/batalha_naval/`) dividido em 6 módulos. A regra principal:
**só o `tabuleiro` muda as matrizes**. A `interface` só lê as matrizes para desenhar.

```mermaid
flowchart TD
    M["main.py<br/>menu, partida e turnos"]
    T["tabuleiro.py<br/>matrizes, vetores, posicionar e atirar"]
    IA["ia.py<br/>computador: fácil, médio, difícil"]
    ALG["algebra.py<br/>produtos e matriz de incidência"]
    I["interface.py<br/>tela com rich, animações e entradas"]
    R["ranking.py<br/>ranking.json"]
    RICH[("biblioteca rich")]
    JSON[("ranking.json")]

    M --> T
    M --> IA
    M --> I
    M --> R
    IA --> T
    IA --> ALG
    T --> ALG
    I --> T
    I --> R
    I --> RICH
    R --> T
    R --> JSON
```

## Módulos

| Módulo | Responsabilidade | Principais funções |
|---|---|---|
| `tabuleiro.py` | Guarda e muda as matrizes e vetores. Não desenha nada | `criar_matriz`, `criar_lado`, `casas_do_navio`, `pode_colocar`, `posicionar_aleatorio`, `atirar`, `perdeu`, `estatisticas`, `ler_casa` |
| `ia.py` | Escolhe o tiro do computador | `criar_memoria`, `escolher_tiro_pc`, `matriz_probabilidade`, `melhor_casa`, `atualizar_memoria_pc` |
| `algebra.py` | Operações de matrizes e vetores, sem numpy | `matriz_vetor`, `transposta`, `hadamard`, `incidencia` |
| `interface.py` | Desenha as telas, faz as animações e lê o teclado | `tela_jogo`, `tabela_mar`, `efeito_resultado`, `piscar_navio`, `ler_comando`, `posicionar_jogador`, `painel_menu`, `tela_final` |
| `ranking.py` | Lê e grava o `ranking.json` | `carregar_ranking`, `salvar_no_ranking`, `top5` |
| `main.py` | Junta tudo: menu, partida e turnos | `main`, `partida`, `executar_tiro`, `turno_computador`, `fim_de_jogo` |

## Uma rodada, passo a passo

```mermaid
sequenceDiagram
    actor J as Jogador
    participant M as main
    participant I as interface
    participant T as tabuleiro
    participant IA as ia

    M->>I: desenhar(estado)
    I->>T: lê as matrizes
    J->>I: digita "C4"
    I->>T: ler_casa("C4") → (2, 3)
    M->>T: atirar(mar do pc, 2, 3)
    T-->>M: "acerto", navio n
    M->>I: efeito_resultado (BOOM)
    M->>IA: escolher_tiro_pc(seu mar)
    IA->>T: matriz_probabilidade / fila / vetor de alvos
    IA-->>M: casa escolhida
    M->>T: atirar(seu mar, i, j)
    M->>IA: atualizar_memoria_pc(resultado)
    M->>T: perdeu(vidas)?
```

## O estado de uma partida

Tudo o que uma partida precisa fica num dicionário criado por `main.criar_estado`:

```python
estado = {
    "jogador": {tabuleiro, ids, tiros, vidas},   # seu mar
    "pc":      {tabuleiro, ids, tiros, vidas},   # mar do computador
    "nivel": "medio",
    "rodada": 1,
    "historico": [],                             # vetor das 3 últimas mensagens
    "mem_pc": {"alvos": [...], "fila": [...]},   # memória do computador
}
```

## Testes

Os testes em `tests/` usam só as funções de lógica. A partida completa é testada trocando o
`input()` por respostas prontas, com as animações desligadas (`interface.ANIMACAO = False`) e a
tela escrita na memória.

| Arquivo | O que testa |
|---|---|
| `test_tabuleiro.py` | Matrizes, posicionar navios, tiros, afundar, entradas |
| `test_ia.py` | Os 3 níveis terminam sem repetir casa, a fila do médio e a matriz de probabilidade |
| `test_algebra.py` | Operações e igualdade entre o modelo matricial e a contagem direta |
| `test_ranking.py` | Salvar, carregar, arquivo estragado, ordenação do top 5 |
| `test_partida.py` | Partida inteira em cada nível, com entradas erradas, e o tamanho da tela |

## Executável

O `batalha_naval.spec` diz ao PyInstaller para empacotar `codigo/batalha_naval/__main__.py` com o
Python e a `rich` num arquivo só, com o ícone `assets/icon.ico`. O workflow
`.github/workflows/release.yml` faz isso no Windows e no Linux quando uma tag `v*` é criada.
