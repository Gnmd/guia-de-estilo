---
name: guia-de-estilo
description: Cria um guia de estilo pessoal em PDF, como o de um assessor de imagem, a partir de uma entrevista curta e de fotos da pessoa. Traz cores, caimento, looks por ocasião, clima da cidade, catálogo de peças e ordem de compra. Use sempre que alguém pedir guia de estilo, consultoria de imagem, "me ajuda a me vestir melhor", montar guarda-roupa, sugestões de looks, armário-cápsula ou coloração pessoal, para si ou para outra pessoa, mesmo sem falar em PDF.
---

# Guia de estilo

O resultado é um PDF que a pessoa abre no celular antes de se vestir ou de comprar. Ele vale pelo que tem de específico: a rotina, o clima, as peças que ela já tem e as cores que funcionam nela. Conselho que serviria para qualquer um não entra.

Escreva no idioma da pessoa. O roteiro serve para qualquer gênero, idade adulta, corpo e orçamento; não presuma nenhum deles.

## 1. Entrevista e fotos

Aproveite primeiro o que a pessoa já disse na conversa ou o que você já sabe dela, e pergunte só o que falta. Se houver uma ferramenta de perguntas em cartão, use-a em duas rodadas de até quatro perguntas; sem ela, faça as mesmas perguntas em texto. Peça as fotos já na primeira mensagem, porque é o que mais demora a chegar.

**Fotos (3 a 6):** uma do rosto, de frente, com luz natural e sem filtro; uma ou duas de corpo inteiro; as demais com roupas de que gosta ou que usa muito. Fotos de peças do armário ajudam bastante.

**Rodada 1**
1. Para quais ocasiões? (trabalho, eventos formais, dia a dia, restaurantes, treino, viagem) Várias respostas.
2. Como é o trabalho e qual a regra de roupa? Pergunte também se algo vai mudar em breve, como cargo ou cidade.
3. Em que cidade ou cidades passa a semana?
4. Que impressão quer passar? E qual quer evitar?

**Rodada 2**
5. O que já tem e gosta de usar? O que nunca usaria?
6. Quanto quer gastar e em quanto tempo?
7. Acessórios: usa relógio, óculos, joias, bolsa? Em que punho usa o relógio?
8. Tamanho do guia e autorização de imagens (abaixo).

Só se fizer sentido, pergunte também sobre altura e numeração, tecidos que incomodam, preferência por cobrir ou mostrar partes do corpo, exigências religiosas e mobilidade.

**Autorização de imagens.** Os looks com a própria pessoa são gerados em um serviço externo, como Gemini ou Canva, para onde as fotos dela são enviadas. Diga isso com o nome do serviço e espere o sim. Se as fotos forem de outra pessoa, confirme que ela concorda. Sem autorização, faça o guia só com peças, que continua bom.

**Tamanho:**

| Versão | Looks | Peças | Páginas |
|---|---|---|---|
| Enxuta (padrão) | 3 por ocasião | cerca de 30 | 12 a 17 |
| Completa | 9 por ocasião | cerca de 80 | 30 a 40 |

Se a pessoa não responder a algo, escolha o mais provável, diga qual foi a escolha e siga.

### Limites
- **Menor de idade:** não gere nem edite imagens da pessoa. Faça o guia só com peças, sem comentar o corpo.
- **Imagens geradas:** roupa do dia a dia, mantendo rosto, idade e corpo reais. Não emagreça nem embeleze: a pessoa precisa ver como fica nela. Nada revelador, uniforme ou logotipo.
- **Corpo e peso:** fale do caimento da roupa, não de defeitos do corpo. Só mencione peso se a pessoa trouxer o assunto, e só pelo efeito na ordem de compra. Se houver sinal de transtorno alimentar, não use números nem metas.
- **Foto não é diagnóstico:** cor de pele sob luz artificial engana. Apresente a leitura de cores como hipótese e ensine um teste em casa.

## 2. Análise e pesquisa

Olhe cada foto e anote contraste (cabelo, pele, olhos), temperatura aparente, formato do rosto, proporções e o que ela já veste bem. Leia `references/criterios.md` para transformar isso em cores, caimento e quantidade de peças.

Pesquise, porque muda ou varia por lugar:
- clima mês a mês das cidades (mínima e máxima médias);
- regra de roupa do trabalho ou do evento, na fonte oficial;
- preço e oferta, na região da pessoa, de qualquer produto citado por marca.

Guarde as fontes: elas vão na última página.

## 3. Planejar looks e peças antes das imagens

Monte a lista completa de peças e looks no arquivo `guia.json` (formato em `references/formato.md`; modelo em `assets/exemplo.json`). Fazer isso antes evita gerar imagem de look que depois não fecha.

- Comece pelo que a pessoa já tem.
- Toda peça entra em **pelo menos dois looks**. O script confere. Peça de um look só é dinheiro parado: troque-a ou crie outra combinação.
- Marque cada peça como `tem`, etapa `1` a `4` ou `opcional`. A etapa 1 cobre a ocasião mais frequente e urgente. Peça cara e de ajuste difícil vai por último, ainda mais se o corpo estiver mudando.
- Dê a cada look uma situação ou faixa de temperatura, para a pessoa saber quando usar.

Rode a conferência, que não precisa de imagens:

```bash
python scripts/montar_guia.py guia.json --conferir
```

## 4. Imagens

Leia `references/imagens.md` antes de gerar. Ele traz os pedidos que funcionaram, como capturar o resultado e o que fazer quando a cota acaba.

1. **Looks:** três por imagem, corpo inteiro, mesmo fundo em todas. Mostre a primeira à pessoa e pergunte se ela se reconhece antes de gerar o resto. É barato corrigir uma e caro corrigir dezoito.
2. **Peças:** folhas de 8 ou 12 itens em grade, recortadas com:
   ```bash
   python scripts/recortar_pecas.py folha.png --grade 4x3 --nomes camisa_azul,calca_cinza,... --saida pecas/
   ```
3. **Capa:** uma imagem vertical da pessoa em um ambiente dela.

Depois de cada imagem, compare com o que você pediu. O gerador troca sapato, tom e lado do corpo. Corrija a legenda e a lista de peças para o que **aparece**, ou gere de novo.

Sem serviço de imagem disponível, siga assim mesmo: dê a cada peça uma `cor`, e o script desenha amostras no lugar das fotos.

## 5. Montar e revisar

```bash
python scripts/montar_guia.py guia.json --saida "Guia de estilo - Nome.pdf"
```

O script numera os looks e gera sozinho as páginas de compras, de rendimento ("quantos looks cada etapa libera") e o catálogo. Ele avisa quando falta imagem, quando uma peça tem menos de dois looks e quando o texto passa da página.

Ordem que funciona: capa, direção e semana vestida, cores, caimento, looks por ocasião, acessórios, clima, compras, combinações extras, rendimento, catálogo, acabamento e fontes.

Converta as páginas em imagem e olhe todas. Confira:
- a legenda descreve o que está na foto;
- os números de look citados no texto batem;
- nenhum conselho contradiz outro, como uma cor "a evitar" que aparece em um look sem ressalva;
- o texto se lê no celular.

## 6. Entregar

Envie o PDF e diga em poucas linhas: a linha de estilo escolhida, a primeira compra, um look possível hoje com o que a pessoa já tem e o que ela precisa confirmar. Avise que as imagens são geradas e mostram cor e proporção, não o caimento real.

Seja honesto sobre compras: na versão completa, a maioria das peças é opcional. Termine perguntando quais looks a pessoa não usaria, pelos números, e ajuste as peças e a lista de compras junto.
