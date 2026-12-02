# Friboi × 75 LAB + Vouchtrade · Charque e Jerked Beef · Trade 2027

Apresentação em HTML do plano anual "Almoço da Semana" para a reunião de 11/12/2026 (14h) com Ana Carolina Rosa El Chacra.
O motor é o mesmo do deck Bordon v3, com o tema Friboi: palco de 1600 × 900, 28 telas, roteiro de fala em todas, versão para celular e PDF.

## Abrir

- Publicada: https://projetos.75lab.com.br/friboi-charque-trade-2027/ (repositório público caiquebecker75/friboi-charque-trade-2027, GitHub Pages na main). Para atualizar: build, commit e push.
- Apresentação: abrir `index.html` no navegador. Setas ou clique avançam; `M` abre o sumário; `N` mostra o roteiro de fala; `Home` e `End` vão para a primeira e a última tela.
- PDF: `friboi-charque-75lab-trade-2027.pdf` (45 páginas: capa com QR e link, mais uma página por aba das telas com abas).
- Celular: abaixo de 900 px as telas viram blocos empilhados, sem rolagem lateral.

## Estrutura

| Pasta | O que tem |
|---|---|
| `src/` | Fonte das telas (`s01-capa.html` a `s28-fim.html`), `shell.html`, CSS (`base`, `quem`, `telas`, `celular`) e `deck.js` |
| `assets/` | Gerado pelo build (`deck.css`, `deck.js`) e imagens: `kv/`, `pecas/` (P01 a P12, selo, balcão), `3d/` (renders Blender), `fotos/`, `prod/`, `logos/`, `clientes/`, `img/` (QR) |
| `fonte/` | Scripts: build, PDF, artes, checagens, Blender |
| `material/` | Briefing, e-mail, treinamento, KVs e o planejamento original. **Confidencial: não publicar.** |

## Editar e montar

1. Editar a tela em `src/sNN-*.html` (o cabeçalho com as marcas é o atalho `{{marcas claro|(NN)|Rótulo}}` ou `{{marcas escuro|...}}`).
2. Rodar da raiz: `python3 fonte/build.py`. Ele monta `index.html`, `assets/deck.css`, `assets/deck.js` e `versao.txt`, e avisa se houver travessão, texto provisório ou imagem faltando.
3. Conferir:
   - `node fonte/sobreposicao.mjs "file://$PWD/" <pasta>`: texto sobre texto na apresentação ao vivo, tela a tela e aba a aba.
   - `node fonte/celular.mjs "file://$PWD/index.html"`: rolagem lateral e elementos fora da tela no celular.
4. PDF: `PAGINA=index.html node fonte/gerar-pdf.mjs "file://$PWD/"`.

## Artes e 3D

- Peças P01 a P12, selo e frente do balcão: `fonte/artes.html`, fotografadas por `node fonte/artes.mjs` e convertidas para webp em `assets/pecas/`.
- Renders: `bash fonte/blender/renderizar.sh` (cena em `fonte/blender/cena.py`, texturas em `fonte/blender/tex/`). Gera cross de cuscuz, feijoada, carreteiro e recheio, gôndola e balcão de degustação, e passa tudo por `fonte/blender/webp.py`, que limpa o véu do chão e mantém só a sombra de contato.
- Telas interativas: calculadora de custo por prato (tela 16, P11) e investimento por cenário e número de lojas (tela 26).

## Fontes de dados

- IBGE, POF 2017-2018 (Tabelas 1.1 e 3.1 a 3.5, aquisição alimentar domiciliar per capita por UF) e POF 2024-2025. Planilhas em `/Volumes/hd caique becker/Mac Caique/Downloads/friboi-charque-trade-2027/ibge-pof/`.
- ANICS via Revista Mais Carne (03/06/2024); Comex Stat/MDIC, NCM 0210.20.00; IN SDA/MAPA 92/2020.
- Teoria citada nas telas: Fogg (2009), Romaniuk (2023), Sharp (2010), Wood e Neal (2007), Chandukala, Dotson e Liu (2017), Bezawada et al. (2009).
- Briefing Categoria Charque 2027, e-mail de 27/11/2026 e treinamento Friboi (pasta `material/`).

## Antes de enviar ao cliente

- [ ] Nomenclatura por região validada pela Friboi (tela 11): Charque no Nordeste, chamada "carne seca" para Jerked Beef no Sudeste.
- [ ] Números da homologação culinária (rendimento após dessalga, porção, tempo): hoje as peças P05 e P06 mostram campos, de propósito.
- [ ] Cotação real das peças, kits e estruturas (telas 13, 14, 21 e 26 usam custos de referência).
- [ ] Base de lojas, sell-out e preço para fechar o piloto de 20 pares (tela 23).
- [x] Publicada em 02/12/2026; os QRs já abrem o deck.
- [x] O `.gitignore` deixa de fora `material/`, `fonte/extraido/` e os `.png` de `assets/3d/` (o deck usa os `.webp`).
