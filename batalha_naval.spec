# -*- mode: python ; coding: utf-8 -*-
# Configuracao do PyInstaller: gera UM arquivo executavel (--onefile) com o icone.
#   pyinstaller batalha_naval.spec
# O resultado fica em dist/ (batalha-naval no Linux, batalha-naval.exe no Windows).

from PyInstaller.utils.hooks import collect_submodules

a = Analysis(
    ["codigo/batalha_naval/__main__.py"],
    pathex=["codigo"],
    binaries=[],
    datas=[],
    hiddenimports=collect_submodules("rich"),  # a rich carrega alguns modulos so na hora
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="batalha-naval",
    icon="assets/icon.ico",
    console=True,  # jogo de terminal
    debug=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
)
