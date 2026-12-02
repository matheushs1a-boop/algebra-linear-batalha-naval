"""Gera as imagens do repositorio a partir das telas REAIS do jogo.

    python tools/gerar_midia.py

Cria:
  assets/screenshots/*.svg  (exportados pela propria rich)
  assets/demo.gif           (quadros de uma partida curta, desenhados com Pillow)
  assets/icon.ico e assets/icon.png

Precisa de: rich e Pillow (pip install rich pillow).
"""

from __future__ import annotations

import io
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont
from rich.console import Console, Group
from rich.terminal_theme import TerminalTheme
from rich.text import Text

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "codigo"))

from batalha_naval import interface, main  # noqa: E402
from batalha_naval.ia import atualizar_memoria_pc, escolher_tiro_pc  # noqa: E402
from batalha_naval.tabuleiro import (  # noqa: E402
    NOMES_NAVIOS,
    TAMANHO,
    atirar,
    casas_com_id,
    casas_do_navio,
    colocar_navio,
    criar_lado,
    nome_casa,
    perdeu,
    posicionar_aleatorio,
)

ASSETS = os.path.join(RAIZ, "assets")
SHOTS = os.path.join(ASSETS, "screenshots")
LARGURA = 80
# Tema escuro com as 16 cores do terminal (azul de verdade para a agua)
TEMA = TerminalTheme(
    (13, 17, 23),
    (220, 220, 220),
    [
        (0, 0, 0),
        (232, 65, 65),
        (95, 205, 95),
        (235, 200, 60),
        (70, 140, 240),
        (205, 100, 210),
        (80, 200, 220),
        (220, 220, 220),
    ],
    [
        (120, 120, 120),
        (255, 95, 95),
        (125, 235, 125),
        (255, 230, 95),
        (115, 170, 255),
        (240, 135, 240),
        (125, 230, 240),
        (255, 255, 255),
    ],
)

interface.ANIMACAO = False


# ============================================================
#  SCREENSHOTS EM SVG
# ============================================================
def salvar_svg(nome: str, titulo: str, *renderizaveis) -> None:
    console = Console(
        record=True, width=LARGURA, force_terminal=True, color_system="truecolor", file=io.StringIO()
    )
    for r in renderizaveis:
        console.print(r)
    console.save_svg(os.path.join(SHOTS, nome), title=titulo, theme=TEMA)
    print("  ", nome)


def frota_fixa(lado) -> None:
    """Frota do jogador sempre igual, para as imagens ficarem bonitas."""
    colocar_navio(lado, 0, casas_do_navio(1, 1, 4, True))  # B2-B5
    colocar_navio(lado, 1, casas_do_navio(3, 6, 3, False))  # D7-F7
    colocar_navio(lado, 2, casas_do_navio(5, 1, 3, True))  # F2-F4
    colocar_navio(lado, 3, casas_do_navio(7, 4, 2, True))  # H5-H6


def msg(quem: str, casa: str, resultado: str) -> str:
    cor = "bold yellow" if quem == "Voce" else "bold magenta"
    return f"[{cor}]{quem}[/] em [yellow]{casa}[/]: {resultado}"


def estado_em_andamento():
    random.seed(7)
    estado = main.criar_estado("medio")
    frota_fixa(estado["jogador"])
    posicionar_aleatorio(estado["pc"])
    pc = estado["pc"]
    # alguns tiros do jogador: acerta 2 casas de um navio e erra outras
    navio = casas_com_id(pc["ids"], 1)
    for i, j in navio[:2]:
        atirar(pc, i, j)
    for i, j in [(0, 0), (2, 5), (4, 2), (6, 6), (7, 1), (5, 4)]:
        if not pc["tiros"][i][j] and pc["ids"][i][j] == -1:
            atirar(pc, i, j)
    for i, j in [(1, 2), (1, 3), (0, 6), (4, 4), (6, 0)]:
        atirar(estado["jogador"], i, j)
    estado["rodada"] = 9
    estado["historico"] = [
        msg("Computador", "B4", "[bold red]ACERTOU![/]"),
        msg("Voce", nome_casa(*navio[1]), "[bold red]ACERTOU![/]"),
        msg("Computador", "E5", "[blue]agua.[/]"),
    ]
    return estado, navio


def screenshots() -> None:
    os.makedirs(SHOTS, exist_ok=True)
    print("Screenshots:")
    salvar_svg("menu.svg", "Batalha Naval - menu", interface.painel_menu({"nivel": "medio"}))

    lado = criar_lado()
    frota_fixa(lado)
    lado["tabuleiro"][7][4] = lado["tabuleiro"][7][5] = "~"
    lado["ids"][7][4] = lado["ids"][7][5] = -1
    previa = {c: ("■", interface.COR_PREVIA) for c in casas_do_navio(7, 4, 2, True)}
    salvar_svg(
        "posicionar.svg",
        "Batalha Naval - posicionar a frota",
        Text("Navio 4 de 4: Destroyer (2 casas)", style="bold cyan"),
        interface.tabela_mar(lado, "PREVIA: Destroyer", False, previa, mostrar_frota=False),
        Text("Confirmar esta posicao? (S/N): ", style="bold white"),
    )

    estado, navio = estado_em_andamento()
    salvar_svg(
        "partida.svg",
        "Batalha Naval - partida em andamento",
        interface.tela_jogo(estado),
        Text("Sua jogada (ex: C4): ", style="bold white"),
    )

    # afundou: termina o navio e mostra as casas piscando
    for i, j in navio[2:]:
        atirar(estado["pc"], i, j)
    interface.guardar_mensagem(
        estado["historico"],
        msg("Voce", nome_casa(*navio[-1]), f"[{interface.COR_AFUNDADO}] AFUNDOU o {NOMES_NAVIOS[1]}! [/]"),
    )
    pisca = {"mar": "pc", "casas": {c: ("#", interface.COR_PISCA) for c in navio}}
    efeito = interface.quadros_resultado(f"Disparando em {nome_casa(*navio[-1])}", "afundou", True)[-1][0]
    salvar_svg("afundou.svg", "Batalha Naval - navio afundado", interface.tela_jogo(estado, pisca), efeito)

    # vitoria: afunda tudo do computador
    pc = estado["pc"]
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if pc["tabuleiro"][i][j] == "N":
                atirar(pc, i, j)
    estado["rodada"] = 23
    salvar_svg(
        "vitoria.svg",
        "Batalha Naval - vitoria",
        interface.tela_final(estado, True),
        Text("Seu nome para o ranking: ", style="bold white"),
    )


# ============================================================
#  GIF: desenha cada tela com Pillow, caractere por caractere
# ============================================================
FONTE_DIR = "/usr/share/fonts/truetype/dejavu/"
TAM_FONTE = 15
FONTE = ImageFont.truetype(FONTE_DIR + "DejaVuSansMono.ttf", TAM_FONTE)
FONTE_B = ImageFont.truetype(FONTE_DIR + "DejaVuSansMono-Bold.ttf", TAM_FONTE)
CEL_L = round(FONTE.getlength("M"))
CEL_A = 19
LINHAS_TELA = 26
FUNDO = TEMA.background_color.rgb


def cor(c, padrao):
    if c is None or c.is_default:
        return padrao
    return (
        c.get_truecolor(TEMA).rgb if hasattr(c.get_truecolor(TEMA), "rgb") else tuple(c.get_truecolor(TEMA))
    )


def desenhar_png(*renderizaveis) -> Image.Image:
    console = Console(width=LARGURA, force_terminal=True, color_system="truecolor")
    linhas = console.render_lines(Group(*renderizaveis), console.options, pad=True)
    img = Image.new("RGB", (LARGURA * CEL_L + 24, LINHAS_TELA * CEL_A + 24), FUNDO)
    d = ImageDraw.Draw(img)
    frente = TEMA.foreground_color.rgb
    for y, linha in enumerate(linhas[:LINHAS_TELA]):
        x = 0
        for seg in linha:
            if seg.control:
                continue
            st = seg.style
            fg = cor(st.color if st else None, frente)
            bg = cor(st.bgcolor if st else None, None)
            fonte = FONTE_B if st and st.bold else FONTE
            for ch in seg.text:
                px, py = 12 + x * CEL_L, 12 + y * CEL_A
                if bg:
                    d.rectangle([px, py, px + CEL_L - 1, py + CEL_A - 1], fill=bg)
                if ch in "─━":
                    d.line([px, py + CEL_A // 2, px + CEL_L, py + CEL_A // 2], fill=fg)
                elif ch == "│":
                    d.line([px + CEL_L // 2, py, px + CEL_L // 2, py + CEL_A], fill=fg)
                elif ch == "█":
                    d.rectangle([px, py, px + CEL_L - 1, py + CEL_A - 1], fill=fg)
                elif ch != " ":
                    d.text((px, py + 1), ch, font=fonte, fill=fg)
                if st and st.strike:
                    d.line([px, py + CEL_A // 2, px + CEL_L, py + CEL_A // 2], fill=fg)
                x += 1
    return img


def demo_gif() -> None:
    print("GIF:")
    random.seed(11)
    quadros: list[tuple[Image.Image, int]] = []  # VETOR de (imagem, milissegundos)

    def quadro(ms, *r):
        quadros.append((desenhar_png(*r), ms))

    quadro(1600, interface.painel_menu({"nivel": "medio"}))

    estado = main.criar_estado("medio")
    frota_fixa(estado["jogador"])
    posicionar_aleatorio(estado["pc"])
    pc = estado["pc"]
    quadro(1300, interface.tabela_mar(estado["jogador"], "SUA FROTA SORTEADA", False))

    # roteiro de tiros do jogador: alguns erros e depois cacada aos navios (partida curta)
    alvos = []
    for n in range(4):
        alvos += casas_com_id(pc["ids"], n)
    aguas = [(i, j) for i in range(TAMANHO) for j in range(TAMANHO) if pc["ids"][i][j] == -1]
    random.shuffle(aguas)
    roteiro = aguas[:2] + alvos[:4] + aguas[2:3] + alvos[4:]

    for k, (i, j) in enumerate(roteiro):
        prompt = Text(f"Sua jogada (ex: C4): {nome_casa(i, j)}", style="bold white")
        quadro(500 if k < 4 else 250, interface.tela_jogo(estado), prompt)
        tipo, n = atirar(pc, i, j)
        efeitos = interface.quadros_resultado(f"Disparando em {nome_casa(i, j)}", tipo, True)
        rotulo = {"agua": "[blue]agua.[/]", "acerto": "[bold red]ACERTOU![/]"}.get(
            tipo, f"[{interface.COR_AFUNDADO}] AFUNDOU o {NOMES_NAVIOS[n]}! [/]"
        )
        interface.guardar_mensagem(estado["historico"], msg("Voce", nome_casa(i, j), rotulo))
        quadro(450, interface.tela_jogo(estado), efeitos[-1][0])
        if tipo == "afundou":
            casas = casas_com_id(pc["ids"], n)
            for aceso in (True, False, True):
                pisca = {
                    "mar": "pc",
                    "casas": {c: ("#", interface.COR_PISCA) for c in casas} if aceso else {},
                }
                quadro(150, interface.tela_jogo(estado, pisca))
        if perdeu(pc["vidas"]):
            break
        # turno do computador (nivel medio, de verdade)
        quadro(350, interface.tela_jogo(estado), Text("⠹ Computador mirando...", style="bold"))
        ci, cj = escolher_tiro_pc(estado["jogador"], estado["mem_pc"], "medio")
        tipo, n = atirar(estado["jogador"], ci, cj)
        atualizar_memoria_pc(estado["jogador"], estado["mem_pc"], (ci, cj, tipo, n))
        rotulo = {"agua": "[blue]agua.[/]", "acerto": "[bold red]ACERTOU![/]"}.get(
            tipo, f"[{interface.COR_AFUNDADO}] AFUNDOU o {NOMES_NAVIOS[n]}! [/]"
        )
        interface.guardar_mensagem(estado["historico"], msg("Computador", nome_casa(ci, cj), rotulo))
        efeitos = interface.quadros_resultado(f"Computador dispara em {nome_casa(ci, cj)}", tipo, False)
        quadro(350, interface.tela_jogo(estado), efeitos[-1][0])
        estado["rodada"] += 1

    quadro(3500, interface.tela_final(estado, True))

    imagens = [q[0] for q in quadros]
    duracoes = [q[1] for q in quadros]
    imagens = [im.convert("P", palette=Image.ADAPTIVE, colors=64) for im in imagens]
    destino = os.path.join(ASSETS, "demo.gif")
    imagens[0].save(
        destino, save_all=True, append_images=imagens[1:], duration=duracoes, loop=0, optimize=True
    )
    print(f"   demo.gif ({len(imagens)} quadros, {sum(duracoes) / 1000:.0f} s)")


# ============================================================
#  ICONE
# ============================================================
def icone() -> None:
    print("Icone:")
    T = 256
    img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8, 8, T - 8, T - 8], radius=44, fill=(14, 34, 56))
    # grade 8x8 bem fraca: o tabuleiro
    for k in range(1, 8):
        p = 8 + k * (T - 16) / 8
        d.line([p, 20, p, T - 20], fill=(30, 62, 92), width=2)
        d.line([20, p, T - 20, p], fill=(30, 62, 92), width=2)
    # casco do navio
    d.polygon([(40, 150), (216, 150), (190, 196), (66, 196)], fill=(235, 240, 245))
    # ponte e chamine
    d.rectangle([92, 112, 160, 150], fill=(235, 240, 245))
    d.rectangle([110, 84, 132, 112], fill=(255, 106, 0))
    # ondas
    for x in range(30, 230, 40):
        d.arc([x, 200, x + 40, 228], start=200, end=340, fill=(0, 200, 230), width=6)
    img.save(os.path.join(ASSETS, "icon.png"))
    img.save(
        os.path.join(ASSETS, "icon.ico"),
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print("   icon.ico, icon.png")


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    screenshots()
    demo_gif()
    icone()
