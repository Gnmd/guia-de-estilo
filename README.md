# Guia de estilo

Uma skill para o Claude que faz o trabalho de um assessor de imagem. Ela entrevista a pessoa, analisa algumas fotos e entrega um guia de estilo em PDF.

![Páginas do guia de exemplo](exemplo/previa.png)

*Exemplo fictício, com amostras de cor no lugar das fotos. [Veja o PDF completo](exemplo/guia-exemplo.pdf).*

## O que vem no guia

- Cores que funcionam perto do rosto e caimento de cada peça
- Looks numerados para trabalho, eventos, dia a dia, restaurantes e treino
- O clima da sua cidade, mês a mês
- Lista de compras em etapas, com quantos looks cada etapa libera
- Catálogo em que toda peça entra em pelo menos dois looks

## Como instalar

1. Baixe o arquivo [`guia-de-estilo.zip`](https://github.com/Gnmd/guia-de-estilo/raw/main/guia-de-estilo.zip). Não descompacte.
2. No Claude, abra [Customize > Skills](https://claude.ai/customize/skills), clique em **+**, depois em **Create skill** e em **Upload a skill**.
3. Envie o arquivo e deixe a skill ativada.

A execução de código precisa estar ligada nas configurações. Os menus mudam de tempos em tempos; se não achar, veja a [página de ajuda](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

No Claude Code, copie a pasta `guia-de-estilo` para `~/.claude/skills/`.

## Como usar

Em um chat novo, escreva algo como:

> Quero um guia de estilo para mim.

O Claude pede de 3 a 6 fotos e faz duas rodadas curtas de perguntas. Ajudam muito: uma foto do rosto com luz natural, uma de corpo inteiro e algumas com roupas de que você gosta.

## Imagens e privacidade

- Para mostrar os looks em você, o Claude usa um serviço de imagem que você tenha, como Gemini (pela extensão Claude in Chrome) ou Canva. **Suas fotos são enviadas a esse serviço**, e a skill orienta o Claude a pedir sua autorização antes.
- Sem serviço de imagem, o guia sai com amostras de cor.
- A skill orienta o Claude a não gerar imagens de menores de idade e a não alterar rosto nem corpo.
- As imagens mostram cor e proporção, não o caimento real da roupa.

## O que há na pasta

| Arquivo | Para quê |
|---|---|
| `SKILL.md` | O roteiro que o Claude segue |
| `references/` | Critérios de estilo, pedidos de imagem e formato dos dados |
| `scripts/montar_guia.py` | Confere os looks e monta o PDF |
| `scripts/recortar_pecas.py` | Recorta as folhas de peças |
| `assets/exemplo.json` | Guia fictício de exemplo |

Feito por Gabriel Melo com o Claude.
