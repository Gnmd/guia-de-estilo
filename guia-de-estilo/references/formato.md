# Formato do guia.json

Os caminhos de imagem são relativos ao próprio arquivo. Textos aceitam `**negrito**` e `[texto](link)`. `assets/exemplo.json` é um guia pequeno e completo, bom ponto de partida.

## Raiz
| Campo | O que é |
|---|---|
| `nome`, `titulo`, `subtitulo` | capa e rodapé |
| `capa` | imagem vertical (opcional) |
| `pasta_pecas` | onde estão os recortes; o arquivo é `<chave>.jpg` |
| `pecas` | dicionário de peças, na ordem do catálogo |
| `etapas` | `{"1": {"titulo", "quando", "texto"}, ...}` |
| `equivalentes` | `{"cinto_escuro": "cinto"}`: a segunda substitui a primeira na conta de rendimento |
| `extras` | até 6 chaves opcionais em destaque; sem o campo, o script escolhe as que liberam mais looks |
| `nao_comprar` | lista de frases |
| `paginas` | lista, na ordem do PDF |

## Peça
```json
"camisa_azul": {"nome": "Camisa azul-clara", "grupo": "Camisas", "situacao": "1", "cor": "#b9cfe8", "nota": "oxford"}
```
`situacao`: `tem`, `1`, `2`, `3`, `4` ou `opcional`. `cor` desenha uma amostra quando não há foto. Para relógio, óculos e afins, que não aparecem nas listas dos looks, use `"sugestao": [3, 7, 12]` com os números dos looks com que combinam.

## Tipos de página
**`texto`**: `titulo`, `lead`, `blocos`. Cada bloco usa uma destas chaves, com `h3` opcional:
`p` (texto ou lista de parágrafos), `lista`, `tabela` (`{"colunas": [], "linhas": [[]]}`), `cores` (`[["#1d2f4f", "Azul-marinho", "principal"]]`), `foto` (com `p` ao lado), `clima` (`{"Cidade": [[min, max], ... 12 meses]}`, até duas cidades) e `pequeno` (notas e fontes).

**`looks`**: `titulo`, `lead`, `imagem`, `looks` (até 3), `rodape`. Cada look:
```json
{"nome": "O padrão", "quando": "18 a 27 °C", "texto": "Camisa azul, chino e derby.", "dica": "O sapato você já tem.", "pecas": ["camisa_azul", "chino", "derby"]}
```
Sem `imagem`, a página mostra as peças de cada look.

**`combinacoes`**: `titulo`, `lead`, `looks` com `nome`, `texto` e `pecas`. Até 6 por página, com até 5 peças cada. Continua a numeração.

**`produtos`**: `titulo`, `lead`, `imagem`, `itens` (até 3, com `nome`, `quando` para o preço, `texto`, `dica`), `rodape`. Não entra na numeração.

**`compras`**, **`rendimento`**, **`catalogo`**: só o tipo; o conteúdo é gerado. `compras` aceita `lead`.

Para citar outro look no texto, use o número final. Ele aparece com `--conferir`.
