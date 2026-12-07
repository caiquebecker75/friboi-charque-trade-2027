# Friboi × 75 LAB · Charque e Jerked Beef · Trade 2027

Apresentação em HTML do plano anual "Almoço da Semana" para a reunião de 11/12/2026 (14h) com Ana Carolina Rosa El Chacra.
Versão 3 (02/12/2026): 32 telas, uma ideia por tela, sem abas e sem anexo, com entrada animada por elemento, ícones, conectores e infográficos animados. Em 03/12/2026 entraram 16 telas de PDV 3D depois do Enxoval (abertura com as 15 peças e uma tela por peça só com o render e o nome) e o capítulo 5 · Engenharia com 8 telas (fonte única, vistas explodidas, folhas cotadas, verificação estrutural, insumos comuns, produção por processo e reuso); a Execução passou a ser o capítulo 6. Ainda em 03/12/2026, a pedido do Caique, o deck passou a seguir esta ordem (26 telas, sem limite fixo): capa, desafio atual, dados de mercado, comportamento do consumidor e oportunidade, as 4 ativações e o porquê (sem imagem de peça), os 7 pontos de contato da loja e o porquê, key visual, as 15 peças em 3D (uma por tela, com a tag da ativação e do ponto de contato), engenharia (uma peça mostrada, vantagens e escala), calendário de ativações, cronograma de implementação e encerramento. Em 07/12/2026, pedidos da gerência de canal Friboi, entraram 4 telas (30 no total): mecânicas no lugar do compre e ganhe (pack virtual, combo, delivery da rede, cross entre marcas e cross com a feijoada Bordon), onde cada mecânica entra no ano, preço do projeto 75 LAB (horas médias do Ariuno × valor-hora médio + impostos do Simples) e custo de produção (preço por peça, kit por tipo de loja, piloto e escala). As duas de valores são geradas por `fonte/valores-telas.py`: todas as premissas (horas, valor-hora, alíquota, kits, piloto e escala) ficam nas constantes do começo do arquivo. Piloto, investimento antigo, decisões e as demais telas antigas ficam em `src/_fora/`. Motor do deck Bordon v3 com tema Friboi: palco de 1600 × 900, roteiro de fala em todas, celular e PDF. A versão 1 (densa, com abas e renders) está em `v1/` e publicada em /v1/.

## Abrir

- Publicada: https://projetos.75lab.com.br/friboi-charque-trade-2027/ (repositório público caiquebecker75/friboi-charque-trade-2027, GitHub Pages na main). Para atualizar: build, commit e push.
- Apresentação: abrir `index.html` no navegador. Setas ou clique avançam; `M` abre o sumário; `N` mostra o roteiro de fala; `Home` e `End` vão para a primeira e a última tela.
- PDF: `friboi-charque-75lab-trade-2027.pdf` (31 páginas: capa com QR e link, mais uma por tela).
- Algumas telas revelam blocos por clique (seta ou espaço); o contador mostra pontos enquanto falta bloco.
- Celular: abaixo de 900 px as telas viram blocos empilhados, sem rolagem lateral.

## Estrutura

| Pasta | O que tem |
|---|---|
| `src/` | Fonte das telas (`s01-capa.html` a `s28-fim.html`, ); `src/_fora/` guarda telas fora do build (o build só lê `src/s[0-9]*.html`), `shell.html` (com a biblioteca de ícones `#i-*`), CSS (`base`, `quem`, `telas`, `v2*`, `v3`, `celular`) e `deck.js` |
| `briefing/` | Briefing de criação para o time (24 telas, mesmo motor do deck): fonte em `briefing/src/` (`b01` a `b24` e `b.css`), montado por `fonte/build-briefing.py` em `briefing/index.html`; PDF em `briefing/friboi-briefing-criacao-trade-2027.pdf` (25 páginas). Ainda não publicado |
| `qr/` | Páginas reais dos QR: `qr/` (consumidor: dessalga rápida, receitas por região, rendimento, próxima receita) e `qr/promotor/` (check-in, checklist de peças, gôndola, degustação, foto, nota de execução, histórico e CSV). Protótipos: os registros ficam no aparelho |
| `assets/` | Gerado pelo build (`deck.css`, `deck.js`) e imagens: `kv/`, `pecas/` (P01 a P12, selo, balcão), `3d/` (renders Blender), `fotos/`, `prod/`, `logos/`, `clientes/`, `img/` (QR) |
| `fonte/` | Scripts: build, PDF, artes, checagens, Blender |
| `src/s21d-eng-1.html`, `src/v6-eng.css` | Capítulo Engenharia (1 tela, função `ec`), gerado por `python3 fonte/engenharia-telas.py` (rodar depois de `fonte/pdv-telas.py`). Todo número sai de `pdv3d/engenharia` (lista de materiais, verificações, tiragem); não editar à mão |
| `src/s21c-pdv-NN-<código>.html`, `src/v7-ativ.css`, `src/v8-ordem.css`, `assets/pdv/` | Telas de PDV 3D (uma por peça, com a tag da ativação e do ponto de contato); a ativação e o lugar na loja de cada peça estão em `ATIV`, `ZONAS` e `TOQUE` de `fonte/pdv-telas.py` (`SEM_IMAGENS=1` regera só as telas), geradas por `python3 fonte/pdv-telas.py` a partir de `pdv3d/` (renders no formato da tela em `pdv3d/renders/deck/`, feitos por `pdv3d/blender/deck.sh`; folhas e dados de engenharia). O script também renumera os cabeçalhos (NN). Não editar as telas à mão: mudar `fonte/pdv-telas.py` e rodar de novo |
| `material/` | Briefing, e-mail, treinamento, KVs e o planejamento original. **Confidencial: não publicar.** |

## Editar e montar

1. Editar a tela em `src/sNN-*.html` (o cabeçalho com as marcas é o atalho `{{marcas claro|(NN)|Rótulo}}` ou `{{marcas escuro|...}}`).
2. Rodar da raiz: `python3 fonte/build.py`. Ele monta `index.html`, `assets/deck.css`, `assets/deck.js` e `versao.txt`, e avisa se houver travessão, texto provisório ou imagem faltando.
3. Conferir:
   - `node fonte/sobreposicao.mjs "file://$PWD/" <pasta>`: texto sobre texto na apresentação ao vivo, tela a tela e aba a aba.
   - `node fonte/celular.mjs "file://$PWD/index.html"`: rolagem lateral e elementos fora da tela no celular.
4. PDF: `PAGINA=index.html node fonte/gerar-pdf.mjs "file://$PWD/"`.
5. Briefing de criação: depois do build do deck (usa `assets/deck.css`), rodar `python3 fonte/build-briefing.py`. Checar com `node fonte/legivel.mjs "file://$PWD/briefing/index.html"` e `node fonte/celular.mjs` no mesmo endereço. PDF: `PAGINA=index.html node fonte/gerar-pdf.mjs "file://$PWD/briefing/" "$PWD/briefing/friboi-briefing-criacao-trade-2027.pdf"` (a capa é `briefing/pdf-capa.html`).

## Imagens 3D nas telas

Desde 03/12/2026 os espaços que estavam tracejados têm imagem 3D da 75 LAB, gerada por `python3 fonte/vagas-3d.py` a partir de `pdv3d/renders/` (estilo em `src/v5-3d.css`):

| Tela | Imagem |
|---|---|
| 16 · Ativação 1 | Balcão de degustação H1 revisão R01 (`assets/3d/h1-ativacao.webp`): montantes por fora do tampo e testeira com borda a 2,0 m, para não atrapalhar a promotora |
| 17 · Ativação 2 | 4 cestos cross com placa de receita: cuscuz, feijoada, carreteiro, recheios (`assets/3d/cross-*.webp`) |
| 23 · Na loja | Loja ilustrativa em 3D com pinos das peças (`assets/3d/loja.webp`, feita por `pdv3d/blender/loja.py`) |
| 24 · Gôndola | Gôndola com o kit leve (`assets/3d/gondola-kit.webp`) |

Todas as peças saem sem fundo (PNG transparente com sombra de contato, `SEMFUNDO=1` padrão em `pdv3d/blender/rodar.py`); o ciclorama off-white fica como opção com `SEMFUNDO=0`. Nas telas `src/_fora/s18-pecas.html` entram as artes 75 LAB (etiqueta e ficha de porção com o preço de exemplo R$ 34,90).

O selo da plataforma "Almoço da Semana" (`assets/pecas/arte-selo.webp`) continua no deck como assinatura provisória. Os renders e artes da versão 1 seguem em `assets/3d/` e `assets/pecas/`, e os scripts em `fonte/blender/` e `fonte/artes.*`, só como referência.

## Padrão visual da versão 2

- `src/v2.css`: componentes (`.v-corpo`, `.v-tres`, `.v-linha`, `.v-num`, `.v-conta`, `.v-vaga`, `.v-loc`, `.v-anexo`, `.v-tb`), movimento (`data-a="sobe|esq|dir|zoom|cortina|risca"` com `--d`, `.v-ken`, `.v-desenha`, `.v-cresce-h/w`) e mínimos de legibilidade. Carrega por último.
- `src/v2-como.css`, `src/v2-enx.css` e `src/v2-exec.css`: telas de ativação, enxoval e execução.
- `src/v3.css`: telas de 02/12 (pilares, varejo real, 360, dessalga rápida, peças por canal, calendário de ações, dois QR) e os conectores animados (`.v-fluxo`, `.pulso`).
- Numeração dos cabeçalhos: depois de inserir ou tirar tela, renumerar em ordem de arquivo a partir de `s03` (01, 02, ...).
- `node fonte/legivel.mjs "file://$PWD/index.html"`: confere texto abaixo de 13 px e contraste abaixo de 4,5:1 em todas as telas.
- Fonte das telas da versão 1: `fonte/v1-src/`.

## Fontes de dados

- IBGE, POF 2017-2018 (Tabelas 1.1 e 3.1 a 3.5, aquisição alimentar domiciliar per capita por UF) e POF 2024-2025. Planilhas em `/Volumes/hd caique becker/Mac Caique/Downloads/friboi-charque-trade-2027/ibge-pof/`.
- ANICS via Revista Mais Carne (03/06/2024); Comex Stat/MDIC, NCM 0210.20.00; IN SDA/MAPA 92/2020.
- Teoria citada nas telas: Fogg (2009), Romaniuk (2023), Sharp (2010), Wood e Neal (2007), Chandukala, Dotson e Liu (2017), Bezawada et al. (2009).
- Fotos de varejo (`src/_fora/s05b-varejo.html`): Wikimedia Commons; autores, licenças e o recorte da foto 5 em `assets/fotos/campo/creditos.json`.
- Briefing Categoria Charque 2027, e-mail de 27/11/2026 e treinamento Friboi (pasta `material/`).

## Antes de enviar ao cliente

- [ ] Nomenclatura por região validada pela Friboi (`src/_fora/s11-nomenclatura.html`): Charque no Nordeste, chamada "carne seca" para Jerked Beef no Sudeste.
- [ ] Confirmar com a área técnica Friboi os números de preparo, hoje tirados das receitas da própria Friboi (3 fervuras de 5 a 10 min trocando a água; 12 h de molho com troca a cada 3 h; 500 g para 4 pratos) e de rendimentos de receita (feijoada 10, cuscuz 7, carreteiro 6, escondidinho 5 porções). Preço de exemplo R$ 34,90 (mediana de 4 lojas online em 03/12/2026: R$ 34,54; Atacadão R$ 28,90). Uma receita Friboi diz que o Jerked Beef Dianteiro dispensa dessalga e outras pedem 8 a 12 h: alinhar a mensagem.
- [ ] Cotação real das peças, kits e estruturas (`src/_fora/s26-investimento.html` usa custos de referência; o enxoval em `src/_fora/` usa quantidades de referência).
- [ ] Metragem de gôndola, SKUs foco e compradores por semana por canal (telas de canais e gôndola, hoje em `src/_fora/`) confirmados com a base de lojas.
- [ ] Base de lojas, sell-out e preço para fechar o piloto de 20 pares (`src/_fora/s23-piloto.html` e tela de cronograma).
- [ ] Fotos de visita de campo da equipe para a tela de varejo real, hoje fora do deck (hoje com fotos de varejo de acervo aberto, com crédito).
- [x] Publicada em 02/12/2026; os QRs já abrem o deck.
- [x] O `.gitignore` deixa de fora `material/`, `fonte/extraido/` e os `.png` de `assets/3d/` (o deck usa os `.webp`).
