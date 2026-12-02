# ============================================================
#  BATALHA NAVAL - Jogador x Computador
#  Trabalho de VETORES (listas) e MATRIZES (listas de listas).
#
#  O "cerebro" do jogo sao matrizes e vetores:
#    - matriz tabuleiro : o que existe em cada casa (agua, navio, acerto, erro)
#    - matriz ids       : QUAL navio esta em cada casa (-1 = nenhum)
#    - matriz tiros     : onde esse mar ja levou tiro (True / False)
#    - vetor vidas      : quantas casas inteiras cada navio ainda tem
#  A biblioteca rich so DESENHA na tela (pip install rich).
# ============================================================

import json
import os
import random
import re
import sys
import time
from datetime import date

try:
    from rich.box import Box
    from rich.console import Console, Group
    from rich.live import Live
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    from rich.text import Text
except ImportError:
    print("Este jogo precisa da biblioteca rich. Instale com:  pip install rich")
    sys.exit(1)


# ============================================================
#  CONFIGURACOES
# ============================================================
TAMANHO = 8                      # tabuleiro 8x8
LETRAS = "ABCDEFGH"              # vetor com o nome das linhas

# VETORES paralelos: o indice n de um corresponde ao indice n do outro
NOMES_NAVIOS = ["Porta-avioes", "Encouracado", "Submarino", "Destroyer"]
TAMANHOS     = [4, 3, 3, 2]

# Simbolos guardados DENTRO da matriz tabuleiro
AGUA   = "~"
NAVIO  = "N"
ACERTO = "X"
ERRO   = "o"

# Niveis de dificuldade (chave -> nome mostrado na tela)
NIVEIS = {"facil": "Facil", "medio": "Medio", "dificil": "Dificil"}

# ---------------- ANIMACOES ----------------
ANIMACAO   = True   # False desliga todas as pausas e efeitos (bom para testar)
VELOCIDADE = 1.0    # 2.0 = duas vezes mais rapido; 0.5 = duas vezes mais devagar

# ---------------- CORES (estilos da rich) ----------------
COR_AGUA     = "blue"
COR_NAVIO    = "green"
COR_ACERTO   = "bold red"
COR_ERRO     = "grey50"
COR_AFUNDADO = "bold white on red"
COR_PISCA    = "bold black on yellow"
COR_PREVIA   = "bold black on yellow"
COR_COORD    = "bold yellow"
COR_MOLDURA  = "cyan"

# Arquivo do ranking fica na mesma pasta deste .py
ARQUIVO_RANKING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ranking.json")

# Moldura das tabelas sem linhas entre as colunas (so bordas de fora).
# Usa so caracteres que existem tambem no terminal antigo do Windows.
CAIXA = Box(
    "┌──┐\n"
    "│  │\n"
    "├──┤\n"
    "│  │\n"
    "├──┤\n"
    "├──┤\n"
    "│  │\n"
    "└──┘\n"
)

# Letras grandes do titulo: cada letra e uma MATRIZ de 5 linhas
FONTE = {
    "A": [" ██ ", "█  █", "████", "█  █", "█  █"],
    "B": ["███ ", "█  █", "███ ", "█  █", "███ "],
    "D": ["███ ", "█  █", "█  █", "█  █", "███ "],
    "E": ["████", "█   ", "███ ", "█   ", "████"],
    "H": ["█  █", "█  █", "████", "█  █", "█  █"],
    "I": ["███", " █ ", " █ ", " █ ", "███"],
    "L": ["█   ", "█   ", "█   ", "█   ", "████"],
    "N": ["█  █", "██ █", "█ ██", "█  █", "█  █"],
    "O": [" ██ ", "█  █", "█  █", "█  █", " ██ "],
    "R": ["███ ", "█  █", "███ ", "█ █ ", "█  █"],
    "T": ["█████", "  █  ", "  █  ", "  █  ", "  █  "],
    "V": ["█   █", "█   █", "█   █", " █ █ ", "  █  "],
}

console = Console(highlight=False)


# ============================================================
#  MATRIZES E VETORES BASICOS
# ============================================================
def criar_matriz(valor):
    """Cria uma MATRIZ TAMANHO x TAMANHO preenchida com 'valor'."""
    matriz = []
    for i in range(TAMANHO):
        linha = []                       # cada linha e um VETOR
        for j in range(TAMANHO):
            linha.append(valor)
        matriz.append(linha)
    return matriz


def criar_lado():
    """Um 'lado' do jogo = 3 matrizes + 1 vetor, guardados juntos num dicionario."""
    return {
        "tabuleiro": criar_matriz(AGUA),    # matriz de simbolos
        "ids": criar_matriz(-1),            # matriz: qual navio esta em cada casa
        "tiros": criar_matriz(False),       # matriz: casas que ESTE mar ja recebeu tiro
        "vidas": TAMANHOS.copy(),           # vetor de vidas (copia dos tamanhos)
    }


def dentro(i, j):
    """A posicao (i, j) esta dentro da matriz?"""
    return 0 <= i < TAMANHO and 0 <= j < TAMANHO


def contar(matriz, valor):
    """Conta quantas casas da matriz tem esse valor (percorre linhas e colunas)."""
    total = 0
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if matriz[i][j] == valor:
                total += 1
    return total


def casas_do_navio(linha, col, tamanho, horizontal):
    """VETOR com as posicoes de um navio. Cada casa e a origem + k passos
    na direcao (0, 1) se horizontal, ou (1, 0) se vertical."""
    casas = []
    for k in range(tamanho):
        if horizontal:
            casas.append((linha, col + k))
        else:
            casas.append((linha + k, col))
    return casas


def submatriz_3x3(linha, col):
    """VETOR com as posicoes da submatriz 3x3 em volta de (linha, col),
    cortando o que sair do tabuleiro."""
    casas = []
    for i in range(linha - 1, linha + 2):
        for j in range(col - 1, col + 2):
            if dentro(i, j):
                casas.append((i, j))
    return casas


def vizinhos(linha, col):
    """As 4 casas vizinhas: cima, baixo, esquerda, direita."""
    casas = []
    for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        if dentro(linha + di, col + dj):
            casas.append((linha + di, col + dj))
    return casas


def casas_com_id(ids, n):
    """Procura o numero n dentro da matriz ids e devolve um VETOR com as posicoes."""
    casas = []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if ids[i][j] == n:
                casas.append((i, j))
    return casas


# ============================================================
#  POSICIONAR NAVIOS
# ============================================================
def pode_colocar(ids, casas):
    """Verifica se o navio cabe. Devolve (True, "") ou (False, motivo).
    Regra: nao pode sair do tabuleiro nem encostar em outro navio
    (olha a submatriz 3x3 em volta de cada casa)."""
    for (i, j) in casas:
        if not dentro(i, j):
            return False, "o navio sai do tabuleiro"
    for (i, j) in casas:
        for (a, b) in submatriz_3x3(i, j):
            if ids[a][b] != -1:
                return False, "o navio encosta em outro navio"
    return True, ""


def colocar_navio(lado, n, casas):
    """Grava o navio n nas matrizes tabuleiro e ids."""
    for (i, j) in casas:
        lado["tabuleiro"][i][j] = NAVIO
        lado["ids"][i][j] = n


def posicionar_aleatorio(lado):
    """Coloca todos os navios em posicoes aleatorias validas."""
    while True:
        lado["tabuleiro"] = criar_matriz(AGUA)
        lado["ids"] = criar_matriz(-1)
        conseguiu = True
        for n in range(len(TAMANHOS)):
            colocado = False
            for _ in range(500):                         # 500 tentativas por navio
                horizontal = random.choice([True, False])
                casas = casas_do_navio(random.randrange(TAMANHO), random.randrange(TAMANHO),
                                       TAMANHOS[n], horizontal)
                if pode_colocar(lado["ids"], casas)[0]:
                    colocar_navio(lado, n, casas)
                    colocado = True
                    break
            if not colocado:
                conseguiu = False                        # muito raro: recomeca do zero
                break
        if conseguiu:
            return


# ============================================================
#  TIROS
# ============================================================
def atirar(lado, i, j):
    """Aplica um tiro na casa (i, j) das matrizes desse lado.
    Devolve (tipo, n): tipo e "agua", "acerto" ou "afundou"; n e o navio atingido."""
    lado["tiros"][i][j] = True
    if lado["tabuleiro"][i][j] == NAVIO:
        lado["tabuleiro"][i][j] = ACERTO
        n = lado["ids"][i][j]
        lado["vidas"][n] -= 1                    # tira uma vida do VETOR vidas
        if lado["vidas"][n] == 0:
            return "afundou", n
        return "acerto", n
    if lado["tabuleiro"][i][j] == AGUA:
        lado["tabuleiro"][i][j] = ERRO
    return "agua", -1


def perdeu(vidas):
    """Perde quem tiver todas as posicoes do vetor de vidas zeradas."""
    return sum(vidas) == 0


def acertos_abertos(lado):
    """Casas atingidas de navios que AINDA NAO afundaram.
    (O afundamento e anunciado, entao o atacante sabe disso.)"""
    casas = []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if lado["tabuleiro"][i][j] == ACERTO and lado["vidas"][lado["ids"][i][j]] > 0:
                casas.append((i, j))
    return casas


def estatisticas(lado_atacado):
    """Tiros = soma da matriz tiros; acertos = casas X na matriz tabuleiro."""
    tiros = contar(lado_atacado["tiros"], True)
    acertos = contar(lado_atacado["tabuleiro"], ACERTO)
    precisao = round(100 * acertos / tiros, 1) if tiros > 0 else 0.0
    return tiros, acertos, precisao


# ============================================================
#  INTELIGENCIA DO COMPUTADOR
# ============================================================
def matriz_probabilidade(lado):
    """Nivel dificil: MATRIZ P em que P[i][j] = quantas posicoes possiveis
    dos navios que restam passam pela casa (i, j).
    O computador so usa o que ele ja sabe: os proprios tiros e quais navios afundaram."""
    P = criar_matriz(0)
    abertos = acertos_abertos(lado)
    for n in range(len(TAMANHOS)):
        if lado["vidas"][n] == 0:
            continue                                   # navio ja afundado nao conta
        for i in range(TAMANHO):
            for j in range(TAMANHO):
                for horizontal in (True, False):
                    casas = casas_do_navio(i, j, TAMANHOS[n], horizontal)
                    possivel = True
                    cobre = 0                          # quantos acertos abertos ele cobre
                    for (a, b) in casas:
                        if not dentro(a, b):
                            possivel = False
                            break
                        if lado["tiros"][a][b]:
                            if lado["tabuleiro"][a][b] == ACERTO and lado["vidas"][lado["ids"][a][b]] > 0:
                                cobre += 1             # passa por um acerto aberto: otimo
                            else:
                                possivel = False       # agua ou navio afundado: impossivel
                                break
                    if not possivel:
                        continue
                    if abertos and cobre == 0:
                        continue                       # modo alvo: so posicoes que explicam os acertos
                    peso = 10 * cobre if abertos else 1
                    for (a, b) in casas:
                        if not lado["tiros"][a][b]:
                            P[a][b] += peso
    return P


def melhor_casa(P, lado):
    """Escolhe a casa sem tiro com o MAIOR valor na matriz P (empate: sorteia)."""
    candidatas = [(P[i][j], i, j) for i in range(TAMANHO) for j in range(TAMANHO)
                  if not lado["tiros"][i][j]]
    maior = max(c[0] for c in candidatas)
    melhores = [(i, j) for (v, i, j) in candidatas if v == maior]
    return random.choice(melhores)


def escolher_tiro_pc(estado):
    """Escolhe a casa do tiro normal do computador, conforme o nivel."""
    alvo = estado["jogador"]
    mem = estado["mem_pc"]
    nivel = estado["nivel"]

    if nivel == "dificil":                              # matriz de probabilidade
        return melhor_casa(matriz_probabilidade(alvo), alvo)

    if nivel == "medio":
        while mem["fila"]:                              # modo alvo: vizinhas dos acertos
            i, j = mem["fila"].pop(0)
            if not alvo["tiros"][i][j]:
                return (i, j)

    while mem["alvos"]:                                 # modo caca: VETOR embaralhado
        i, j = mem["alvos"].pop()
        if not alvo["tiros"][i][j]:
            return (i, j)
    return melhor_casa(criar_matriz(0), alvo)


def atualizar_memoria_pc(estado, resultado):
    """Depois do tiro, o computador anota o que aprendeu.
    Nivel medio: depois de um acerto, coloca as vizinhas na fila (caca e alvo)."""
    alvo = estado["jogador"]
    mem = estado["mem_pc"]
    # nivel medio: depois de um acerto, coloca as vizinhas na fila (caca e alvo)
    afundou_algum = False
    i, j, tipo, n = resultado
    if tipo == "acerto":
        mem["fila"].extend(vizinhos(i, j))
    if tipo == "afundou":
        afundou_algum = True
    if afundou_algum:                                   # recomeca a fila com os acertos que sobraram
        mem["fila"] = []
        for (i, j) in acertos_abertos(alvo):
            mem["fila"].extend(vizinhos(i, j))


# ============================================================
#  DESENHO NA TELA (rich)
# ============================================================
def pausa(segundos):
    """Todas as pausas do jogo passam por aqui."""
    if ANIMACAO:
        time.sleep(segundos / VELOCIDADE)


def nome_casa(i, j):
    """(2, 3) vira 'C4'."""
    return f"{LETRAS[i]}{j + 1}"


def celula(lado, i, j, esconder, destaque):
    """A matriz guarda so o simbolo simples. Aqui escolhemos o desenho e a cor.
    Todo desenho tem 1 coluna de largura (~ ■ X • #)."""
    simbolo = lado["tabuleiro"][i][j]
    if simbolo == ACERTO:
        if lado["vidas"][lado["ids"][i][j]] == 0:      # usa ids + vetor vidas
            texto, estilo = "#", COR_AFUNDADO
        else:
            texto, estilo = "X", COR_ACERTO
    elif simbolo == ERRO:
        texto, estilo = "•", COR_ERRO
    elif simbolo == NAVIO and not esconder:
        texto, estilo = "■", COR_NAVIO
    else:
        texto, estilo = "~", COR_AGUA
    if (i, j) in destaque:                              # efeito de animacao por cima
        novo_texto, estilo = destaque[(i, j)]
        texto = novo_texto or texto
    return Text(texto, style=estilo)


def linha_frota(lado, mostrar_dano):
    """Placar da frota montado a partir do VETOR vidas."""
    t = Text()
    for n in range(len(NOMES_NAVIOS)):
        if n > 0:
            t.append("  ")
        abrev = NOMES_NAVIOS[n][:3]
        if lado["vidas"][n] == 0:
            t.append(f"{abrev} {'#' * TAMANHOS[n]}", style="strike grey50")
        elif mostrar_dano:
            t.append(abrev + " ", style="white")
            t.append("■" * lado["vidas"][n], style=COR_NAVIO)
            t.append("x" * (TAMANHOS[n] - lado["vidas"][n]), style=COR_ACERTO)
        else:
            t.append(abrev + " ", style="white")
            t.append("■" * TAMANHOS[n], style="grey70")
    return t


def tabela_mar(lado, titulo, esconder, destaque=None, mostrar_frota=True):
    """Transforma a MATRIZ em uma tabela da rich com bordas e titulo."""
    destaque = destaque or {}
    tabela = Table(title=titulo, title_style="bold white", box=CAIXA, padding=(0, 1),
                   border_style=COR_MOLDURA, header_style=COR_COORD, show_edge=True,
                   caption=linha_frota(lado, not esconder) if mostrar_frota else None,
                   caption_justify="left")
    tabela.add_column("", justify="center")
    for j in range(TAMANHO):
        tabela.add_column(str(j + 1), justify="center")
    for i in range(TAMANHO):
        linha = [Text(LETRAS[i], style=COR_COORD)]
        for j in range(TAMANHO):
            linha.append(celula(lado, i, j, esconder, destaque))
        tabela.add_row(*linha)
    return tabela


def lado_a_lado(esquerda, direita):
    """Coloca duas tabelas uma ao lado da outra."""
    grade = Table.grid(padding=(0, 2))
    grade.add_column()
    grade.add_column()
    grade.add_row(esquerda, direita)
    return grade


def linha_estatisticas(estado):
    """Rodada, tiros, acertos e precisao."""
    tiros, acertos, precisao = estatisticas(estado["pc"])
    t = Text()
    t.append(f"Rodada {estado['rodada']}", style="bold white")
    t.append(" │ ", style="grey50")
    t.append(f"Tiros {tiros}")
    t.append(" │ ", style="grey50")
    t.append(f"Acertos {acertos}")
    t.append(" │ ", style="grey50")
    t.append(f"Precisao {precisao:g}%")
    return t


def painel_historico(historico):
    """Painel com o VETOR das 3 ultimas mensagens."""
    linhas = []
    for m in historico:
        linha = Text.from_markup(m, overflow="ellipsis")
        linha.no_wrap = True                      # mensagem longa vira "..." em vez de quebrar
        linhas.append(linha)
    if not linhas:
        linhas = [Text("Nenhum tiro ainda.", style="grey50")]
    while len(linhas) < 3:
        linhas.append(Text(""))
    return Panel(Group(*linhas), title="Ultimos turnos", title_align="left",
                 border_style="grey50", height=5, width=78)


def tela_jogo(estado, destaque=None, revelar=False):
    """Monta a tela inteira, sempre na mesma ordem."""
    destaque = destaque or {"mar": None, "casas": {}}
    casas_j = destaque["casas"] if destaque["mar"] == "jogador" else {}
    casas_pc = destaque["casas"] if destaque["mar"] == "pc" else {}
    titulo = Rule(f"[bold cyan]B A T A L H A   N A V A L[/]   [grey50]nivel {NIVEIS[estado['nivel']].lower()}[/]",
                  style="cyan")
    mares = lado_a_lado(
        tabela_mar(estado["jogador"], "SEU MAR", False, casas_j),
        tabela_mar(estado["pc"], "MAR INIMIGO", not revelar, casas_pc))
    return Group(titulo, mares, linha_estatisticas(estado), painel_historico(estado["historico"]))


def desenhar(estado, revelar=False):
    """Limpa a tela e desenha tudo de novo."""
    console.clear()
    console.print(tela_jogo(estado, revelar=revelar))


def guardar_mensagem(historico, mensagem):
    """Coloca a mensagem no fim do vetor e tira a mais antiga se passar de 3."""
    historico.append(mensagem)
    if len(historico) > 3:
        historico.pop(0)


# ============================================================
#  ANIMACOES
# ============================================================
def animar_texto(quadros):
    """quadros = VETOR de (texto, segundos). Cada quadro e desenhado
    por cima do anterior, na mesma linha."""
    if not ANIMACAO:
        console.print(quadros[-1][0])
        return
    with Live(quadros[0][0], console=console, auto_refresh=False) as live:
        for texto, segundos in quadros:
            live.update(texto, refresh=True)
            pausa(segundos)


def animar_tela(estado, destaques, intervalo):
    """Redesenha a tela inteira varias vezes, cada vez com um destaque diferente."""
    if not ANIMACAO:
        return
    console.clear()
    with Live(tela_jogo(estado, destaques[0]), console=console, auto_refresh=False) as live:
        for d in destaques:
            live.update(tela_jogo(estado, d), refresh=True)
            pausa(intervalo)


def efeito_resultado(base, tipo, suspense):
    """'Disparando em C4...' e depois BOOM (acerto) ou splash (agua)."""
    quadros = []
    if suspense:
        for k in range(1, 4):                       # 3 x 0.12 s
            quadros.append((Text(base + " ." * k), 0.12))
        base += " . . ."
    if tipo in ("acerto", "afundou"):
        for k in range(5):                          # 5 x 0.06 s, vermelho e amarelo
            t = Text(base + "  ")
            t.append("*** BOOM! ***", style="bold red" if k % 2 == 0 else "bold yellow")
            quadros.append((t, 0.06))
    else:
        for onda in ["  .", "  ( . )", "  (( . ))  splash!"]:   # 3 x 0.1 s
            t = Text(base)
            t.append(onda, style="bold blue")
            quadros.append((t, 0.1))
    animar_texto(quadros)


def piscar_navio(estado, mar, n):
    """As casas do navio afundado piscam 2 vezes (4 quadros x 0.08 s)."""
    casas = casas_com_id(estado[mar]["ids"], n)
    aceso = {"mar": mar, "casas": {c: ("#", COR_PISCA) for c in casas}}
    apagado = {"mar": mar, "casas": {}}
    animar_tela(estado, [aceso, apagado, aceso, apagado], 0.08)


def fogos():
    """Fogos de artificio simples na tela de vitoria."""
    if not ANIMACAO:
        return
    cores = ["red", "yellow", "green", "cyan", "magenta", "white"]

    def quadro():
        linhas = []
        for _ in range(4):
            t = Text()
            for _ in range(70):
                if random.random() < 0.06:
                    t.append(random.choice("*+.o"), style="bold " + random.choice(cores))
                else:
                    t.append(" ")
            linhas.append(t)
        return Group(*linhas)

    with Live(quadro(), console=console, auto_refresh=False) as live:
        for _ in range(10):
            live.update(quadro(), refresh=True)
            pausa(0.1)


# ============================================================
#  EXECUTAR UMA JOGADA (vale para o jogador e para o computador)
# ============================================================
def executar_tiro(estado, casa, quem):
    """Aplica um tiro normal. quem = "jogador" (ataca o mar do pc)
    ou "pc" (ataca o mar do jogador). Devolve (i, j, tipo, n)."""
    mar = "pc" if quem == "jogador" else "jogador"
    alvo = estado[mar]
    rotulo = "Voce" if quem == "jogador" else "Computador"
    cor_rotulo = "bold yellow" if quem == "jogador" else "bold magenta"
    i, j = casa
    tipo, n = atirar(alvo, i, j)
    # o jogador tem suspense ". . ."; o computador ja teve o spinner
    efeito_resultado(f"{'Disparando' if quem == 'jogador' else 'Computador dispara'} em {nome_casa(i, j)}",
                     tipo, quem == "jogador")
    texto = {"agua": "[blue]agua.[/]", "acerto": "[bold red]ACERTOU![/]",
             "afundou": f"[{COR_AFUNDADO}] AFUNDOU o {NOMES_NAVIOS[n]}! [/]"}[tipo]
    guardar_mensagem(estado["historico"], f"[{cor_rotulo}]{rotulo}[/] em [yellow]{nome_casa(i, j)}[/]: {texto}")
    if tipo == "afundou":
        piscar_navio(estado, mar, n)
    return (i, j, tipo, n)


# ============================================================
#  ENTRADAS DO JOGADOR (sempre validadas, sem travar)
# ============================================================
def perguntar(texto):
    return console.input(f"[bold white]{texto}[/]").strip().upper()


def aviso(texto):
    """Mensagem de entrada invalida: aparece SEM limpar a tela."""
    console.print(f"[yellow]  ! {texto}[/]")


def ler_casa(texto):
    """'C4' vira (2, 3). Se for invalido, levanta ValueError com a explicacao."""
    if not re.fullmatch(r"[A-Z][0-9]+", texto):
        raise ValueError("Use letra + numero, por exemplo C4.")
    if texto[0] not in LETRAS:
        raise ValueError(f"A linha vai de A a {LETRAS[-1]}.")
    col = int(texto[1:]) - 1
    if not 0 <= col < TAMANHO:
        raise ValueError(f"A coluna vai de 1 a {TAMANHO}.")
    return LETRAS.index(texto[0]), col


def ler_comando(estado):
    """Pede a casa do tiro ate ser valida (sem limpar a tela nos erros)."""
    while True:
        texto = perguntar("Sua jogada (ex: C4): ").replace(" ", "")
        try:
            i, j = ler_casa(texto)
        except ValueError as erro:
            aviso(str(erro))
            continue
        if estado["pc"]["tiros"][i][j]:
            aviso(f"Voce ja atirou em {texto}. Escolha outra casa.")
            continue
        return (i, j)


def perguntar_sim_nao(texto):
    while True:
        resposta = perguntar(texto)
        if resposta in ("S", "N"):
            return resposta == "S"
        aviso("Digite S ou N.")


def perguntar_opcao(texto, opcoes):
    while True:
        resposta = perguntar(texto)
        if resposta in opcoes:
            return resposta
        aviso(f"Escolha uma das opcoes: {', '.join(opcoes)}.")


# ============================================================
#  POSICIONAMENTO DO JOGADOR
# ============================================================
def posicionar_jogador(lado):
    """Pergunta se o jogador quer posicionar a frota manualmente ou aleatoriamente."""
    console.clear()
    console.print(Rule("[bold cyan]POSICIONAR A FROTA[/]", style="cyan"))
    console.print("  [yellow]M[/] = manual (voce escolhe cada navio)    [yellow]A[/] = aleatorio")
    if perguntar_opcao("Como posicionar seus navios? (M/A): ", ["M", "A"]) == "M":
        posicionamento_manual(lado)
        return
    while True:
        posicionar_aleatorio(lado)
        console.clear()
        console.print(tabela_mar(lado, "SUA FROTA SORTEADA", False))
        if perguntar_sim_nao("Usar esta posicao? (S = sim, N = sortear de novo): "):
            return


def posicionamento_manual(lado):
    """Casa inicial + direcao (H/V), previa e confirmacao para cada navio."""
    for n in range(len(TAMANHOS)):
        while True:
            console.clear()
            console.print(Rule(f"[bold cyan]Navio {n + 1} de {len(TAMANHOS)}: {NOMES_NAVIOS[n]} ({TAMANHOS[n]} casas)[/]",
                               style="cyan"))
            console.print(tabela_mar(lado, "SEU MAR", False, mostrar_frota=False))
            # 1) casa inicial
            while True:
                try:
                    linha, col = ler_casa(perguntar(f"Casa inicial do {NOMES_NAVIOS[n]} (ex: B3): "))
                    break
                except ValueError as erro:
                    aviso(str(erro))
            # 2) direcao
            direcao = perguntar_opcao("Direcao (H = horizontal, para a direita / V = vertical, para baixo): ",
                                      ["H", "V"])
            casas = casas_do_navio(linha, col, TAMANHOS[n], direcao == "H")
            ok, motivo = pode_colocar(lado["ids"], casas)
            if not ok:
                aviso(f"Nao da para colocar ai: {motivo}. Escolha outra casa ou direcao.")
                perguntar("Pressione ENTER para tentar de novo...")
                continue
            # 3) previa e confirmacao
            console.clear()
            previa = {c: ("■", COR_PREVIA) for c in casas}
            console.print(tabela_mar(lado, f"PREVIA: {NOMES_NAVIOS[n]}", False, previa, mostrar_frota=False))
            if perguntar_sim_nao("Confirmar esta posicao? (S/N): "):
                colocar_navio(lado, n, casas)
                break


# ============================================================
#  TURNO DO COMPUTADOR
# ============================================================
def turno_computador(estado):
    """Spinner 'Computador mirando...' e depois a jogada dele."""
    desenhar(estado)
    casa = escolher_tiro_pc(estado)
    if ANIMACAO:
        with console.status("[bold]Computador mirando...[/]", spinner="dots"):
            pausa(0.8)
    resultado = executar_tiro(estado, casa, "pc")
    atualizar_memoria_pc(estado, resultado)


# ============================================================
#  RANKING (ranking.json)
# ============================================================
def carregar_ranking():
    """Le o arquivo. Se nao existir ou estiver estragado, comeca vazio."""
    try:
        with open(ARQUIVO_RANKING, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return []
    ranking = []
    for r in dados if isinstance(dados, list) else []:
        if (isinstance(r, dict) and isinstance(r.get("nome"), str) and isinstance(r.get("rodadas"), int)
                and isinstance(r.get("precisao"), (int, float)) and r.get("dificuldade") in NIVEIS):
            ranking.append(r)
    return ranking


def salvar_no_ranking(nome, nivel, rodadas, precisao):
    ranking = carregar_ranking()
    ranking.append({"nome": nome, "dificuldade": nivel, "rodadas": rodadas,
                    "precisao": precisao, "data": date.today().isoformat()})
    try:
        with open(ARQUIVO_RANKING, "w", encoding="utf-8") as arquivo:
            json.dump(ranking, arquivo, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def top5(ranking):
    """Menos rodadas e melhor; empate: maior precisao."""
    return sorted(ranking, key=lambda r: (r["rodadas"], -r["precisao"]))[:5]


def mostrar_ranking():
    console.clear()
    tabela = Table(title="RANKING - TOP 5", title_style="bold cyan", border_style=COR_MOLDURA)
    for coluna in ["#", "Nome", "Dificuldade", "Rodadas", "Precisao", "Data"]:
        tabela.add_column(coluna, justify="center" if coluna != "Nome" else "left")
    melhores = top5(carregar_ranking())
    for pos, r in enumerate(melhores, start=1):
        tabela.add_row(str(pos), r["nome"], NIVEIS[r["dificuldade"]], str(r["rodadas"]),
                       f"{r['precisao']:g}%", str(r.get("data", "")))
    console.print(tabela)
    if not melhores:
        console.print("[grey50]  Ninguem venceu ainda. Seja o primeiro![/]")
    perguntar("Pressione ENTER para voltar ao menu...")


# ============================================================
#  TELA FINAL
# ============================================================
def titulo_grande(palavra):
    """Monta a palavra com a FONTE: junta a linha 0 de todas as letras,
    depois a linha 1, e assim por diante."""
    linhas = []
    for linha in range(5):
        texto = ""
        for letra in palavra:
            texto += FONTE[letra][linha] + " "
        linhas.append(texto)
    return linhas


def tela_final(estado, venceu):
    console.clear()
    if venceu:
        fogos()
    cor = "bold green" if venceu else "bold red"
    letras = Text("\n".join(titulo_grande("VITORIA" if venceu else "DERROTA")), style=cor)
    frase = "Voce afundou toda a frota inimiga!" if venceu else "O computador afundou sua frota."
    console.print(Panel(Group(letras, Text(frase, style=cor)), border_style=cor.split()[-1], expand=False))

    # mar inimigo revelado (esconder=False)
    console.print(lado_a_lado(tabela_mar(estado["jogador"], "SEU MAR", False),
                              tabela_mar(estado["pc"], "MAR INIMIGO (revelado)", False)))
    tiros, acertos, precisao = estatisticas(estado["pc"])
    tabela = Table(border_style=COR_MOLDURA)
    for coluna in ["Nivel", "Rodadas", "Tiros", "Acertos", "Precisao"]:
        tabela.add_column(coluna, justify="center")
    tabela.add_row(NIVEIS[estado["nivel"]], str(estado["rodada"]), str(tiros), str(acertos),
                   f"{precisao:g}%")
    console.print(tabela)

    if venceu:
        while True:
            nome = console.input("[bold white]Seu nome para o ranking: [/]").strip()
            if 1 <= len(nome) <= 20:
                break
            aviso("Digite um nome de 1 a 20 letras.")
        if salvar_no_ranking(nome, estado["nivel"], estado["rodada"], precisao):
            console.print(f"[green]  Salvo no ranking: {nome}, {estado['rodada']} rodadas, {precisao:g}%.[/]")
        else:
            aviso("Nao consegui salvar o ranking.json (pasta sem permissao?).")


# ============================================================
#  PARTIDA
# ============================================================
def partida(nivel):
    jogador = criar_lado()
    pc = criar_lado()
    posicionar_aleatorio(pc)
    posicionar_jogador(jogador)

    # vetor com todas as casas que o computador pode atirar, embaralhado (modo caca)
    alvos_pc = [(i, j) for i in range(TAMANHO) for j in range(TAMANHO)]
    random.shuffle(alvos_pc)

    estado = {
        "jogador": jogador,
        "pc": pc,
        "nivel": nivel,
        "rodada": 1,
        "historico": [],                         # vetor das 3 ultimas mensagens
        "mem_pc": {                              # o que o computador lembra
            "alvos": alvos_pc,                   # vetor de alvos aleatorios
            "fila": [],                          # vetor de vizinhas para testar (medio)
        },
    }

    while True:
        desenhar(estado)
        casa = ler_comando(estado)
        executar_tiro(estado, casa, "jogador")
        if perdeu(pc["vidas"]):
            tela_final(estado, True)
            return
        turno_computador(estado)
        if perdeu(jogador["vidas"]):
            tela_final(estado, False)
            return
        estado["rodada"] += 1


# ============================================================
#  MENU
# ============================================================
def painel_menu(config):
    titulo = Text("\n".join(titulo_grande("BATALHA") + [""] + titulo_grande("NAVAL")), style="bold cyan")
    opcoes = Table.grid(padding=(0, 2))
    opcoes.add_column(style="bold yellow")
    opcoes.add_column()
    opcoes.add_row("1", "Jogar")
    opcoes.add_row("2", f"Dificuldade  [grey50](atual: {NIVEIS[config['nivel']]})[/]")
    opcoes.add_row("3", "Como jogar")
    opcoes.add_row("4", "Ranking")
    opcoes.add_row("5", "Sair")
    sub = Text("Tabuleiro 8x8 - vetores e matrizes", style="grey50")
    return Panel(Group(titulo, Text(""), sub, Text(""), opcoes), border_style=COR_MOLDURA,
                 expand=False, padding=(1, 4))


def escolher_dificuldade(config):
    console.clear()
    tabela = Table(title="DIFICULDADE", title_style="bold cyan", border_style=COR_MOLDURA, show_lines=True)
    tabela.add_column("#", style="bold yellow")
    tabela.add_column("Nivel")
    tabela.add_column("Como o computador atira")
    tabela.add_row("1", "Facil", "Sorteia casas aleatorias de um vetor embaralhado.")
    tabela.add_row("2", "Medio", "Caca e alvo: depois de acertar, testa as 4 vizinhas ate afundar.")
    tabela.add_row("3", "Dificil", "Matriz de probabilidade: atira onde mais posicoes de navio cabem.")
    console.print(tabela)
    escolha = perguntar_opcao("Escolha 1, 2 ou 3: ", ["1", "2", "3"])
    config["nivel"] = ["facil", "medio", "dificil"][int(escolha) - 1]


def como_jogar():
    console.clear()
    texto = (
        "[bold]Objetivo:[/] afundar os 4 navios do computador antes que ele afunde os seus.\n\n"
        "[bold]Jogada:[/] digite a casa do tiro, por exemplo [yellow]C4[/] (linha A-H, coluna 1-8).\n"
        "Depois do seu tiro, o computador responde com o dele.\n\n"
        "[bold]Tabuleiro:[/] [blue]~[/] agua  [green]■[/] seu navio  [bold red]X[/] acerto  "
        "[grey50]•[/] erro  [bold white on red]#[/] afundado\n\n"
        "[bold]Navios:[/] nao podem sair do tabuleiro nem encostar em outro navio.\n"
        "[bold]Ranking:[/] menos rodadas e melhor; no empate vence a maior precisao."
    )
    console.print(Panel(texto, title="COMO JOGAR", border_style=COR_MOLDURA, expand=False))
    perguntar("Pressione ENTER para voltar ao menu...")


def main():
    config = {"nivel": "medio"}
    try:
        while True:
            console.clear()
            console.print(painel_menu(config))
            opcao = perguntar_opcao("Escolha uma opcao (1-5): ", ["1", "2", "3", "4", "5"])
            if opcao == "1":
                while True:
                    partida(config["nivel"])
                    if not perguntar_sim_nao("Jogar de novo? (S/N): "):
                        break
            elif opcao == "2":
                escolher_dificuldade(config)
            elif opcao == "3":
                como_jogar()
            elif opcao == "4":
                mostrar_ranking()
            else:
                break
        console.print("[cyan]Ate a proxima, almirante![/]")
    except (KeyboardInterrupt, EOFError):
        console.print("\n[grey50]Jogo encerrado.[/]")
    finally:
        console.show_cursor(True)        # garante o cursor visivel, mesmo com Ctrl+C


if __name__ == "__main__":
    main()
