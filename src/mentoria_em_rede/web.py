"""UI: azul-noite, pares conectados por linhas e trilha de encontros."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 216 · Mentoria em Rede</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,sans-serif;color:#e0f2fe;min-height:100vh;
background:radial-gradient(900px 540px at 15% -10%,#1e3a8a 0,transparent 55%),
radial-gradient(760px 480px at 95% 0,#312e81 0,transparent 50%),#04081f}
header{padding:26px 32px 4px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{margin:0;font-size:30px;letter-spacing:-.5px}h1 span{color:#38bdf8}
.sub{color:#93b4e8;width:100%;margin:2px 0 0}
nav{display:flex;gap:8px;margin-left:auto;flex-wrap:wrap}
nav button{background:#ffffff10;border:1px solid #ffffff26;color:#dbeafe;border-radius:999px;
padding:8px 18px;font:inherit;cursor:pointer}
nav button.ativo{background:linear-gradient(90deg,#2563eb,#38bdf8);border-color:transparent;
color:#fff;font-weight:800;box-shadow:0 0 24px #38bdf855}
main{padding:18px 32px 36px;max-width:1280px;margin:auto;display:grid;gap:18px}
.vidro{background:linear-gradient(160deg,#ffffff14,#ffffff06);border:1px solid #ffffff22;
border-radius:24px;padding:22px;backdrop-filter:blur(12px)}
.meta{color:#93b4e8;font-size:14px}
.grande{font-size:84px;font-weight:850;line-height:.95;letter-spacing:-3px;color:#38bdf8}
.rede{position:relative;min-height:340px}
.no{position:absolute;transform:translateY(-50%);background:#0b1533ee;border:1px solid #38bdf855;
border-radius:16px;padding:10px 16px;min-width:190px;z-index:2}
.no b{display:block;font-size:16px}.no small{color:#93b4e8}
.no.mentor{left:0}.no.mentorado{right:0;text-align:right}
.no.destaque{border-color:#38bdf8;box-shadow:0 0 22px #38bdf866}
svg.linhas{position:absolute;inset:0;width:100%;height:100%;z-index:1}
.trilha{display:flex;gap:0;align-items:flex-start;overflow-x:auto;padding:8px 0}
.ponto{min-width:170px;position:relative;padding:26px 14px 0 0}
.ponto::before{content:"";position:absolute;top:8px;left:0;width:15px;height:15px;border-radius:50%;
background:#38bdf8;box-shadow:0 0 14px #38bdf8}
.ponto::after{content:"";position:absolute;top:14px;left:16px;right:0;height:2px;
background:linear-gradient(90deg,#38bdf8,#38bdf822)}
.ponto b{color:#7dd3fc}
.chip{display:inline-block;border-radius:999px;padding:2px 11px;font-size:12px;font-weight:700;background:#38bdf826;color:#7dd3fc}
.chip.atrasado{background:#fb923826;color:#fdba74}.chip.sem-encontro{background:#818cf826;color:#a5b4fc}
select,textarea{width:100%;background:#08102bcc;color:#e0f2fe;border:1px solid #ffffff2a;
border-radius:14px;padding:12px;font:inherit}
textarea{min-height:110px;font:12px ui-monospace,monospace}
button.acao{background:linear-gradient(90deg,#2563eb,#38bdf8);color:#fff;border:0;border-radius:999px;
padding:11px 24px;font:inherit;font-weight:800;cursor:pointer;box-shadow:0 0 24px #38bdf844}
</style></head><body>
<header><h1>ARA 216 · Mentoria <span>em Rede</span></h1><nav id="filtros"></nav>
<p class="sub" id="sub">conectar mentores e mentorados com acompanhamento · 127.0.0.1:2160</p></header>
<main>
<section class="vidro" style="display:flex;gap:22px;align-items:center;flex-wrap:wrap">
<div><div class="meta">pares conectados</div><div class="grande" id="total">–</div></div>
<div><p id="resumo" style="font-size:18px;margin:0"></p><p class="meta" id="sem"></p></div>
</section>
<section class="vidro"><h2 style="margin:0">A rede de pares</h2>
<p class="meta">Mentores à esquerda, mentorados à direita; cada linha é um par (cor = status da trilha). Clique num par na lista para destacar.</p>
<div class="rede" id="rede"></div>
<div id="pares"></div></section>
<section class="vidro"><h2 style="margin:0">Trilha de encontros</h2>
<p class="meta">Escolha um par para ver a jornada encontro a encontro.</p>
<select id="seletor" aria-label="Escolher par"></select>
<div class="trilha" id="trilha"></div>
<p class="meta" id="proximo"></p></section>
<section class="vidro"><h2 style="margin-top:0">Parear seu programa</h2>
<p class="meta">Cole um JSON com <code>programa</code>, <code>referencia</code>, <code>mentores</code>
(áreas, capacidade, interesses), <code>mentorados</code> (área, objetivo, interesses) e
<code>encontros</code> já realizados. Tudo local.</p>
<textarea id="entrada" aria-label="JSON do programa de mentoria"></textarea>
<p><button class="acao" id="parear">Conectar a rede</button> <span class="meta" id="erro"></span></p></section>
</main>
<script>
let dados=null,filtro='todas',sel=0;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const cores={'em-dia':'#38bdf8',atrasado:'#fb923c','sem-encontro':'#818cf8'};
function desenhar(){
 const pares=dados.pares.filter(p=>filtro==='todas'||p.area===filtro);
 const mentores=[...new Set(pares.map(p=>p.mentor))];
 const mentorados=[...new Set(pares.map(p=>p.mentorado))];
 const altura=Math.max(340,Math.max(mentores.length,mentorados.length)*86+40);
 const rede=document.getElementById('rede');rede.style.height=altura+'px';
 const yDe=(lista,nome)=>{const i=lista.indexOf(nome);
  return lista.length===1?altura/2:56+i*(altura-112)/(lista.length-1);};
 let html='<svg class="linhas" viewBox="0 0 1000 '+altura+'" preserveAspectRatio="none">';
 pares.forEach((p,i)=>{const y1=yDe(mentores,p.mentor),y2=yDe(mentorados,p.mentorado);
  html+='<path d="M250 '+y1+' C 480 '+y1+', 520 '+y2+', 750 '+y2+'" fill="none" stroke="'+cores[p.status]+
   '" stroke-width="'+(i===sel?4.5:2.2)+'" opacity="'+(i===sel?1:.55)+'"/>';});
 html+='</svg>';
 mentores.forEach(n=>{const carga=dados.carga_mentores.find(c=>c.nome===n);
  html+='<div class="no mentor" style="top:'+yDe(mentores,n)+'px"><b>'+esc(n)+'</b><small>mentor(a) · '+
   (carga?carga.mentorados+'/'+carga.capacidade+' mentorado(s)':'')+'</small></div>';});
 mentorados.forEach(n=>{const p=pares.find(x=>x.mentorado===n);
  html+='<div class="no mentorado" style="top:'+yDe(mentorados,n)+'px"><b>'+esc(n)+'</b><small>'+
   esc(p.area)+' · '+esc(p.objetivo)+'</small></div>';});
 rede.innerHTML=html||'<p class="meta">Nenhum par nesta área.</p>';
 document.getElementById('pares').innerHTML=pares.map((p,i)=>
  '<p style="cursor:pointer" data-i="'+i+'"><span class="chip '+p.status+'">'+p.status+'</span> <b>'+
  esc(p.mentor)+' ⟷ '+esc(p.mentorado)+'</b> <span class="meta">['+esc(p.area)+'] compatibilidade '+
  p.compatibilidade+' · '+p.total_encontros+' encontro(s) · próximo sugerido '+p.proximo_sugerido+'</span></p>').join('');
 document.querySelectorAll('#pares p').forEach(e=>e.onclick=()=>{sel=+e.dataset.i;desenhar();trilha();});
 const seletor=document.getElementById('seletor');
 seletor.innerHTML=pares.map((p,i)=>'<option value="'+i+'">'+esc(p.mentor)+' ⟷ '+esc(p.mentorado)+'</option>').join('');
 seletor.value=sel;}
function trilha(){
 const pares=dados.pares.filter(p=>filtro==='todas'||p.area===filtro);
 const p=pares[sel];if(!p)return;
 document.getElementById('trilha').innerHTML=p.encontros.length?p.encontros.map(e=>
  '<div class="ponto"><b>'+e.data+'</b><br>'+esc(e.tema)+'</div>').join(''):
  '<p class="meta">Nenhum encontro ainda — a trilha começa com o primeiro café. ☕</p>';
 document.getElementById('proximo').textContent='Próximo encontro sugerido: '+p.proximo_sugerido+
  ' (ritmo quinzenal; atrasado = mais de 21 dias sem encontro).';}
function mostrar(d){dados=d;sel=0;
 document.getElementById('total').textContent=d.total_pares;
 document.getElementById('resumo').textContent=d.resumo_status['em-dia']+' em dia · '+
  d.resumo_status.atrasado+' atrasado(s) · '+d.resumo_status['sem-encontro']+' sem encontro ainda.';
 document.getElementById('sem').textContent=d.sem_par.length?
  'Sem par: '+d.sem_par.map(s=>s.nome+' ('+s.motivo+')').join(' · '):'Todo mundo com par. 🎉';
 document.getElementById('sub').textContent=d.programa+' · referência '+d.referencia+' · 127.0.0.1:2160';
 const areas=['todas',...new Set(d.pares.map(p=>p.area))];
 document.getElementById('filtros').innerHTML=areas.map(a=>
  '<button data-a="'+esc(a)+'" class="'+(a===filtro?'ativo':'')+'">'+esc(a)+'</button>').join('');
 document.querySelectorAll('#filtros button').forEach(b=>b.onclick=()=>{filtro=b.dataset.a;sel=0;mostrar(dados)});
 desenhar();trilha();}
document.getElementById('seletor').onchange=e=>{sel=+e.target.value;desenhar();trilha();};
fetch('/api/demo').then(r=>r.json()).then(mostrar);
document.getElementById('parear').onclick=async()=>{
 const r=await fetch('/api/parear',{method:'POST',body:document.getElementById('entrada').value});
 const d=await r.json();
 document.getElementById('erro').textContent=d.erro?('⚠️ '+d.erro):'';
 if(!d.erro){filtro='todas';mostrar(d);}};
</script></body></html>
"""
