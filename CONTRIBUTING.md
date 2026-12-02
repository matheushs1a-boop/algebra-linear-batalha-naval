# Como contribuir

Obrigado pelo interesse! Este é um projeto acadêmico. Por isso, qualquer mudança precisa manter
os **vetores e as matrizes visíveis** no código.

## Preparar o ambiente

```bash
git clone https://github.com/matheushs1a-boop/algebra-linear-batalha-naval.git
cd algebra-linear-batalha-naval
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e . -r requirements-dev.txt
```

## Antes de abrir um pull request

```bash
ruff check .          # padrão do código
ruff format .         # formatação
pytest                # todos os testes devem passar
```

O CI roda esses mesmos comandos no Linux e no Windows a cada push e pull request.

## Regras do código

- **Comentários em português**, simples, explicando o *porquê*.
- **Nada de classes complicadas** nem de bibliotecas como NumPy no lugar das listas: o tabuleiro
  continua sendo uma lista de listas, e os navios, vetores.
- Só o `tabuleiro.py` muda as matrizes. A `interface.py` só lê para desenhar.
- Funções novas têm **type hints** e **docstring**.
- Lógica nova tem **teste** em `tests/`.
- Na tela do jogo, use só caracteres de 1 coluna, sem emojis, para não desalinhar o tabuleiro.

## Mensagens de commit

Escreva em português, no imperativo, dizendo o que o commit faz:

```
Adiciona nível de dificuldade extremo
Corrige navio encostando na diagonal
```

## Publicar uma versão

1. Escreva as mudanças no `CHANGELOG.md`, numa seção `## [x.y.z] - AAAA-MM-DD`.
2. Atualize a versão em `pyproject.toml` e em `codigo/batalha_naval/__init__.py`.
3. Crie e envie a tag: `git tag vx.y.z && git push origin vx.y.z`.

O workflow de Release gera os executáveis e publica as notas tiradas do CHANGELOG.
