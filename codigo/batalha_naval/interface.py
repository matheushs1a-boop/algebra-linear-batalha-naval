"""Interface: tudo o que aparece na tela (feito com a biblioteca rich).

Este modulo so LE as matrizes e os vetores para desenhar.
Quem muda as matrizes e o modulo tabuleiro.
"""

from __future__ import annotations

import random
import sys
import time
from typing import Any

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

from batalha_naval.ranking import carregar_ranking, top5
from batalha_naval.tabuleiro import (
    ACERTO,
    ERRO,
    LETRAS,
    NAVIO,
    NIVEIS,
    NOMES_NAVIOS,
    TAMANHO,
    TAMANHOS,
    Casa,
    Lado,
    casas_com_id,
    casas_do_navio,
    colocar_navio,
    estatisticas,
    ler_casa,
    pode_colocar,
    posicionar_aleatorio,
)

Estado = dict[str, Any]  # tudo de uma partida: os dois lados, nivel, rodada, historico...
Destaque = dict[str, Any]  # efeito de animacao: em qual mar e quais casas

# ---------------- ANIMACOES ----------------
ANIMACAO = True  # False desliga todas as pausas e efeitos (bom para testar)
VELOCIDADE = 1.0  # 2.0 = duas vezes mais rapido; 0.5 = duas vezes mais devagar

# ---------------- CORES (estilos da rich) ----------------
COR_AGUA = "blue"
COR_NAVIO = "green"
COR_ACERTO = "bold red"
COR_ERRO = "grey50"
COR_AFUNDADO = "bold white on red"
COR_PISCA = "bold black on yellow"
COR_PREVIA = "bold black on yellow"
COR_COORD = "bold yellow"
COR_MOLDURA = "cyan"

AUTORES = "Matheus Honorio Silva e Andre-Ember"

# Moldura das tabelas sem linhas entre as colunas (so bordas de fora).
# Usa so caracteres que existem tambem no terminal antigo do Windows.
CAIXA = Box("┌──┐\n│  │\n├──┤\n│  │\n├──┤\n├──┤\n│  │\n└──┘\n")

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
#  DESENHO NA TELA
# ============================================================
def pausa(segundos: float) -> None:
    """Todas as pausas do jogo passam por aqui."""
    if ANIMACAO:
        time.sleep(segundos / VELOCIDADE)


def celula(lado: Lado, i: int, j: int, esconder: bool, destaque: dict[Casa, tuple]) -> Text:
    """A matriz guarda so o simbolo simples. Aqui escolhemos o desenho e a cor.
    Todo desenho tem 1 coluna de largura (~ ■ X • #)."""
    simbolo = lado["tabuleiro"][i][j]
    if simbolo == ACERTO:
        if lado["vidas"][lado["ids"][i][j]] == 0:  # usa ids + vetor vidas
            texto, estilo = "#", COR_AFUNDADO
        else:
            texto, estilo = "X", COR_ACERTO
    elif simbolo == ERRO:
        texto, estilo = "•", COR_ERRO
    elif simbolo == NAVIO and not esconder:
        texto, estilo = "■", COR_NAVIO
    else:
        texto, estilo = "~", COR_AGUA
    if (i, j) in destaque:  # efeito de animacao por cima
        novo_texto, estilo = destaque[(i, j)]
        texto = novo_texto or texto
    return Text(texto, style=estilo)


def linha_frota(lado: Lado, mostrar_dano: bool) -> Text:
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


def tabela_mar(
    lado: Lado,
    titulo: str,
    esconder: bool,
    destaque: dict[Casa, tuple] | None = None,
    mostrar_frota: bool = True,
) -> Table:
    """Transforma a MATRIZ em uma tabela da rich com bordas e titulo."""
    destaque = destaque or {}
    tabela = Table(
        title=titulo,
        title_style="bold white",
        box=CAIXA,
        padding=(0, 1),
        border_style=COR_MOLDURA,
        header_style=COR_COORD,
        show_edge=True,
        caption=linha_frota(lado, not esconder) if mostrar_frota else None,
        caption_justify="left",
    )
    tabela.add_column("", justify="center")
    for j in range(TAMANHO):
        tabela.add_column(str(j + 1), justify="center")
    for i in range(TAMANHO):
        linha = [Text(LETRAS[i], style=COR_COORD)]
        for j in range(TAMANHO):
            linha.append(celula(lado, i, j, esconder, destaque))
        tabela.add_row(*linha)
    return tabela


def lado_a_lado(esquerda: Any, direita: Any) -> Table:
    """Coloca duas tabelas uma ao lado da outra."""
    grade = Table.grid(padding=(0, 2))
    grade.add_column()
    grade.add_column()
    grade.add_row(esquerda, direita)
    return grade


def linha_estatisticas(estado: Estado) -> Text:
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


def painel_historico(historico: list[str]) -> Panel:
    """Painel com o VETOR das 3 ultimas mensagens."""
    linhas = []
    for m in historico:
        linha = Text.from_markup(m, overflow="ellipsis")
        linha.no_wrap = True  # mensagem longa vira "..." em vez de quebrar
        linhas.append(linha)
    if not linhas:
        linhas = [Text("Nenhum tiro ainda.", style="grey50")]
    while len(linhas) < 3:
        linhas.append(Text(""))
    return Panel(
        Group(*linhas),
        title="Ultimos turnos",
        title_align="left",
        border_style="grey50",
        height=5,
        width=78,
    )


def tela_jogo(estado: Estado, destaque: Destaque | None = None, revelar: bool = False) -> Group:
    """Monta a tela inteira, sempre na mesma ordem."""
    destaque = destaque or {"mar": None, "casas": {}}
    casas_j = destaque["casas"] if destaque["mar"] == "jogador" else {}
    casas_pc = destaque["casas"] if destaque["mar"] == "pc" else {}
    titulo = Rule(
        f"[bold cyan]B A T A L H A   N A V A L[/]   [grey50]nivel {NIVEIS[estado['nivel']].lower()}[/]",
        style="cyan",
    )
    mares = lado_a_lado(
        tabela_mar(estado["jogador"], "SEU MAR", False, casas_j),
        tabela_mar(estado["pc"], "MAR INIMIGO", not revelar, casas_pc),
    )
    return Group(titulo, mares, linha_estatisticas(estado), painel_historico(estado["historico"]))


def desenhar(estado: Estado, revelar: bool = False) -> None:
    """Limpa a tela e desenha tudo de novo."""
    console.clear()
    console.print(tela_jogo(estado, revelar=revelar))


def guardar_mensagem(historico: list[str], mensagem: str) -> None:
    """Coloca a mensagem no fim do vetor e tira a mais antiga se passar de 3."""
    historico.append(mensagem)
    if len(historico) > 3:
        historico.pop(0)


# ============================================================
#  ANIMACOES
# ============================================================
def animar_texto(quadros: list[tuple[Text, float]]) -> None:
    """quadros = VETOR de (texto, segundos). Cada quadro e desenhado
    por cima do anterior, na mesma linha."""
    if not ANIMACAO:
        console.print(quadros[-1][0])
        return
    with Live(quadros[0][0], console=console, auto_refresh=False) as live:
        for texto, segundos in quadros:
            live.update(texto, refresh=True)
            pausa(segundos)


def animar_tela(estado: Estado, destaques: list[Destaque], intervalo: float) -> None:
    """Redesenha a tela inteira varias vezes, cada vez com um destaque diferente."""
    if not ANIMACAO:
        return
    console.clear()
    with Live(tela_jogo(estado, destaques[0]), console=console, auto_refresh=False) as live:
        for d in destaques:
            live.update(tela_jogo(estado, d), refresh=True)
            pausa(intervalo)


def quadros_resultado(base: str, tipo: str, suspense: bool) -> list[tuple[Text, float]]:
    """VETOR de quadros: 'Disparando em C4...' e depois BOOM (acerto) ou splash (agua)."""
    quadros = []
    if suspense:
        for k in range(1, 4):  # 3 x 0.12 s
            quadros.append((Text(base + " ." * k), 0.12))
        base += " . . ."
    if tipo in ("acerto", "afundou"):
        for k in range(5):  # 5 x 0.06 s, vermelho e amarelo
            t = Text(base + "  ")
            t.append("*** BOOM! ***", style="bold red" if k % 2 == 0 else "bold yellow")
            quadros.append((t, 0.06))
    else:
        for onda in ["  .", "  ( . )", "  (( . ))  splash!"]:  # 3 x 0.1 s
            t = Text(base)
            t.append(onda, style="bold blue")
            quadros.append((t, 0.1))
    return quadros


def efeito_resultado(base: str, tipo: str, suspense: bool) -> None:
    """Mostra a animacao do tiro."""
    animar_texto(quadros_resultado(base, tipo, suspense))


def piscar_navio(estado: Estado, mar: str, n: int) -> None:
    """As casas do navio afundado piscam 2 vezes (4 quadros x 0.08 s)."""
    casas = casas_com_id(estado[mar]["ids"], n)
    aceso = {"mar": mar, "casas": {c: ("#", COR_PISCA) for c in casas}}
    apagado = {"mar": mar, "casas": {}}
    animar_tela(estado, [aceso, apagado, aceso, apagado], 0.08)


def quadro_fogos() -> Group:
    """Um quadro dos fogos: 4 linhas com pontos coloridos sorteados."""
    cores = ["red", "yellow", "green", "cyan", "magenta", "white"]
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


def fogos() -> None:
    """Fogos de artificio simples na tela de vitoria."""
    if not ANIMACAO:
        return
    with Live(quadro_fogos(), console=console, auto_refresh=False) as live:
        for _ in range(10):
            live.update(quadro_fogos(), refresh=True)
            pausa(0.1)


# ============================================================
#  ENTRADAS DO JOGADOR (sempre validadas, sem travar)
# ============================================================
def perguntar(texto: str) -> str:
    """Faz a pergunta e devolve a resposta sem espacos nas pontas e em maiusculas."""
    return console.input(f"[bold white]{texto}[/]").strip().upper()


def aviso(texto: str) -> None:
    """Mensagem de entrada invalida: aparece SEM limpar a tela."""
    console.print(f"[yellow]  ! {texto}[/]")


def ler_comando(estado: Estado) -> Casa:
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


def perguntar_sim_nao(texto: str) -> bool:
    """Pergunta ate a resposta ser S ou N."""
    while True:
        resposta = perguntar(texto)
        if resposta in ("S", "N"):
            return resposta == "S"
        aviso("Digite S ou N.")


def perguntar_opcao(texto: str, opcoes: list[str]) -> str:
    """Pergunta ate a resposta ser uma das opcoes."""
    while True:
        resposta = perguntar(texto)
        if resposta in opcoes:
            return resposta
        aviso(f"Escolha uma das opcoes: {', '.join(opcoes)}.")


def perguntar_nome() -> str:
    """Nome para o ranking, de 1 a 20 letras."""
    while True:
        nome = console.input("[bold white]Seu nome para o ranking: [/]").strip()
        if 1 <= len(nome) <= 20:
            return nome
        aviso("Digite um nome de 1 a 20 letras.")


# ============================================================
#  POSICIONAMENTO DO JOGADOR
# ============================================================
def posicionar_jogador(lado: Lado) -> None:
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


def posicionamento_manual(lado: Lado) -> None:
    """Casa inicial + direcao (H/V), previa e confirmacao para cada navio."""
    for n in range(len(TAMANHOS)):
        while True:
            console.clear()
            titulo = f"Navio {n + 1} de {len(TAMANHOS)}: {NOMES_NAVIOS[n]} ({TAMANHOS[n]} casas)"
            console.print(Rule(f"[bold cyan]{titulo}[/]", style="cyan"))
            console.print(tabela_mar(lado, "SEU MAR", False, mostrar_frota=False))
            # 1) casa inicial
            while True:
                try:
                    linha, col = ler_casa(perguntar(f"Casa inicial do {NOMES_NAVIOS[n]} (ex: B3): "))
                    break
                except ValueError as erro:
                    aviso(str(erro))
            # 2) direcao
            direcao = perguntar_opcao(
                "Direcao (H = horizontal, para a direita / V = vertical, para baixo): ", ["H", "V"]
            )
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
#  RANKING, TELA FINAL E MENU
# ============================================================
def tabela_ranking() -> Table:
    """Tabela com o top 5 do ranking."""
    tabela = Table(title="RANKING - TOP 5", title_style="bold cyan", border_style=COR_MOLDURA)
    for coluna in ["#", "Nome", "Dificuldade", "Rodadas", "Precisao", "Data"]:
        tabela.add_column(coluna, justify="center" if coluna != "Nome" else "left")
    for pos, r in enumerate(top5(carregar_ranking()), start=1):
        tabela.add_row(
            str(pos),
            r["nome"],
            NIVEIS[r["dificuldade"]],
            str(r["rodadas"]),
            f"{r['precisao']:g}%",
            str(r.get("data", "")),
        )
    return tabela


def mostrar_ranking() -> None:
    console.clear()
    tabela = tabela_ranking()
    console.print(tabela)
    if tabela.row_count == 0:
        console.print("[grey50]  Ninguem venceu ainda. Seja o primeiro![/]")
    perguntar("Pressione ENTER para voltar ao menu...")


def titulo_grande(palavra: str) -> list[str]:
    """Monta a palavra com a FONTE: junta a linha 0 de todas as letras,
    depois a linha 1, e assim por diante."""
    linhas = []
    for linha in range(5):
        texto = ""
        for letra in palavra:
            texto += FONTE[letra][linha] + " "
        linhas.append(texto)
    return linhas


def tela_final(estado: Estado, venceu: bool) -> Group:
    """Monta a tela de VITORIA ou DERROTA com o mar inimigo revelado e as estatisticas."""
    cor = "bold green" if venceu else "bold red"
    letras = Text("\n".join(titulo_grande("VITORIA" if venceu else "DERROTA")), style=cor)
    frase = "Voce afundou toda a frota inimiga!" if venceu else "O computador afundou sua frota."
    faixa = Panel(Group(letras, Text(frase, style=cor)), border_style=cor.split()[-1], expand=False)

    # mar inimigo revelado (esconder=False)
    mares = lado_a_lado(
        tabela_mar(estado["jogador"], "SEU MAR", False),
        tabela_mar(estado["pc"], "MAR INIMIGO (revelado)", False),
    )
    tiros, acertos, precisao = estatisticas(estado["pc"])
    tabela = Table(border_style=COR_MOLDURA)
    for coluna in ["Nivel", "Rodadas", "Tiros", "Acertos", "Precisao"]:
        tabela.add_column(coluna, justify="center")
    tabela.add_row(NIVEIS[estado["nivel"]], str(estado["rodada"]), str(tiros), str(acertos), f"{precisao:g}%")
    return Group(faixa, mares, tabela)


def painel_menu(config: dict[str, str]) -> Panel:
    """Painel do menu principal com o titulo em letras grandes."""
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
    creditos = Text(f"por {AUTORES}", style="grey50")
    return Panel(
        Group(titulo, Text(""), sub, creditos, Text(""), opcoes),
        border_style=COR_MOLDURA,
        expand=False,
        padding=(1, 4),
    )


def escolher_dificuldade(config: dict[str, str]) -> None:
    """Mostra os 3 niveis e grava a escolha em config['nivel']."""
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


def painel_como_jogar() -> Panel:
    """Painel com as regras do jogo."""
    texto = (
        "[bold]Objetivo:[/] afundar os 4 navios do computador antes que ele afunde os seus.\n\n"
        "[bold]Jogada:[/] digite a casa do tiro, por exemplo [yellow]C4[/] (linha A-H, coluna 1-8).\n"
        "Depois do seu tiro, o computador responde com o dele.\n\n"
        "[bold]Tabuleiro:[/] [blue]~[/] agua  [green]■[/] seu navio  [bold red]X[/] acerto  "
        "[grey50]•[/] erro  [bold white on red]#[/] afundado\n\n"
        "[bold]Navios:[/] nao podem sair do tabuleiro nem encostar em outro navio.\n"
        "[bold]Ranking:[/] menos rodadas e melhor; no empate vence a maior precisao.\n\n"
        f"[grey50]Feito por {AUTORES}.[/]"
    )
    return Panel(texto, title="COMO JOGAR", border_style=COR_MOLDURA, expand=False)


def como_jogar() -> None:
    console.clear()
    console.print(painel_como_jogar())
    perguntar("Pressione ENTER para voltar ao menu...")
