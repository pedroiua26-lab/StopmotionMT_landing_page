# Imagens de atalhos do teclado

Cada idioma gera quatro imagens: Animação e Fotografia, coloridas e para imprimir (preto e branco).

## Atualizar as imagens
1. Mude o texto em `textos/pt-br.json` (ou no idioma desejado).
2. Dê dois cliques em `Gerar imagens.command`. As imagens saem na pasta `atalhos-teclado`, por cima das antigas.

Precisa do Google Chrome e de internet (para as letras do site).

## Criar um idioma novo
1. Copie `textos/pt-br.json` com o nome do idioma, por exemplo `textos/en.json`.
2. Traduza só o que está à direita dos dois-pontos. Mude também `arquivo_animacao`, `arquivo_fotografia` e `arquivo_imprimir`, que são os nomes das imagens.
3. Gere as imagens. Se um texto não couber ou faltar, o gerador avisa qual é.

No texto, `\n` muda de linha e `{/}` desenha a tecla /. Em `segurar` fica o que a tecla faz ao ser pressionada por 1 segundo; vazio não mostra nada. Em `modo`, `{}` marca onde entra o nome do modo (inglês: `{} Mode`); sem ele, o nome vem depois.

## O que é cada arquivo
- `textos/`: os textos, um arquivo por idioma.
- `gerar.py`: o gerador. As cores estão em `CSS` (colorida) e `CSS_PB` (para imprimir).
- `icones_app.json`: os desenhos dos ícones do app.
- `extrair_icones.py`: refaz os ícones, só se o app trocar algum.
