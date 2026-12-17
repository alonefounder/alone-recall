const $=(s)=>document.querySelector(s);
let SID=null, PLAN=null, RIDX=0;
const badge=(t)=>{$('#model-badge').textContent=t};
function pill(v){const cls=v>=80?'ok':v>=40?'part':'miss';const w=v>=80?'solid':v>=40?'partial':'missed';return `<span class="pill ${cls}">${w}</span>`}
$('#btn-sample').onclick=()=>{fetch('/api/sample').then(r=>r.json()).then(d=>{$('#material').value=d.text})};
$('#btn-plan').onclick=async()=>{
  badge('planning…');
  const r=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:$('#material').value})});
  if(!r.ok){badge('error');alert((await r.json()).detail||'plan failed');return}
  const d=await r.json(); SID=d.sid; PLAN=d.plan; badge((d.model.model||'model')+' via '+(d.model.provider||''));
  $('#step-input').hidden=true;$('#step-plan').hidden=false;
  $('#topic').textContent=PLAN.topic;$('#summary').textContent=PLAN.summary;
  RIDX=0;renderRecall();
};
function renderRecall(){
  const box=$('#recall-list');
  if(RIDX>=PLAN.recall_prompts.length){
    box.innerHTML='<div class="card">Free recall done. Move to the MCQ drill below.</div>';return;
  }
  const p=PLAN.recall_prompts[RIDX];
  box.innerHTML=`<div class="card"><b>Recall ${RIDX+1}/${PLAN.recall_prompts.length}</b> · <span class="badge">${p.difficulty}</span>
  <p>${p.prompt}</p>
  <textarea id="ans" rows="4" placeholder="Write from memory. No peeking. 4-6 distinct points."></textarea>
  <div class="row"><button class="primary" id="btn-grade">Check my answer</button></div>
  <div id="grade-out"></div></div>`;
  $('#btn-grade').onclick=async()=>{
    badge('grading…');
    const r=await fetch('/api/grade',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sid:SID,pid:p.id,answer:$('#ans').value})});
    const g=await r.json();badge(g.model?((g.model.model||'')+' via '+(g.model.provider||'')):badge.textContent);
    $('#grade-out').innerHTML=`<div class="card">${pill(g.score||0)} <b>${g.score||0}/100</b>
      <ul>${(g.hit_points||[]).map(h=>`<li class="hit">✔ ${h}</li>`).join('')}${(g.missed_points||[]).map(m=>`<li class="miss">✖ ${m}</li>`).join('')}</ul>
      ${g.hint?`<div class="hint">Hint: ${g.hint}</div>`:''}
      ${g.model_answer?`<p class="sub">Model answer: ${g.model_answer}</p>`:''}
      <div class="row"><button class="ghost" id="btn-next">Next recall prompt →</button></div></div>`;
    $('#btn-next').onclick=()=>{RIDX++;renderRecall();};
  };
}
$('#btn-mcq').onclick=async()=>{
  const r=await fetch('/api/next-mcq',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sid:SID})});
  const d=await r.json();
  if(d.done){$('#mcq-area').innerHTML='<div class="card">MCQ bank finished. Strong work.</div>';return}
  const m=d.mcq;
  $('#mcq-area').innerHTML=`<div class="card"><b>${m.question}</b>
  <p class="sub" style="font-size:.8rem">picked for you: ${d.why}</p>
  ${m.options.map((o,i)=>`<button class="opt" data-i="${i}">${String.fromCharCode(65+i)}. ${o}</button>`).join('')}
  <div id="mcq-out"></div></div>`;
  document.querySelectorAll('.opt').forEach(b=>b.onclick=async()=>{
    const i=+b.dataset.i;
    const r2=await fetch(`/api/answer-mcq?sid=${SID}&mid=${m.id}&chosen=${i}`,{method:'POST'});
    const a=await r2.json();
    document.querySelectorAll('.opt').forEach(x=>{x.disabled=true;const xi=+x.dataset.i;if(xi===a.answer_index)x.classList.add('correct');else if(xi===i&&!a.correct)x.classList.add('wrong')});
    $('#mcq-out').innerHTML=`<div class="card">${a.correct?'<span class="pill ok">correct</span>':'<span class="pill miss">wrong</span>'} ${a.explanation}
      <div class="row"><button class="ghost" id="btn-nm">Next question →</button></div></div>`;
    $('#btn-nm').onclick=()=>$('#btn-mcq').onclick();
  });
};
$('#btn-done').onclick=async()=>{
  const r=await fetch(`/api/done?sid=${SID}`,{method:'POST'});
  const d=await r.json();
  $('#stats').textContent=`recall avg ${d.stats.recall_avg}/100 · MCQ ${d.stats.mcq_correct}/${d.stats.mcq_total}`;
  $('#reviews-out').innerHTML=`<div class="card"><b>Retest plan (day 1 · 3 · 7)</b><ul>${d.reviews.map(v=>`<li>Day ${v.day_offset}: ${v.kind} — ${v.focus}</li>`).join('')}</ul></div>`;
};
badge('ready');
