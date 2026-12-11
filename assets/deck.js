(function(){
  'use strict';
  const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
  const html=document.documentElement,stage=$('#stage'),telas=$$('.tela'),prog=$('#prog i'),cont=$('#cont'),fala=$('#fala'),sum=$('#sumario'),caixa=$('#caixa');
  const modoPdf=new URLSearchParams(location.search).has('pdf');
  if(modoPdf)html.classList.add('pdf');
  const total=telas.length,dd=n=>String(n).padStart(2,'0');let atual=-1,verFala=false;

  /* celular: abaixo de 900 px as telas viram blocos empilhados */
  const ehCel=()=>!modoPdf&&Math.min(innerWidth,screen.width||innerWidth)<900;
  function escala(){
    html.classList.toggle('cel',ehCel());
    if(html.classList.contains('cel')){stage.style.transform='';return;}
    stage.style.transform='scale('+Math.min(innerWidth/1600,innerHeight/900)+')';
  }
  addEventListener('resize',escala);addEventListener('orientationchange',escala);escala();

  /* números que contam */
  function contar(el){
    const alvo=parseFloat(el.dataset.conta),casas=+el.dataset.casas||0,fmt=v=>v.toFixed(casas).replace('.',',');
    if(modoPdf||html.classList.contains('cel')){el.textContent=fmt(alvo);return;}
    const t0=performance.now();(function p(t){const f=Math.min(1,(t-t0)/1200);el.textContent=fmt(alvo*(1-Math.pow(1-f,3)));if(f<1)requestAnimationFrame(p);})(t0);
  }

  /* abas com temporizador: abrem sozinhas, uma por vez; o primeiro clique de verdade para tudo */
  const grupos=$$('[data-abas]').map(g=>{
    const bts=$$('.aba',g),pns=$$('.painel',g);
    const st={g,bts,pns,i:0,timer:null,parado:false};
    function mostra(i){st.i=i;g.dataset.on=i;bts.forEach((b,k)=>{b.classList.toggle('on',k===i);b.style.setProperty('--t','0s');b.classList.remove('corre');});pns.forEach((p,k)=>p.classList.toggle('on',k===i));
      pns[i]&&pns[i].querySelectorAll('[data-conta]').forEach(contar);}
    st.mostra=mostra;
    st.agenda=function(){clearTimeout(st.timer);if(st.parado||modoPdf)return;
      const txt=(pns[st.i]&&pns[st.i].textContent||'').trim().split(/\s+/).length;const ms=Math.max(5000,Math.min(14000,txt*260));
      const b=bts[st.i];if(b){b.style.setProperty('--t',ms+'ms');void b.offsetWidth;b.classList.add('corre');}
      st.timer=setTimeout(()=>{mostra((st.i+1)%bts.length);st.agenda();},ms);};
    st.para=function(){st.parado=true;clearTimeout(st.timer);bts.forEach(b=>b.classList.remove('corre'));g.classList.add('parado');};
    bts.forEach((b,k)=>b.addEventListener('click',e=>{e.stopPropagation();st.para();mostra(k);}));
    mostra(0);return st;
  });
  function iniciaTimers(t){grupos.forEach(st=>{if(t.contains(st.g)&&!st.parado){st.mostra(0);st.agenda();}else clearTimeout(st.timer);});}
  /* o primeiro clique de verdade dentro da tela para os temporizadores dela */
  telas.forEach(t=>t.addEventListener('pointerdown',()=>grupos.forEach(st=>{if(t.contains(st.g))st.para();})));

  /* PDF: uma página por botão (fonte/gerar-pdf.mjs) */
  window.__pdfEstados=function(){const t=telas[atual];const st=grupos.find(s=>t.contains(s.g));return st?st.bts.length:0;};
  window.__pdfEstado=function(k){const t=telas[atual];grupos.filter(s=>t.contains(s.g)).forEach(st=>{st.para();st.mostra(Math.min(k,st.bts.length-1));});};

  /* passos: blocos .passo aparecem um por clique antes de ir para a próxima tela */
  function avanca(){
    const t=telas[atual];
    if(t&&!modoPdf&&!html.classList.contains('cel')&&!trocando){const p=t.querySelector('.passo:not(.on)');if(p){p.classList.add('on');marcaPassos(t);return;}}
    ir(atual+1);
  }
  function marcaPassos(t){const ps=t.querySelectorAll('.passo');const on=t.querySelectorAll('.passo.on').length;cont.dataset.passos=ps.length&&on<ps.length?'•'.repeat(ps.length-on):'';}
  window.__avanca=avanca;
  const wipe=$('#wipe');let trocando=false;
  function ir(n){
    n=Math.max(0,Math.min(total-1,n));if(n===atual||trocando)return;
    if(atual<0||modoPdf||html.classList.contains('cel')||matchMedia('(prefers-reduced-motion:reduce)').matches){troca(n);return;}
    trocando=true;const cap=telas[n].classList.contains('cap');
    wipe.classList.remove('vai','capitulo');void wipe.offsetWidth;wipe.classList.toggle('capitulo',cap);wipe.classList.add('vai');stage.classList.add('cine');
    const cobre=cap?520:380,sai=cap?1150:860;
    setTimeout(()=>{troca(n,sai-cobre-120);},cobre);
    setTimeout(()=>{wipe.classList.remove('vai');stage.classList.remove('cine');trocando=false;},sai);
  }
  /* espera: a tela aparece por baixo da cortina e só começa a animar quando a cortina sai, para os infográficos serem vistos */
  function troca(n,espera){
    const ant=atual>=0?telas[atual]:null;
    if(ant){ant.classList.remove('ativa','visivel');ant.classList.add('saindo');setTimeout(()=>ant.classList.remove('saindo'),700);}
    const frente=n>atual;atual=n;const t=telas[n];
    t.querySelectorAll('.passo').forEach(p=>p.classList.toggle('on',!frente));marcaPassos(t);
    if(espera>0){t.classList.add('visivel');setTimeout(()=>{if(atual===n)entra(t);},espera);}else entra(t);
    prog.style.width=((n+1)/total*100)+'%';cont.textContent=dd(n+1)+' / '+dd(total);
    $('#ant').disabled=n===0;$('#prox').disabled=n===total-1;
    html.dataset.fundo=t.classList.contains('escuro')||t.classList.contains('capa')||t.classList.contains('q-tema-escuro')||t.classList.contains('vermelho')||t.classList.contains('ap')?'escuro':(t.classList.contains('amarelo')?'amarelo':'claro');
    $$('#sumLista button').forEach(b=>b.classList.toggle('atual',+b.dataset.i===n));
    history.replaceState(null,'','#'+(n+1));mostrarFala();marcaFio(t);
  }
  function marcaFio(t){const p=+(t.dataset.parte||0);$$('#fio li').forEach(li=>{const k=+li.dataset.p;li.classList.toggle('on',k===p);li.classList.toggle('feito',k<p);});$('#fio').classList.toggle('some',!p);}
  function entra(t){
    t.classList.remove('visivel');t.classList.add('ativa');
    t.querySelectorAll('[data-conta]').forEach(el=>{if(!el.closest('.painel'))contar(el);});
    iniciaTimers(t);
  }
  function mostrarFala(){const r=telas[atual].querySelector('aside.roteiro');fala.textContent=r?r.textContent.trim():'';fala.classList.toggle('on',verFala&&!!fala.textContent);}

  $('#ant').addEventListener('click',e=>{e.stopPropagation();ir(atual-1);});
  $('#prox').addEventListener('click',e=>{e.stopPropagation();avanca();});
  /* data-ir: número da tela ou o nome em data-tela */
  const alvo=v=>{const k=telas.findIndex(t=>t.dataset.tela===v);return k>=0?k:+v;};
  $$('[data-ir]').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();ir(alvo(b.dataset.ir));}));
  /* data-aba-ir: um botão dentro de um painel abre outra aba do mesmo grupo */
  $$('[data-aba-ir]').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();const st=grupos.find(s=>s.g.contains(b));if(st){st.para();st.mostra(+b.dataset.abaIr);}}));
  addEventListener('hashchange',()=>{const n=parseInt(location.hash.slice(1),10);if(!isNaN(n))ir(n-1);});

  /* sumário (tecla M) */
  const lista=$('#sumLista');let cap='';
  telas.forEach((t,i)=>{
    if(t.dataset.capitulo&&t.dataset.capitulo!==cap){cap=t.dataset.capitulo;const h=document.createElement('li');h.className='cap';h.textContent=cap;lista.appendChild(h);}
    const li=document.createElement('li'),b=document.createElement('button');b.innerHTML='<b>'+dd(i+1)+'</b>'+t.dataset.titulo;b.dataset.i=i;
    b.addEventListener('click',e=>{e.stopPropagation();sum.classList.remove('aberto');setTimeout(()=>ir(i),60);});li.appendChild(b);lista.appendChild(li);});
  $$('[data-sumario]').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();sum.classList.add('aberto');}));
  $('.fechar',sum).addEventListener('click',e=>{e.stopPropagation();sum.classList.remove('aberto');});
  sum.addEventListener('click',e=>e.stopPropagation());

  /* toda imagem amplia */
  $$('[data-amplia]').forEach(i=>i.addEventListener('click',e=>{e.stopPropagation();$('#cxImg').src=i.dataset.amplia||i.src;$('#cxImg').alt=i.alt||'';caixa.classList.add('aberta');}));
  caixa.addEventListener('click',e=>{e.stopPropagation();caixa.classList.remove('aberta');});

  addEventListener('keydown',e=>{
    if(caixa.classList.contains('aberta')){if(e.key==='Escape')caixa.classList.remove('aberta');return;}
    if(sum.classList.contains('aberto')){if(e.key==='Escape'||e.key==='m'||e.key==='M')sum.classList.remove('aberto');return;}
    if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();avanca();}
    else if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault();ir(atual-1);}
    else if(e.key==='Home')ir(0);else if(e.key==='End')ir(total-1);
    else if('nNrR'.includes(e.key)&&e.key.length===1){verFala=!verFala;mostrarFala();}
    else if(e.key==='m'||e.key==='M')sum.classList.add('aberto');
  });
  /* toque: deslizar */
  let x0=null;addEventListener('touchstart',e=>{x0=e.target.closest&&e.target.closest('model-viewer,.pdv-ctl')?null:e.touches[0].clientX;},{passive:true});
  addEventListener('touchend',e=>{if(x0===null||html.classList.contains('cel'))return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>60)ir(dx<0?atual+1:atual-1);x0=null;});

  /* cursor em dois tons, visível sobre amarelo, vermelho, fotos e fundo escuro */
  if(matchMedia('(pointer:fine)').matches&&!modoPdf){
    document.body.classList.add('tem-mouse');const c=$('#cursor'),a=$('#anel');let x=0,y=0,ax=0,ay=0;
    addEventListener('mousemove',e=>{x=e.clientX;y=e.clientY;c.style.transform='translate('+x+'px,'+y+'px)';a.classList.toggle('gr',!!e.target.closest('a,button,[data-amplia],.aba,.mes'));},{passive:true});
    (function p(){ax+=(x-ax)*.22;ay+=(y-ay)*.22;a.style.transform='translate('+ax+'px,'+ay+'px)';requestAnimationFrame(p);})();
  }
  /* luz que segue o mouse */
  if(!modoPdf)addEventListener('mousemove',e=>{const r=stage.getBoundingClientRect();stage.style.setProperty('--mx',((e.clientX-r.left)/r.width*100)+'%');stage.style.setProperty('--my',((e.clientY-r.top)/r.height*100)+'%');},{passive:true});

  /* celular: tela entra quando aparece na rolagem */
  if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting&&html.classList.contains('cel')){en.target.classList.add('vista');en.target.querySelectorAll('[data-conta]').forEach(contar);}}),{threshold:.15});telas.forEach(t=>io.observe(t));}

  const n0=parseInt(location.hash.slice(1),10);ir(isNaN(n0)?0:n0-1);
})();

/* ===== v2: fumaça da feijoada na capa e appeals do KV em loop (só rodam com a tela ativa) ===== */
(function(){
  function quandoAtiva(sec, liga, desliga){
    var on=false;
    function chk(){var a=sec.classList.contains('ativa'); if(a&&!on){on=true;liga();} else if(!a&&on){on=false;desliga();}}
    new MutationObserver(chk).observe(sec,{attributes:true,attributeFilter:['class']}); chk();
  }
  var capa=document.querySelector('.capa2'), cv=capa&&capa.querySelector('.fumaca');
  if(cv){
    /* vapor realista: texturas de fumaça (ruído fractal com curvas) sobem, crescem, ondulam e se dissolvem, sobrepostas */
    var ctx=cv.getContext('2d'), W=cv.width, H=cv.height, raf=0, ps=[], last=0, prox=0;
    var spr=[0,1,2,3].map(function(k){var im=new Image(); im.src='assets/kv/fumaca-'+k+'.png'; return im;});
    var CX=260, CY=500;
    function nova(t){return {t0:t, dur:5200+Math.random()*2600, im:spr[(Math.random()*4)|0], x:CX+(Math.random()-.5)*230, rot0:(Math.random()-.5)*0.25, drot:(Math.random()-.5)*0.35,
      s0:0.28+Math.random()*0.1, s1:0.62+Math.random()*0.22, sw:12+Math.random()*22, fs:0.6+Math.random()*0.8, fl:Math.random()<.5?-1:1, a:0.42+Math.random()*0.16};}
    function passo(t){
      if(t>prox){ps.push(nova(t)); prox=t+520+Math.random()*420;}
      ctx.clearRect(0,0,W,H); ctx.globalCompositeOperation='lighter';
      for(var i=ps.length-1;i>=0;i--){var p=ps[i], k=(t-p.t0)/p.dur; if(k>=1){ps.splice(i,1); continue;}
        var e=1-Math.pow(1-k,1.6), s=p.s0+(p.s1-p.s0)*e, y=CY-e*170, x=p.x+Math.sin(k*Math.PI*p.fs*2)*p.sw*k;
        var al=p.a*Math.sin(Math.PI*Math.min(1,k*1.15))*(k<0.12?k/0.12:1);
        if(!p.im.complete) continue;
        ctx.save(); ctx.globalAlpha=al; ctx.translate(x,y); ctx.rotate(p.rot0+p.drot*k); ctx.scale(s*p.fl,s);
        ctx.drawImage(p.im,-160,-470,320,512); ctx.restore();}
      raf=requestAnimationFrame(passo);
    }
    quandoAtiva(capa,function(){var t=performance.now(); ps=[]; for(var i=0;i<9;i++){var p=nova(t-i*650); ps.push(p);} prox=t; raf=requestAnimationFrame(passo);},
                     function(){cancelAnimationFrame(raf); ctx.clearRect(0,0,W,H);});
  }
  var gif=document.querySelector('.kvgif');
  if(gif){
    var ims=gif.querySelectorAll('.kg-pilha img'), i=0, tm=0;
    quandoAtiva(gif,function(){tm=setInterval(function(){ims[i].classList.remove('on'); i=(i+1)%ims.length; ims[i].classList.add('on');},900);},
                    function(){clearInterval(tm);});
  }
})();

/* v2.2/v5: miniaturas trocam a imagem principal do mesmo painel (ou da mesma tela) */
document.querySelectorAll('.p1-th').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();
  var box=b.closest('.painel')||b.closest('.tela'); var main=box.querySelector('.p1-main');
  box.querySelectorAll('.p1-th').forEach(function(x){x.classList.toggle('on',x===b);}); main.src=b.dataset.src;});});

/* v5: pilhas de KV (um appeal por receita) giram enquanto a tela está ativa; a lista de nomes acompanha */
document.querySelectorAll('.kg-pilha').forEach(function(pi){
  var sec=pi.closest('.tela'), ims=pi.querySelectorAll('img'), nomes=sec.querySelectorAll('.kg-nomes li'), i=0, tm=0;
  if(document.documentElement.classList.contains('pdf'))return;
  function vai(k){ims[i].classList.toggle('on',false); if(nomes[i])nomes[i].classList.toggle('on',false); i=k; ims[i].classList.toggle('on',true); if(nomes[i])nomes[i].classList.toggle('on',true);}
  nomes.forEach(function(li,k){li.addEventListener('click',function(e){e.stopPropagation();vai(k);});});
  new MutationObserver(function(){if(sec.classList.contains('ativa')){if(!tm)tm=setInterval(function(){vai((i+1)%ims.length);},1600);}else{clearInterval(tm);tm=0;}}).observe(sec,{attributes:true,attributeFilter:['class']});
});

/* Friboi: calculadora de custo por prato (P11) */
document.querySelectorAll('[data-calc]').forEach(function(c){
  var g=function(k){return parseFloat(c.querySelector('[data-c="'+k+'"]').value)||0;}, r=function(k){return c.querySelector('[data-r="'+k+'"]');};
  var brl=function(v){return 'R$ '+v.toFixed(2).replace('.',',');};
  function calc(){var preco=g('preco'),peso=g('peso'),util=g('util'),por=g('porcao');
    var pratos=por>0?Math.floor(util/por):0; r('pratos').textContent=pratos; r('custo').textContent=pratos>0?brl(preco/pratos):'R$ 0,00';}
  c.querySelectorAll('input').forEach(function(i){i.addEventListener('input',calc);i.addEventListener('keydown',function(e){e.stopPropagation();});i.addEventListener('click',function(e){e.stopPropagation();});});
  calc();
});

/* Friboi: cenários de investimento e ponto de equilíbrio */
(function(){
  var sec=document.querySelector('.inv'); if(!sec)return;
  var C=[ [36000,6400,6000,3600,7200,4800,2400],[48000,19200,18000,16200,43200,14400,12000],[60000,48000,36000,54000,162000,28800,36000] ];
  var Q=[ [null,'40 lojas','10 pontos','40 × 2 ondas','40 loja-dias','4 sessões',null],[null,'120 lojas','30 pontos','120 × 3 ondas','240 loja-dias','12 sessões',null],[null,'300 lojas','60 pontos','300 × 4 ondas','900 loja-dias','24 sessões',null] ];
  var fmt=function(v){return Math.round(v).toLocaleString('pt-BR');};
  var lns=sec.querySelectorAll('[data-linhas] .ln'), tot=sec.querySelector('[data-total]'), kg=sec.querySelector('[data-kg]'), k=1, c=12;
  function total(){var s=C[k].reduce(function(a,b){return a+b;},0);return s*1.1;}
  function desenha(){
    var v=C[k].slice(); var sub=v.reduce(function(a,b){return a+b;},0); v.push(sub*.1);
    var mx=Math.max.apply(null,v);
    lns.forEach(function(ln,i){ln.querySelector('b').textContent=fmt(v[i]);ln.querySelector('.bar i').style.width=(v[i]/mx*100)+'%';
      var em=ln.querySelector('.bar em'); if(em)em.textContent=Q[k][i]||'';});
    tot.textContent='R$ '+fmt(total());
    kg.textContent=fmt(Math.ceil(Math.round(total())/c))+' kg';
    sec.querySelectorAll('[data-cen] button').forEach(function(b){b.classList.toggle('on',+b.dataset.k===k);});
    sec.querySelectorAll('[data-eq] button').forEach(function(b){b.classList.toggle('on',+b.dataset.c===c);});
  }
  sec.querySelectorAll('[data-cen] button').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();k=+b.dataset.k;desenha();});});
  sec.querySelectorAll('[data-eq] button').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();c=+b.dataset.c;desenha();});});
  desenha();
})();

/* peças em 3D: em cada tela de peça dá para escolher a foto (render parado) ou a montagem em 3D, com barra para pausar, tocar e
   arrastar a animação (pedido do Caique, 11/12/2026). Arquivos em assets/ar, gerados por pdv3d/blender/ar.py.
   O model-viewer só é carregado na primeira tela de peça; no PDF fica o render. A escolha Foto/3D vale para as próximas peças. */
(function(){
  if(document.documentElement.classList.contains('pdf'))return;
  var mvs=[].slice.call(document.querySelectorAll('model-viewer[data-src]')); if(!mvs.length)return;
  var lib=false, modo='3d';
  function carrega(){if(lib)return;lib=true;var s=document.createElement('script');s.type='module';s.src='assets/vendor/model-viewer.min.js';document.head.appendChild(s);}
  function mmss(t){t=Math.max(0,t||0);return Math.floor(t/60)+':'+('0'+Math.floor(t%60)).slice(-2);}
  var IC_PLAY='<svg viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z"/></svg>', IC_PAUSA='<svg viewBox="0 0 24 24"><path d="M6 4h4.5v16H6zM13.5 4H18v16h-4.5z"/></svg>';
  var todos=[];
  /* no celular as telas rolam e nenhuma fica 'ativa': vale estar à vista */
  function ativa(sec){return sec.classList.contains('ativa')||sec.dataset.vis==='1';}
  /* peça sempre inteira e no centro: o alvo da câmera é o centro da peça montada e a distância vem da esfera que a envolve
     (medidas em assets/ar/enquadra.json, gravadas no HTML), recalculada pela proporção da área livre do quadro */
  function enquadra(mv){
    var R=+mv.dataset.r; if(!R)return; var w=mv.clientWidth||16, h=mv.clientHeight||9, v=30*Math.PI/180;
    var hz=2*Math.atan(Math.tan(v/2)*w/h), a=Math.min(v,hz), d=R/Math.sin(a/2)*1.04;
    var o=(mv.getAttribute('camera-orbit')||'').split(' '); mv.cameraOrbit=o[0]+' '+o[1]+' '+d.toFixed(3)+'m';
    mv.maxCameraOrbit='auto auto '+(d*1.6).toFixed(3)+'m'; mv.minCameraOrbit='auto auto '+(d*.5).toFixed(3)+'m';
  }
  if('ResizeObserver' in window){var ro=new ResizeObserver(function(es){es.forEach(function(e){enquadra(e.target);});});mvs.forEach(function(m){ro.observe(m);});}
  mvs.forEach(function(mv){
    var sec=mv.closest('.tela'), fig=mv.closest('figure');
    var c=document.createElement('div'); c.className='pdv-ctl carregando';
    c.innerHTML='<div class="pdv-modo" role="group" aria-label="Ver a peça"><button type="button" data-m="foto">Foto</button><button type="button" data-m="3d">Montagem 3D</button></div>'+
      '<div class="pdv-tl"><button type="button" class="pdv-play" aria-label="Pausar">'+IC_PAUSA+'</button>'+
      '<input type="range" min="0" max="1000" value="0" step="1" aria-label="Linha do tempo da montagem"><span class="pdv-t">0:00 / 0:00</span></div>';
    fig.appendChild(c);
    var bt=c.querySelector('.pdv-play'), rg=c.querySelector('input'), tx=c.querySelector('.pdv-t'), tocando=true, arrastando=false, voltaTocar=false, pronto=false;
    ['click','pointerdown','touchstart','keydown','wheel'].forEach(function(ev){c.addEventListener(ev,function(e){e.stopPropagation();},{passive:ev!=='keydown'&&ev!=='click'});});
    function marca(){c.querySelectorAll('[data-m]').forEach(function(b){b.classList.toggle('on',b.dataset.m===(pronto?modo:'foto'));});c.classList.toggle('so-foto',!pronto||modo==='foto');}
    function icone(){bt.innerHTML=tocando?IC_PAUSA:IC_PLAY;bt.setAttribute('aria-label',tocando?'Pausar':'Tocar');}
    function desenha(){if(!pronto)return;var d=mv.duration||1;if(!arrastando)rg.value=Math.round(mv.currentTime/d*1000);rg.style.setProperty('--p',(rg.value/10)+'%');tx.textContent=mmss(mv.currentTime)+' / '+mmss(d);}
    function laco(){desenha();if(ativa(sec)&&modo==='3d')requestAnimationFrame(laco);}
    function aplica(){
      marca();
      if(!pronto)return;
      if(modo==='foto'){fig.classList.remove('m3d');if(!mv.paused)mv.pause();}
      else{fig.classList.add('m3d');if(tocando&&ativa(sec))mv.play({repetitions:Infinity});requestAnimationFrame(laco);}
    }
    c.querySelectorAll('[data-m]').forEach(function(b){b.addEventListener('click',function(){if(!pronto)return;modo=b.dataset.m;todos.forEach(function(f){f();});});});
    bt.addEventListener('click',function(){if(!pronto)return;tocando=!tocando;icone();if(tocando){if(mv.currentTime>=mv.duration-.03)mv.currentTime=0;mv.play({repetitions:Infinity});requestAnimationFrame(laco);}else mv.pause();});
    rg.addEventListener('pointerdown',function(){if(!arrastando){arrastando=true;voltaTocar=tocando;mv.pause();}});
    rg.addEventListener('input',function(){if(!pronto)return;if(!arrastando){arrastando=true;voltaTocar=tocando;mv.pause();}mv.currentTime=rg.value/1000*mv.duration;rg.style.setProperty('--p',(rg.value/10)+'%');tx.textContent=mmss(mv.currentTime)+' / '+mmss(mv.duration);});
    function solta(){if(!arrastando)return;arrastando=false;if(voltaTocar){mv.play({repetitions:Infinity});requestAnimationFrame(laco);}}
    rg.addEventListener('change',solta);rg.addEventListener('pointerup',solta);rg.addEventListener('pointercancel',solta);
    rg.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();var v=Math.max(0,Math.min(1000,+rg.value+(e.key==='ArrowRight'?25:-25)));rg.value=v;mv.currentTime=v/1000*mv.duration;tocando=false;mv.pause();icone();desenha();}});
    todos.push(aplica);
    enquadra(mv);
    mv.addEventListener('load',function(){mv.animationName=mv.availableAnimations[0];mv.currentTime=0;enquadra(mv);mv.jumpCameraToGoal();setTimeout(function(){pronto=true;c.classList.remove('carregando');tocando=true;icone();aplica();},ativa(sec)?700:0);});
    function chk(){
      if(ativa(sec)){carrega();if(!mv.getAttribute('src'))mv.setAttribute('src',mv.dataset.src);else if(pronto){mv.currentTime=0;tocando=true;icone();aplica();}}
      else if(pronto&&!mv.paused)mv.pause();
    }
    new MutationObserver(chk).observe(sec,{attributes:true,attributeFilter:['class','data-vis']});marca();chk();
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){es.forEach(function(en){var v=en.isIntersecting&&document.documentElement.classList.contains('cel')?'1':'0';if(sec.dataset.vis!==v)sec.dataset.vis=v;});},{threshold:.35}).observe(fig);
  });
})();
