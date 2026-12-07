#!/usr/bin/env python3
# Telas de valores (pedido da gerência de canal Friboi, 07/12/2026): preço do projeto 75 LAB e custo de produção das peças.
# Rodar da raiz: python3 fonte/valores-telas.py && python3 fonte/build.py
# Toda conta sai das constantes abaixo; trocar aqui e rodar de novo.
import json, pathlib, importlib.util

R = pathlib.Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------------------------- projeto (Ariuno, 07/12/2026)
# Horas apontadas no Ariuno (timeEntries da 75 LAB; apontamento confiável de jul/2026 em diante).
# Planejamento e criação: média de 5 planos de trade com PDV de 2026: Friboi Bordon 46,65 h, Friboi Charque 45,01 h,
# Bombril concorrência MPDV 47,82 h, Ouro Fino gerenciamento de categoria 80,34 h, Panco projeto de trade 20,13 h.
# Arte-final: média de 21 subtarefas de arte-final (3,13 h). Executivo: média de 11 subtarefas de executivo (7,59 h).
H_PLANO, H_AF, H_EX, N_PECAS = 47.99, 3.13, 7.59, 15
# Valor-hora: faturamento dos contratos de fee (Alltak R$ 27.800, Allmana R$ 25.000, Agrícola Famosa R$ 38.900 por mês)
# de jul a out/2026 = R$ 366.800, dividido pelas 1.462,4 h apontadas nesses clientes no mesmo período = R$ 250,82 com
# impostos. Sem os impostos: x (1 - 17,35%) = R$ 207,29.
VALOR_HORA = 207.29
# 07/12/2026, pedido do Caique: "Reduza o valor para a metade do preço hora". A Friboi paga metade do valor-hora médio.
FATOR_HORA = 0.5
HORA_FRIBOI = round(VALOR_HORA * FATOR_HORA + 1e-9, 2)   # R$ 103,65, arredondado ao centavo para a conta da tela fechar
# Impostos: Simples Nacional, alíquota efetiva de serviço da 75 LAB no Ariuno (aliquotas, 2026) = 17,3537%.
IMPOSTO = 0.173537

# ---------------------------------------------------------------------------------------------- produção
FATOR_FABRICA = 1.25    # compra estimada = custo de materiais e processos x 1,25 (padrão 75 LAB de executivo)
RESERVA = 0.10
RES = json.loads((R / 'pdv3d/engenharia/resultados.json').read_text())
COMPRA = {k: v['custo'] * FATOR_FABRICA for k, v in RES.items()}
ESSENCIAL = {'L1': 2, 'L2': 2, 'L3': 40, 'L5': 2, 'M1': 1, 'M3': 1}
EXTRA_LEVE = ['M2', 'H3']
EXTRA_GRANDE = ['M4', 'M5', 'H2', 'H4', 'H5']
PILOTO = {'Ativada': 16, 'Vitrine': 4, 'Balcão': 4}
ESCALA = {'Essencial': 80, 'Ativada': 30, 'Vitrine': 10, 'Balcão': 10}

spec = importlib.util.spec_from_file_location('pt', R / 'fonte/pdv-telas.py')
PT = importlib.util.module_from_spec(spec); spec.loader.exec_module(PT)


def br(x, d=0):
    s = f'{x:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def tela_projeto():
    fases = [
        ('Planejamento e criação', 'plano anual, mecânicas, KV aplicado, 15 peças em 3D e engenharia',
         f'média de 5 planos de trade com PDV que a 75 LAB entregou em 2026', round(H_PLANO)),
        ('Arte-final das 15 peças', 'arquivos 1:1 de cada peça, prontos para a gráfica',
         f'{br(H_AF, 1)} h por peça, média de 21 artes-finais', round(H_AF * N_PECAS)),
        ('Executivo de produção', 'desenho cotado, lista de materiais, faca e plano de corte de cada peça',
         f'{br(H_EX, 1)} h por peça, média de 11 executivos', round(H_EX * N_PECAS)),
    ]
    horas = sum(f[3] for f in fases)
    liquido = horas * HORA_FRIBOI
    preco = liquido / (1 - IMPOSTO)
    imp = preco - liquido
    linhas = ''.join(
        f'<div class="pj9-l" data-a="sobe" style="--d:{3 + i}"><b>{i + 1}</b><div><h3>{n}</h3><p>{o}</p></div>'
        f'<span class="base">{b}</span><span class="h">{br(h)} h</span></div>'
        for i, (n, o, b, h) in enumerate(fases))
    return f'''
  <!-- 25 · preço do projeto 75 LAB: horas do Ariuno x valor-hora + impostos (gerado por fonte/valores-telas.py) -->
  <section class="tela claro v pj9" data-parte="6" data-titulo="Investimento no projeto" data-capitulo="6 · Execução">
    {{{{marcas claro|(27)|Investimento}}}}
    <div class="v-corpo">
      <div class="pj9-topo">
        <div><span class="rot" data-a="sobe">Projeto 75 LAB</span>
        <h2 data-a="cortina" style="--d:1">O projeto, <em>em horas reais.</em></h2></div>
        <p class="sub" data-a="sobe" style="--d:2">O preço sai do nosso sistema de gestão: as horas que projetos iguais a este levaram, vezes metade do nosso valor-hora médio, mais os impostos.</p>
      </div>
      <div class="pj9-g">
        <div class="pj9-fases">
          <div class="pj9-cab"><span>Fase e entrega</span><span>De onde vem a hora</span><span>Horas</span></div>
          {linhas}
          <div class="pj9-tot" data-a="sobe" style="--d:6"><span>Total do projeto</span><b>{br(horas)} h</b></div>
        </div>
        <div class="pj9-conta" data-a="sobe" style="--d:4">
          <div><small>Horas</small><b>{br(horas)} h</b></div>
          <div><small>× valor-hora: metade do médio da 75 LAB (R$ {br(VALOR_HORA, 2)})</small><b>R$ {br(HORA_FRIBOI, 2)}</b></div>
          <div class="s"><small>= serviço</small><b>R$ {br(liquido)}</b></div>
          <div><small>+ impostos (Simples Nacional, {br(IMPOSTO * 100, 2)}% do preço)</small><b>R$ {br(imp)}</b></div>
          <div class="p"><small>Preço do projeto</small><b>R$ {br(preco)}</b></div>
        </div>
      </div>
      <div class="pj9-fora" data-a="sobe" style="--d:7"><b>Fora deste preço</b><span>produção das peças (próxima tela)</span><span>cotação e acompanhamento da produção, que entram na produção quando ela é feita pela 75 LAB</span><span>leitura do piloto e painel do QR</span></div>
    </div>
    <p class="fonte">Fonte: sistema de gestão da 75 LAB (Ariuno), horas apontadas de jul a dez/2026. Valor-hora médio = faturamento dos contratos de serviço ÷ horas apontadas nos mesmos clientes, de jul a out/2026, sem impostos; para este projeto, metade dele. Impostos: alíquota efetiva de serviço da 75 LAB no Simples Nacional em 2026. Valores de referência; escopo e condições vão na proposta comercial.</p>
    <aside class="roteiro" hidden>Para o valor do projeto, usamos um racional simples, tirado do nosso sistema de gestão, onde toda hora é apontada. São três fases. Planejamento e criação: a média de cinco planos de trade com PDV que entregamos em 2026 dá {br(round(H_PLANO))} horas. Arte-final das 15 peças: {br(H_AF, 1)} horas por peça, {br(round(H_AF * N_PECAS))} no total. Executivo de produção, com desenho cotado, lista de materiais e faca: {br(H_EX, 1)} horas por peça, {br(round(H_EX * N_PECAS))} no total. São {br(horas)} horas, vezes metade do nosso valor-hora médio: {br(HORA_FRIBOI, 2)} reais em vez de {br(VALOR_HORA, 2)}, mais os impostos do Simples. O projeto fica em {br(preco)} reais. A produção das peças vem na próxima tela.</aside>
  </section>
''', preco


def tela_producao():
    nome = {p: PT.CURTO[p][0] for p in RES}
    ess = sum(COMPRA[p] * q for p, q in ESSENCIAL.items())
    leve = sum(COMPRA[p] for p in EXTRA_LEVE) / len(EXTRA_LEVE)
    grande = sum(COMPRA[p] for p in EXTRA_GRANDE) / len(EXTRA_GRANDE)
    kit = {'Essencial': ess, 'Ativada': ess + COMPRA['L4'] + leve, 'Vitrine': ess + COMPRA['L4'] + grande,
           'Balcão': COMPRA['H1']}

    def soma(c):
        t = sum(kit[k] * q for k, q in c.items())
        return t, t * (1 + RESERVA)
    pil, pil_r = soma(PILOTO)
    esc, esc_r = soma(ESCALA)
    # tabela das 15 peças por ativação
    grupos = ''
    for a in PT.ATIV:
        itens = ''.join(f'<li><span>{nome[p]}</span><b>R$ {br(COMPRA[p], 2) if COMPRA[p] < 10 else br(COMPRA[p])}</b></li>'
                        for p in a[5])
        grupos += f'<div class="pd9-gr"><h4><i class="a7-n a7-{a[0]}">{a[0]}</i>{a[2]}</h4><ul>{itens}</ul></div>'
    kits = [
        ('Essencial', kit['Essencial'], 'gôndola e açougue: 2 relógios de dessalga, 2 m de régua, 40 colarinhos, 2 panelas stopper, 1 pote de dessalga e 1 cesto cross'),
        ('Ativada', kit['Ativada'], 'Essencial + amarelinha + 1 ponto extra compacto (totem giratório ou ilha pirâmide, média das duas)'),
        ('Vitrine', kit['Vitrine'], 'Essencial + amarelinha + 1 ponto extra grande (máquina, food truck, torre, caminhão ou barraca, média das cinco)'),
        ('Balcão', kit['Balcão'], 'balcão de degustação itinerante, com a equipe Friboi+'),
    ]
    kh = ''.join(f'<div class="pd9-k k-{k.lower().replace("ã", "a")}" data-a="sobe" style="--d:{3 + i}"><div><h4>{k}</h4><p>{d}</p></div><b>R$ {br(v)}</b></div>'
                 for i, (k, v, d) in enumerate(kits))

    def comp(c):
        return ' + '.join(f'{q} {k.lower()}{"s" if q > 1 and k != "Balcão" else ""}' if k != 'Balcão' else f'{q} balcões'
                          for k, q in c.items())
    return f'''
  <!-- 26 · custo de produção: preço por peça, kit por tipo de loja, piloto e escala (gerado por fonte/valores-telas.py) -->
  <section class="tela papel v pd9" data-parte="6" data-titulo="Custo de produção das peças" data-capitulo="6 · Execução">
    {{{{marcas claro|(28)|Produção}}}}
    <div class="v-corpo">
      <div class="pd9-topo">
        <div><span class="rot" data-a="sobe">Estimativa de produção</span>
        <h2 data-a="cortina" style="--d:1">Da peça <em>ao kit da loja.</em></h2></div>
        <p class="sub" data-a="sobe" style="--d:2">Cada preço sai da lista de materiais do executivo. As peças formam kits por tipo de loja, e os kits formam o piloto e a escala.</p>
      </div>
      <div class="pd9-g">
        <div class="pd9-pecas" data-a="sobe" style="--d:2"><h3><small>1</small>Preço por peça</h3>{grupos}</div>
        <div class="pd9-kits"><h3><small>2</small>Kit por tipo de loja</h3>{kh}</div>
        <div class="pd9-tot"><h3><small>3</small>Investimento</h3>
          <div class="pd9-c" data-a="sobe" style="--d:7"><small>Piloto · 20 lojas</small><b>R$ {br(pil_r)}</b><p>{comp(PILOTO)}, com {int(RESERVA * 100)}% de reserva</p></div>
          <div class="pd9-c e" data-a="sobe" style="--d:8"><small>Escala · 120 lojas</small><b>R$ {br(esc_r)}</b><p>{comp(ESCALA)}, com {int(RESERVA * 100)}% de reserva; R$ {br(pil_r)} já vêm do piloto</p></div>
        </div>
      </div>
    </div>
    <p class="fonte">Fonte: executivo 75 LAB (lista de materiais por componente, preços de mercado de SP em out/2026, com impostos) × 1,25 de margem da fábrica, na tiragem de referência. Reserva de 10%: insumos ainda a cotar e tiragem de piloto. Kits sugeridos, a ajustar por rede. Fora: frete, instalação, armazenagem, degustação e mecânicas.</p>
    <aside class="roteiro" hidden>A produção segue o mesmo racional. Primeiro, o preço de cada peça, tirado da lista de materiais do executivo, com preço de mercado e a margem da fábrica. Depois, as peças viram kits por tipo de loja. O kit Essencial, de gôndola e açougue, sai por {br(kit['Essencial'])} reais. A loja Ativada soma a amarelinha e um ponto extra compacto: {br(kit['Ativada'])} reais. A loja Vitrine leva um ponto extra grande: {br(kit['Vitrine'])} reais. E o balcão de degustação é itinerante, com a equipe Friboi+, a {br(kit['Balcão'])} reais. Com isso, o piloto de 20 lojas fica em {br(pil_r)} reais, já com dez por cento de reserva. E a escala de 120 lojas, com a maioria no kit Essencial, fica em {br(esc_r)} reais, dos quais {br(pil_r)} já vêm do piloto. Frete, instalação e armazenagem ficam de fora, como no briefing.</aside>
  </section>
''', kit, pil_r, esc_r


if __name__ == '__main__':
    t, preco = tela_projeto()
    (R / 'src/s25-projeto.html').write_text(t)
    t, kit, pil, esc = tela_producao()
    (R / 'src/s26-producao.html').write_text(t)
    PT.renumerar()
    print('projeto R$', br(preco), '· kits', {k: br(v) for k, v in kit.items()}, '· piloto R$', br(pil), '· escala R$', br(esc))
