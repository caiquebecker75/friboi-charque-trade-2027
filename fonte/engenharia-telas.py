#!/usr/bin/env python3
# Capítulo 5 · Engenharia (pedido do Caique, 03/12/2026): a engenharia saiu das telas de peça e ganhou capítulo próprio,
# com o que ela entrega e como otimiza a produção. Todo número sai de pdv3d/engenharia (dados.py, resultados.json,
# precos_referencia.csv): nada digitado à mão. Grava src/s21d-eng-*.html e renumera os cabeçalhos.
# Rodar da raiz depois de fonte/pdv-telas.py: python3 fonte/engenharia-telas.py && python3 fonte/build.py
import json, pathlib, re, sys, collections, importlib.util
from PIL import Image

R = pathlib.Path(__file__).resolve().parent.parent
PD = R / 'pdv3d'
sys.path.insert(0, str(PD / 'engenharia'))
import dados as D

_spec = importlib.util.spec_from_file_location('pdvt', R / 'fonte' / 'pdv-telas.py')
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

RES = json.load(open(PD / 'engenharia' / 'resultados.json'))
ORD = D.ORDEM
NOME = {p: T.CURTO[p][0] for p in ORD}
GRUPO = T.GRUPO


def mil(n):
    return f'{n:,.0f}'.replace(',', '.')


def dec(x, c=1):
    return f'{x:.{c}f}'.replace('.', ',')


# ------------------------------------------------------------------ números (todos calculados aqui)
COMP = {p: D.PECAS[p]['componentes'] for p in ORD}
N_COMP = sum(len(c) for c in COMP.values())
VER = [(p, t, x, ok) for p in ORD for t, x, ok in RES[p]['verif']]
N_OK = sum(1 for v in VER if v[3] is True)
N_REP = sum(1 for v in VER if v[3] is False)
N_REG = sum(1 for v in VER if v[3] is None)
TIRAGEM = sum(RES[p]['tiragem'] for p in ORD)

USO = collections.defaultdict(set)
for p in ORD:
    for c in COMP[p]:
        for k, q in c[7]:
            USO[k].add(p)

# chapas inteiras na tiragem de referência (já com o aproveitamento estimado de base.APROV)
CH = collections.defaultdict(float)
for p in ORD:
    for c in COMP[p]:
        for k, q in c[7]:
            if k.startswith('chapa_'):
                CH[k.rsplit('_', 1)[1]] += q * c[2] * RES[p]['tiragem']
CH_TOT = sum(CH.values())
CH_MDF, CH_1x2 = CH['1830x2750'], CH['1000x2000']
CH_2F = (CH_MDF + CH_1x2) / CH_TOT


def impresso(c):
    return 'impress' in (c[5] + c[1]).lower() or 'adesivo' in c[1].lower()


MH = [p for p in ORD if p[0] in 'MH']
MH_COMP = sum(len(COMP[p]) for p in MH)
MH_IMP = sum(1 for p in MH for c in COMP[p] if impresso(c))

TOMB = {}
for p, t, x, ok in VER:
    if t == 'Tombamento (pior caso)':
        TOMB[p] = float(re.search(r'Tomba a ([\d.]+)', x).group(1))

R00 = [p for p, t, x, ok in VER if t.startswith('Flecha: mesma prateleira em MDF 15')]
MONT = {}
for p, t, x, ok in VER:
    if t == 'Por que os montantes':
        m = re.search(r'fluência de ([\d,]+) mm contra ([\d,]+) mm', x)
        MONT[p] = (m.group(1), m.group(2))
DESMONTA = [p for p, t, x, ok in VER if t.startswith('Desmontável')]
N_MINIFIX = len(USO['un_minifix'])

CATS = [('Tombamento a 10°, vazia e no pior caso de carga', ('Tombamento',)),
        ('Flecha de prateleira, com fluência do MDF', ('Flecha', 'Por que os montantes', 'Fundo do cesto', 'Piso do degrau')),
        ('Fitas VHB, encaixes e fixações', ('VHB', 'Encaixe', 'Gancho', 'Minifix', 'Fixação', 'Sarrafo', 'Apoio', 'Luva', 'Pescoço', 'Braço')),
        ('Empurrão, puxão e giro', ('Empurrão', 'Puxão', 'Giro', 'Rolamento', 'Torção', 'Pino', 'Esferas', 'Curso', 'Tampa')),
        ('Elétrica 12 V e consumo de luz', ('Elétrica', 'Consumo')),
        ('Frente de produto e preço livres', ('Frente', 'Informações'))]


def cat_n(chaves):
    return sum(1 for p, t, x, ok in VER if ok is True and t.startswith(chaves))


# ------------------------------------------------------------------ telas
def marcas(rot, tema='claro'):
    return f'{{{{marcas {tema}|(00)|{rot}}}}}'


def sec(classe, titulo, rot, corpo, fonte, roteiro, tema='papel'):
    t = 'escuro' if tema == 'escuro' else 'claro'
    return f'''
  <section class="tela {tema} v eng {classe}" data-parte="5" data-titulo="{titulo}" data-capitulo="5 · Engenharia">
    {marcas(rot, t)}
    <div class="v-corpo">{corpo}
    </div>
    <p class="fonte">{fonte}</p>
    <aside class="roteiro" hidden>{roteiro}</aside>
  </section>
'''


def e0():
    corpo = f'''
      <div class="topo"><span class="rot" data-a="sobe">Engenharia inteligente</span><h2 data-a="cortina" style="--d:1">Do 3D para a fábrica, <em>sem redesenhar nada.</em></h2></div>
      <p class="sub" data-a="sobe" style="--d:2">Cada peça nasce num modelo só. Dele saem a vista explodida, a folha cotada, a faca de corte, a lista de materiais e as contas de estrutura. A fábrica orça e produz pelo mesmo arquivo.</p>
      <div class="v-tres quatro eng0-n">
        <div data-a="sobe" style="--d:3"><span class="n">{len(ORD)}</span><h3>Peças modeladas</h3><p>5 leves, 5 médias e 5 pesadas</p></div>
        <div data-a="sobe" style="--d:4"><span class="n">{N_COMP}</span><h3>Componentes</h3><p>cada um com material, medida, processo e massa</p></div>
        <div data-a="sobe" style="--d:5"><span class="n">{N_OK}</span><h3>Contas aprovadas</h3><p>flecha, tombamento, encaixe e elétrica; {N_REP if N_REP else "nenhuma"} reprovada</p></div>
        <div data-a="sobe" style="--d:6"><span class="n">{mil(TIRAGEM)}</span><h3>Peças na tiragem</h3><p>de referência, das {mil(RES["L3"]["tiragem"])} sanfonas às 10 de cada pesada</p></div>
      </div>'''
    return sec('eng0 cap', 'Engenharia inteligente', 'Engenharia', corpo,
               'Fonte: engenharia 75 LAB das 15 peças (modelos em Blender, lista de materiais, verificação estrutural e facas DXF), 03/12/2026. Tiragem de referência para cotação.',
               f'Este capítulo é a engenharia por trás das peças. Cada uma das quinze peças nasce num modelo só, e dele sai tudo o que a fábrica precisa: vista explodida, folha cotada, faca de corte, lista de materiais e as contas de estrutura. São {N_COMP} componentes, cada um com material, medida, processo e massa, e {N_OK} contas aprovadas, sem nenhuma reprovada. Nas próximas telas, o que isso entrega e como deixa a produção mais barata e mais rápida.',
               'escuro')


def e1():
    dk = PD / 'renders' / 'deck'
    T.webp(T.heroi(Image.open(dk / 'H1.png'), 800, 1000), 'eng-h1-modelo.webp', q=86)
    T.webp(T.heroi(Image.open(dk / 'H1-exp.png'), 800, 1000), 'eng-h1-exp.webp', q=86)
    h1 = len(COMP['H1'])
    folha = 'A2' if Image.open(PD / 'engenharia' / 'folhas' / 'H1-folha.png').width > 4000 else 'A3'
    cards = [
        ('assets/pdv/eng-h1-modelo.webp', 'assets/pdv/H1.webp', 'Modelo 3D', 'medida real de cada componente', ''),
        ('assets/pdv/eng-h1-exp.webp', 'assets/pdv/H1-exp.webp', 'Vista explodida', 'como monta, peça a peça', ''),
        ('assets/pdv/H1-vis.webp', 'assets/pdv/H1-folha.webp', 'Folha cotada', f'1º diedro, NBR 10067, folha {folha}', ' branco'),
        ('assets/pdv/eng-faca.webp', None, 'Faca de corte', 'DXF por camada: corte, dobra e furo', ' branco'),
    ]
    html = ''
    for i, (src, amp, tit, sub, cls) in enumerate(cards):
        a = f' data-amplia="{amp}"' if amp else ' data-amplia'
        html += (f'<figure class="eng1-c{cls}" data-a="sobe" style="--d:{2 + i};flex:{(1, 1.15, 1.6, 1.2)[i]}"><div class="eng1-im"><img src="{src}"{a} alt="{tit} do balcão de degustação" loading="lazy"></div>'
                 f'<figcaption><b>{tit}</b>{sub}</figcaption></figure><i class="eng1-seta" data-a="sobe" style="--d:{2 + i}"></i>')
    html += (f'<figure class="eng1-c lista" data-a="sobe" style="--d:6;flex:.85"><div class="eng1-im"><span class="eng1-n">{h1}</span><span class="eng1-l">componentes</span>'
             f'<ul><li>material</li><li>medida</li><li>processo</li><li>massa</li><li>custo de referência</li></ul></div>'
             f'<figcaption><b>Lista de materiais</b>planilha para cotar com a fábrica</figcaption></figure>')
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Fonte única</span><h2 data-a="sobe" style="--d:1">Um modelo, <em>todos os documentos.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Mudou a peça, muda tudo junto. Quando a testeira do balcão subiu para liberar a promotora, modelo, folha, faca e contas foram refeitos no mesmo dia.</p></div>
      <div class="eng1-g">{html}</div>'''
    return sec('eng1', 'Um modelo, todos os documentos', 'Engenharia', corpo,
               'Exemplo: balcão de degustação, revisão R01 de 03/12/2026 (montantes por fora do tampo e testeira com borda a 2,0 m). Desenho técnico pelas NBR 10067, 10068 e 10126; facas em DXF R2018.',
               f'Um exemplo, o balcão de degustação. O modelo 3D tem a medida real de cada componente. Dele sai a vista explodida, que mostra como a peça monta; a folha cotada, no padrão de desenho técnico; a faca de corte em DXF, que vai direto para a máquina; e a lista de materiais com os {h1} componentes. Quando percebemos que a testeira atrapalhava a promotora, subimos a testeira e levamos os montantes para fora do tampo. Folha, faca e contas foram refeitas no mesmo dia, sem ninguém redesenhar nada à mão.')


def grade(img, amp, legenda, classe):
    linhas = []
    d = 2
    for g, nome in GRUPO.items():
        cel = []
        for p in [c for c in ORD if c[0] == g]:
            i = img(p)
            a = amp(p)
            cel.append(f'<figure data-a="zoom" style="--d:{d}"><div class="eng-gim"><img src="{i}" data-amplia="{a}" alt="{NOME[p]}" loading="lazy"></div>'
                       f'<figcaption>{NOME[p]}{legenda(p)}</figcaption></figure>')
            d += 1
        linhas.append(f'<div class="eng-gl"><h3 data-a="esq" style="--d:{2 + len(linhas)}">{nome}</h3>{"".join(cel)}</div>')
    return f'<div class="eng-grade {classe}">{"".join(linhas)}</div>'


def e2():
    for p in ORD:
        f = PD / 'renders' / 'deck' / f'{p}-exp.png'
        if f.exists():
            T.webp(T.heroi(Image.open(f), 800, 600), f'{p}-exp-g.webp', q=84)
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Montagem</span><h2 data-a="sobe" style="--d:1">Vista explodida: <em>como cada peça monta.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Encaixe, minifix, cavilha e fita estrutural no lugar certo. Clique para ampliar.</p></div>
      {grade(lambda p: f"assets/pdv/{p}-exp-g.webp", lambda p: f"assets/pdv/{p}-exp.webp", lambda p: "", "exp")}'''
    return sec('eng2', 'Vistas explodidas das 15 peças', 'Engenharia · montagem', corpo,
               'Fonte: modelos 3D 75 LAB; vistas explodidas renderizadas do mesmo modelo das telas de peça.',
               'Aqui estão as quinze peças abertas, na ordem em que montam. A vista explodida sai do mesmo modelo do render: mostra cada encaixe, minifix, cavilha e fita estrutural no lugar certo. É a página que o montador da fábrica e o instalador na loja seguem.')


def e3():
    def leg(p):
        w = Image.open(PD / 'engenharia' / 'folhas' / f'{p}-folha.png').width
        return f'<small>folha {"A2" if w > 4000 else "A3"}</small>'
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Desenho técnico</span><h2 data-a="sobe" style="--d:1">Folhas cotadas, <em>prontas para orçar.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Três vistas cotadas, lista de peças e carimbo em cada folha. Clique para abrir a folha inteira.</p></div>
      {grade(lambda p: f"assets/pdv/{p}-vis.webp", lambda p: f"assets/pdv/{p}-folha.webp", leg, "vis")}'''
    return sec('eng3', 'Folhas técnicas das 15 peças', 'Engenharia · folhas', corpo,
               'Fonte: folhas técnicas 75 LAB no 1º diedro (NBR 10067), formatos NBR 10068, cotagem NBR 10126. Medidas em mm.',
               'Cada peça tem a sua folha técnica: três vistas cotadas, lista de peças e carimbo, no padrão de desenho brasileiro. É com essa folha que a fábrica orça e produz sem ligar para perguntar medida. Dá para abrir qualquer uma aqui mesmo, em tamanho de folha.')


def e4():
    cats = ''.join(f'<li data-a="esq" style="--d:{3 + i}"><b>{cat_n(ch)}</b>{nome}</li>' for i, (nome, ch) in enumerate(CATS))
    mx = 60
    barras = ''
    for i, p in enumerate(sorted(TOMB, key=lambda k: TOMB[k])):
        a = TOMB[p]
        barras += (f'<div class="eng4-b" data-a="esq" style="--d:{3 + i * .4:.1f}"><span>{NOME[p]}</span><i><em style="width:{a / mx * 100:.1f}%"></em><s style="left:{10 / mx * 100:.1f}%"></s></i><b>{dec(a, 0)}°</b></div>')
    mt = MONT.get('M4')
    corpo = f'''
      <div class="topo"><span class="rot" data-a="sobe">Verificação estrutural</span><h2 data-a="sobe" style="--d:1">Testada na conta <em>antes do protótipo.</em></h2></div>
      <div class="eng4-g">
        <div class="eng4-esq">
          <div class="v-num" data-a="zoom" style="--d:2"><b>{N_OK}</b><span>contas aprovadas, {N_REP if N_REP else "nenhuma"} reprovada</span></div>
          <ul class="eng4-cat">{cats}</ul>
        </div>
        <div class="eng4-meio">
          <h3 data-a="sobe" style="--d:2">Ângulo em que a peça tomba, carregada<small>linha tracejada: critério de 10°</small></h3>
          <div class="eng4-bs">{barras}</div>
        </div>
        <div class="eng4-dir">
          <h3 data-a="sobe" style="--d:3">O que a conta mudou</h3>
          <div class="eng4-x" data-a="sobe" style="--d:4"><b>MDF 15 → 18</b><p>Em {len(R00)} peças a prateleira de 15 mm cederia além do limite com o MDF fluindo sob carga. O executivo já sai com 18 mm.</p></div>
          <div class="eng4-x" data-a="sobe" style="--d:5"><b>Montantes</b><p>Sem eles, a prateleira da Máquina de Receitas cederia {mt[0]} mm contra {mt[1]} mm de limite. Os montantes cortam o vão e ainda separam as frentes.</p></div>
        </div>
      </div>'''
    return sec('eng4', 'Verificação estrutural', 'Engenharia · estrutura', corpo,
               'Fonte: engenharia 75 LAB. Flecha f = 5qL⁴/384EI com fluência do MDF (kdef 2,25, Eurocode 5) e limite L/300 em prateleira à vista; carga com 20 % de folga; tombamento pelo centro de gravidade da peça vazia e no pior caso de reposição.',
               f'Antes de qualquer protótipo, a peça passa na conta. São {N_OK} verificações aprovadas, sem nenhuma reprovada: tombamento, flecha das prateleiras considerando que o MDF cede com o tempo, fitas e encaixes, empurrão e giro, elétrica e frente de produto livre. No meio, o ângulo em que cada peça de chão tombaria carregada: todas bem acima dos dez graus do critério. E a conta mudou o projeto: em {len(R00)} peças a prateleira de 15 milímetros não passava, então o executivo já sai com 18; e na Máquina de Receitas os montantes existem porque sem eles a prateleira cederia {mt[0]} milímetros.')


def e5():
    itens = [('chapa_mdf18_1830x2750', 'Chapa de MDF 18 mm'), ('chapa_petg2_1000x2000', 'Chapa de PETG 2 mm'), ('chapa_ps3_1000x2000', 'Chapa de PS 3 mm'),
             ('chapa_acr3_1000x2000', 'Acrílico cristal 3 mm'), ('m_fita_vhb', 'Fita estrutural VHB'), ('un_minifix', 'Minifix'),
             ('m_perfil_porta_etiqueta', 'Perfil porta-preço 39 mm'), ('m_perfil_bate_carrinho', 'Bate-carrinho'), ('m_fita_led_48', 'Fita de LED 12 V'),
             ('un_pe_nivelador_m10', 'Pé nivelador M10')]
    itens.sort(key=lambda it: -len(USO[it[0]]))
    cab = ''.join(f'<span title="{NOME[p]}"><img src="assets/pdv/{p}-t.webp" alt="{NOME[p]}" loading="lazy"></span>' for p in ORD)
    grp = ''.join(f'<span style="grid-column:span {sum(1 for p in ORD if p[0] == g)}">{n}</span>' for g, n in GRUPO.items())
    linhas = ''
    for i, (k, nome) in enumerate(itens):
        cel = ''.join(f'<span class="c"><i class="{"on" if p in USO[k] else ""}"></i></span>' for p in ORD)
        linhas += f'<div class="eng5-l"><b>{nome}</b>{cel}<em>{len(USO[k])}</em></div>'
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Padronização</span><h2 data-a="sobe" style="--d:1">Poucos insumos, <em>muitos usos.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">A mesma chapa, a mesma ferragem e o mesmo perfil se repetem de peça em peça: compra consolidada, reposição comum e um montador que aprende uma vez.</p></div>
      <div class="eng5-m" data-a="sobe" style="--d:3">
        <div class="eng5-l cab"><b></b>{cab}<em>peças</em></div>
        <div class="eng5-l grp"><b></b>{grp}<em></em></div>
        {linhas}
      </div>'''
    return sec('eng5', 'Insumos comuns entre as peças', 'Engenharia · padronização', corpo,
               'Fonte: lista de materiais 75 LAB das 15 peças. Cada ponto marca uma peça que usa o insumo da linha.',
               'Esta matriz mostra onde está a economia. Cada linha é um insumo e cada ponto é uma peça que usa esse insumo. A mesma chapa de MDF 18, o mesmo minifix, o mesmo pé nivelador, o mesmo perfil de preço e a mesma fita de LED se repetem nas médias e nas pesadas. Isso quer dizer compra em volume, estoque de reposição comum para a rede inteira e um montador que aprende uma vez e monta todas.')


def e6():
    procs = [('un_dobra_quente', 'Dobra a quente de plástico'), ('m_corte_cnc_ps', 'Corte CNC de PS e PETG'), ('m2_impressao_uv', 'Impressão UV direta'),
             ('m2_pintura_epoxi', 'Pintura epóxi a pó'), ('m_corte_cnc_mdf', 'Corte CNC de MDF'), ('m_corte_laser_acr', 'Laser em acrílico'),
             ('m_corte_laser_aco', 'Laser em chapa de aço')]
    procs.sort(key=lambda it: -len(USO[it[0]]))
    bs = ''.join(f'<div class="eng6-b" data-a="esq" style="--d:{3 + i * .5:.1f}"><span>{n}</span><i><em style="width:{len(USO[k]) / len(ORD) * 100:.1f}%"></em></i><b>{len(USO[k])}</b></div>'
                 for i, (k, n) in enumerate(procs))
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Produção</span><h2 data-a="sobe" style="--d:1">Produzir por processo, <em>não por peça.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Um fornecedor por processo e um lote por material: peças diferentes do mesmo material entram juntas no mesmo plano de corte.</p></div>
      <div class="eng6-g">
        <div class="eng6-esq">
          <h3 data-a="sobe" style="--d:2">Peças que passam por cada processo <small>de {len(ORD)}</small></h3>
          <div class="eng6-bs">{bs}</div>
        </div>
        <div class="eng6-dir">
          <div class="v-num" data-a="zoom" style="--d:3"><b>{dec(CH_2F * 100, 0)}%</b><span>das chapas da tiragem em só 2 formatos comerciais</span></div>
          <div class="eng6-ch" data-a="sobe" style="--d:4"><b>1.830 x 2.750 mm</b><span>MDF</span><em>cerca de {mil(round(CH_MDF, -1))} chapas</em></div>
          <div class="eng6-ch" data-a="sobe" style="--d:5"><b>1.000 x 2.000 mm</b><span>PS, PETG, acrílico e aço</span><em>cerca de {mil(round(CH_1x2, -1))} chapas</em></div>
        </div>
      </div>'''
    return sec('eng6', 'Produção por processo', 'Engenharia · produção', corpo,
               f'Fonte: lista de materiais 75 LAB. Chapas estimadas para a tiragem de referência ({mil(TIRAGEM)} peças) com aproveitamento de 70 %; o plano de corte real (nesting) fecha com a fábrica escolhida.',
               f'A segunda economia é produzir por processo, e não peça por peça. A dobra a quente de plástico aparece em {len(USO["un_dobra_quente"])} das quinze peças, o corte CNC de PS em {len(USO["m_corte_cnc_ps"])}, a impressão UV em {len(USO["m2_impressao_uv"])}. Então cada processo vai para um fornecedor só, num lote só. E as chapas foram desenhadas para os formatos que o mercado vende: {dec(CH_2F * 100, 0)} por cento de todas as chapas da tiragem estão em dois formatos. Peças diferentes do mesmo material entram juntas no mesmo plano de corte, e a sobra cai.')


def e7():
    pct = MH_IMP / MH_COMP
    ex = [('M2', 'O prisma gira e mostra 3 receitas na mesma peça'), ('H2', '4 receitas que giram; a estrutura é uma só'),
          ('M3', 'A placa de receita troca, o cesto fica'), ('H5', 'As lousas de receita são penduradas e trocam sem ferramenta')]
    cards = ''.join(f'<figure data-a="sobe" style="--d:{4 + i}"><img src="assets/pdv/{p}-t.webp" alt="{NOME[p]}" loading="lazy"><figcaption><b>{NOME[p]}</b>{t}</figcaption></figure>'
                    for i, (p, t) in enumerate(ex))
    desm = ' e '.join(NOME[p] for p in DESMONTA)
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Reuso</span><h2 data-a="sobe" style="--d:1">A estrutura fica, <em>a comunicação troca.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Renovar a campanha é reimprimir. MDF, aço, LED e ferragem continuam na loja de uma receita para a outra.</p></div>
      <div class="eng7-g">
        <div class="eng7-esq">
          <div class="v-num" data-a="zoom" style="--d:2"><b>{MH_IMP}</b><span>de {MH_COMP} componentes das médias e pesadas levam impressão. O resto é estrutura que dura.</span></div>
          <div class="eng7-barra" data-a="sobe" style="--d:3"><i style="width:{(1 - pct) * 100:.1f}%"><span>Estrutura · {MH_COMP - MH_IMP}</span></i><em><span>{MH_IMP}</span></em></div>
          <div class="v-chips" data-a="sobe" style="--d:8"><span class="forte">Minifix e cavilha em {N_MINIFIX} peças</span><span>{desm}: desmontam e passam por porta de 0,80 m</span></div>
        </div>
        <div class="eng7-ex">{cards}</div>
      </div>'''
    return sec('eng7', 'Estrutura fica, comunicação troca', 'Engenharia · reuso', corpo,
               'Fonte: lista de materiais 75 LAB (componentes com impressão UV, adesivo ou lona contra o total das 10 peças médias e pesadas) e verificações de montagem.',
               f'A terceira economia é o reuso. Nas médias e pesadas, só {MH_IMP} de {MH_COMP} componentes levam impressão. Todo o resto é estrutura: MDF, aço, LED, ferragem. Então, quando a receita da vez muda, troca-se a impressão e a peça fica. O totem gira três receitas, a torre gira quatro, no cesto cross a placa troca e o cesto fica, e na barraca as lousas são penduradas e trocam sem ferramenta. E as peças montam com minifix e cavilha: desmontam sem quebrar, e as maiores passam por uma porta de oitenta centímetros para ir à próxima loja.')


def ea():
    """deck de 25 telas: abertura + fonte única numa tela só"""
    dk = PD / 'renders' / 'deck'
    T.webp(T.heroi(Image.open(dk / 'H1.png'), 800, 1000), 'eng-h1-modelo.webp', q=86)
    T.webp(T.heroi(Image.open(dk / 'H1-exp.png'), 800, 1000), 'eng-h1-exp.webp', q=86)
    h1 = len(COMP['H1'])
    folha = 'A2' if Image.open(PD / 'engenharia' / 'folhas' / 'H1-folha.png').width > 4000 else 'A3'
    cards = [('assets/pdv/eng-h1-modelo.webp', 'assets/pdv/H1-heroi.webp', 'Modelo 3D', 'medida real de cada componente', '', 1),
             ('assets/pdv/eng-h1-exp.webp', 'assets/pdv/H1-exp.webp', 'Vista explodida', 'como monta, peça a peça', '', 1.1),
             ('assets/pdv/H1-vis.webp', 'assets/pdv/H1-folha.webp', 'Folha cotada', f'NBR 10067, folha {folha}', ' branco', 1.6),
             ('assets/pdv/eng-faca.webp', 'assets/pdv/eng-faca.webp', 'Faca de corte', 'DXF: corte, dobra e furo', ' branco', 1.2)]
    html = ''
    for k, (src, amp, tit, sub, cls, fl) in enumerate(cards):
        html += (f'<figure class="eng1-c{cls}" data-a="sobe" style="--d:{2 + k * .5:.1f};flex:{fl}"><div class="eng1-im"><img src="{src}" data-amplia="{amp}" alt="{tit} do balcão de degustação" loading="lazy"></div>'
                 f'<figcaption><b>{tit}</b>{sub}</figcaption></figure><i class="eng1-seta"></i>')
    html += (f'<figure class="eng1-c lista" data-a="sobe" style="--d:4;flex:.85"><div class="eng1-im"><span class="eng1-n">{h1}</span><span class="eng1-l">componentes</span>'
             f'<ul><li>material</li><li>medida</li><li>processo</li><li>massa</li></ul></div><figcaption><b>Lista de materiais</b>planilha para cotar</figcaption></figure>')
    nums = (f'<div><b>{len(ORD)}</b><span>peças modeladas</span></div><div><b>{N_COMP}</b><span>componentes com material, medida e processo</span></div>'
            f'<div><b>{N_OK}</b><span>contas de estrutura aprovadas, {N_REP if N_REP else "nenhuma"} reprovada</span></div><div><b>{mil(TIRAGEM)}</b><span>peças na tiragem de referência</span></div>')
    corpo = f'''
      <div class="topo lado"><div class="topo"><span class="rot" data-a="sobe">Engenharia inteligente</span><h2 data-a="sobe" style="--d:1">Do 3D para a fábrica, <em>sem redesenhar nada.</em></h2></div><p class="sub" data-a="sobe" style="--d:2">Cada peça nasce num modelo só, e dele sai tudo o que a fábrica precisa. Quando a testeira do balcão subiu para liberar a promotora, folha, faca e contas foram refeitas no mesmo dia.</p></div>
      <div class="eng1-g engA-g">{html}</div>
      <div class="engA-n" data-a="sobe" style="--d:5">{nums}</div>'''
    return sec('engA', 'Engenharia: do 3D para a fábrica', 'Engenharia', corpo,
               'Fonte: engenharia 75 LAB das 15 peças, 03/12/2026. Exemplo: balcão de degustação, revisão R01. Desenho técnico pelas NBR 10067, 10068 e 10126; facas em DXF R2018. Tiragem de referência para cotação.',
               f'A engenharia por trás das peças. Cada uma nasce num modelo só, e dele sai tudo o que a fábrica precisa: a vista explodida, a folha cotada no padrão de desenho técnico, a faca de corte que vai direto para a máquina e a lista de materiais. No exemplo, o balcão de degustação: quando a testeira foi para cima, para não atrapalhar a promotora, folha, faca e contas foram refeitas no mesmo dia. No total são {N_COMP} componentes e {N_OK} contas de estrutura aprovadas, sem nenhuma reprovada.')


def eb():
    mdf = len(USO['chapa_mdf18_1830x2750'])
    cols = [(f'{N_OK}', 'Testada antes do protótipo', f'Em {len(R00)} peças a prateleira subiu de MDF 15 para 18 na conta. Carregada, toda peça de chão só tomba acima de {min(TOMB.values()):.0f}°.'),
            (f'{mdf}', 'Peças com os mesmos insumos', 'Mesma chapa de MDF, mesmo minifix, mesma fita de LED e mesmo perfil de preço: compra consolidada e reposição comum.'),
            (f'{dec(CH_2F * 100, 0)}%', 'Das chapas em 2 formatos', 'Um fornecedor por processo e peças diferentes do mesmo material no mesmo plano de corte, com menos sobra.'),
            (f'{MH_IMP}', f'De {MH_COMP} componentes levam impressão', 'Renovar a campanha é reimprimir. MDF, aço, LED e ferragem ficam na loja, e as peças desmontam sem quebrar.')]
    html = ''.join(f'<div data-a="sobe" style="--d:{2 + k * .5:.1f}"><span class="n">{n}</span><h3>{h}</h3><p>{t}</p></div>' for k, (n, h, t) in enumerate(cols))
    ex = ''.join(f'<img src="assets/pdv/{p}-exp-g.webp" data-amplia="assets/pdv/{p}-exp.webp" alt="{NOME[p]}, vista explodida" loading="lazy">' for p in ('M2', 'H2', 'H4', 'H5', 'M5'))
    corpo = f'''
      <div class="topo"><span class="rot" data-a="sobe">Produção otimizada</span><h2 data-a="sobe" style="--d:1">Engenharia que <em>barateia a produção.</em></h2></div>
      <div class="v-tres quatro engB-n">{html}</div>
      <div class="engB-ex" data-a="sobe" style="--d:4">{ex}</div>'''
    for p in ('M2', 'H2', 'H4', 'H5', 'M5'):
        f = PD / 'renders' / 'deck' / f'{p}-exp.png'
        T.webp(T.heroi(Image.open(f), 800, 600), f'{p}-exp-g.webp', q=84)
    return sec('engB', 'Engenharia: produção otimizada', 'Engenharia', corpo,
               f'Fonte: engenharia 75 LAB. Flecha com fluência do MDF (kdef 2,25, Eurocode 5) e limite L/300; tombamento pelo centro de gravidade vazio e no pior caso. Chapas estimadas para a tiragem de referência ({mil(TIRAGEM)} peças) com aproveitamento de 70 %; o plano de corte real fecha com a fábrica.',
               f'E é a engenharia que deixa a produção mais barata. Primeiro, a peça é testada na conta antes do protótipo: {N_OK} contas aprovadas, e em {len(R00)} peças a prateleira já sai em MDF 18 porque a de 15 cederia. Segundo, as médias e pesadas usam os mesmos insumos: a mesma chapa, o mesmo minifix, a mesma fita de LED, então a compra é em volume e a reposição é comum. Terceiro, {dec(CH_2F * 100, 0)} por cento das chapas estão em dois formatos de mercado: um fornecedor por processo e um plano de corte só. E quarto, só {MH_IMP} de {MH_COMP} componentes levam impressão: quando a campanha muda, reimprime-se a comunicação e a estrutura fica na loja.')


def ec():
    """ordem nova do deck (03/12/2026): uma engenharia mostrada (balcão de degustação) e as vantagens e a escala"""
    dk = PD / 'renders' / 'deck'
    T.webp(T.heroi(Image.open(dk / 'H1-exp.png'), 800, 1000), 'eng-h1-exp.webp', q=86)
    h1 = len(COMP['H1'])
    folha = 'A2' if Image.open(PD / 'engenharia' / 'folhas' / 'H1-folha.png').width > 4000 else 'A3'
    mdf = len(USO['chapa_mdf18_1830x2750'])
    vt = [(f'{N_OK}', 'contas de estrutura aprovadas antes do protótipo', f'{N_REP if N_REP else "nenhuma"} reprovada; em {len(R00)} peças a prateleira já sai em MDF 18.'),
          (f'{mdf}', 'peças com os mesmos insumos', 'mesma chapa, minifix, LED e perfil de preço: compra em volume.'),
          (f'{dec(CH_2F * 100, 0)}%', 'das chapas em 2 formatos de mercado', 'um fornecedor por processo e um plano de corte só.'),
          (f'{MH_IMP}', f'de {MH_COMP} componentes levam impressão', 'nova campanha é só reimprimir; a estrutura fica na loja.')]
    lis = ''.join(f'<li data-a="esq" style="--d:{3 + k * .5:.1f}"><b>{n}</b><span><strong>{h}</strong>{x}</span></li>' for k, (n, h, x) in enumerate(vt))
    corpo = f'''
      <div class="topo"><span class="rot" data-a="sobe">Engenharia inteligente</span><h2 data-a="sobe" style="--d:1">Uma engenharia, <em>pronta para escalar.</em></h2></div>
      <div class="ec-g">
        <div class="ec-ex">
          <figure data-a="zoom" style="--d:2"><div class="ec-im"><img src="assets/pdv/eng-h1-exp.webp" data-amplia="assets/pdv/H1-exp.webp" alt="Balcão de degustação, vista explodida"></div><figcaption><b>Vista explodida</b>como monta, peça a peça</figcaption></figure>
          <figure class="branco" data-a="zoom" style="--d:2.5"><div class="ec-im"><img src="assets/pdv/H1-vis.webp" data-amplia="assets/pdv/H1-folha.webp" alt="Balcão de degustação, folha cotada"></div><figcaption><b>Folha cotada</b>NBR 10067, folha {folha}, faca em DXF</figcaption></figure>
          <p class="ec-ex-t" data-a="sobe" style="--d:3"><b>Exemplo: balcão de degustação</b>{h1} componentes, cada um com material, medida, processo e massa. As 15 peças seguem o mesmo padrão.</p>
        </div>
        <div class="ec-v"><span class="ec-k">Vantagens</span><ul>{lis}</ul>
          <div class="ec-esc" data-a="sobe" style="--d:5"><span class="ec-k">Escala</span><div><b>{len(ORD)}</b>peças</div><div><b>{N_COMP}</b>componentes</div><div><b>{mil(TIRAGEM)}</b>peças na tiragem de referência</div></div>
        </div>
      </div>'''
    return sec('engC', 'Engenharia: uma peça, vantagens e escala', 'Engenharia', corpo,
               f'Fonte: engenharia 75 LAB das 15 peças, 03/12/2026. Exemplo: balcão de degustação, revisão R01. Desenho técnico pelas NBR 10067, 10068 e 10126; facas em DXF R2018. Flecha com fluência do MDF (kdef 2,25, Eurocode 5) e limite L/300. Chapas estimadas para a tiragem de referência ({mil(TIRAGEM)} peças) com aproveitamento de 70 %; o plano de corte real fecha com a fábrica.',
               f'Uma engenharia, para mostrar como todas foram feitas: o balcão de degustação. Ele tem {h1} componentes, cada um com material, medida, processo e massa. Do mesmo modelo saem a vista explodida, que mostra como monta, a folha cotada no padrão de desenho técnico e a faca de corte que vai direto para a máquina. As vantagens: {N_OK} contas de estrutura aprovadas antes do protótipo; {mdf} peças com os mesmos insumos, então a compra é em volume; {dec(CH_2F * 100, 0)} por cento das chapas em dois formatos de mercado; e só {MH_IMP} de {MH_COMP} componentes levam impressão, então uma campanha nova é só reimprimir. E a escala: {len(ORD)} peças, {N_COMP} componentes e {mil(TIRAGEM)} peças na tiragem de referência.')


if __name__ == '__main__':
    for f in (R / 'src').glob('s21d-eng-*.html'):
        f.unlink()
    # deck de no máximo 25 telas com uma peça por tela (03/12/2026): engenharia em 1 tela (produção otimizada);
    # ea e e0 a e7 ficam como referência
    (R / 'src' / 's21d-eng-1.html').write_text(ec())   # ordem nova (03/12/2026): uma tela, uma engenharia mostrada
    print(f'eng: {N_COMP} componentes, {N_OK} ok, {N_REP} reprovadas, {N_REG} registros, tiragem {TIRAGEM}, chapas {CH_TOT:.0f} ({CH_2F:.1%} em 2 formatos), impressos {MH_IMP}/{MH_COMP}')
    print('cabeçalhos', T.renumerar())
