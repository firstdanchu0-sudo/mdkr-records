/* MDKR v3 — non-home layout recovery + AP detail precision display.
 * Load last, after backend / profile / activity / album scripts.
 * Read-only: no submission, ranking, or point formulas changed.
 */
(()=>{'use strict';
  const cfg=window.MDKR_CONFIG||{};
  const db=(window.supabase?.createClient&&cfg.supabaseUrl&&cfg.supabaseAnonKey)
    ?window.supabase.createClient(cfg.supabaseUrl,cfg.supabaseAnonKey,{auth:{detectSessionInUrl:false,autoRefreshToken:false}})
    :null;
  const root=document.getElementById('view');
  if(!root)return;
  const route=()=>decodeURIComponent(location.hash.split('?')[0]||'#/');
  const params=()=>new URLSearchParams((location.hash.split('?')[1]||''));
  const profileRoute=()=>route()==='#/players'&&(params().has('me')||params().has('user'));
  const home=()=>route()==='#/'||route()==='#'||route()==='#/activity';
  let seq=0;
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&quot;'}[c]));
  function fixViewLayout(){
    // The recent-records extension leaves a two-column class on #view when players()
    // redraws #view.innerHTML directly. All non-home routes MUST be full width.
    const outside=!home();
    if(outside&&root.classList.contains('mdkr-activity-layout'))root.classList.remove('mdkr-activity-layout');
    root.classList.toggle('mdkr-v3-full',outside);
    root.classList.toggle('mdkr-v3-profile',profileRoute());
  }
  function countFor(id){
    const s=(typeof songs==='undefined'?[]:songs).find(x=>x.chart_id===id);
    const value=Number(s?.note_count);
    return Number.isSafeInteger(value)&&value>0?value:null;
  }
  function compute(detail,notes){
    if(!Number.isFinite(Number(detail))||Number(detail)<0||!notes)return null;
    // MDKR-specific precision is only for ALL PERFECT (AP) records.
    return Math.max(90,Math.min(100,100-Number(detail)/notes*10));
  }
  const fmt=x=>x.toFixed(4)+'%';
  function pill(value){
    const el=document.createElement('span');el.className='mdkr-v3-precision';el.textContent='정밀도 '+fmt(value);return el;
  }
  function annotateProfileRows(){
    const tables=[...root.querySelectorAll('.panel')].filter(p=>p.querySelector('h3')?.textContent.trim()==='최근 제출 기록');
    for(const panel of tables){
      for(const tr of panel.querySelectorAll('tbody tr')){
        if(tr.dataset.mdkrV3Precision)return;
        tr.dataset.mdkrV3Precision='1';
        const cells=tr.querySelectorAll('td');
        if(cells.length<4||cells[1].textContent.trim()!=='AP')continue;
        if(!/승인 완료/.test(cells[4]?.textContent||''))continue;
        const href=cells[0].querySelector('a[href^="#/chart/"]')?.getAttribute('href');
        if(!href)continue;
        const chartId=decodeURIComponent(href.slice('#/chart/'.length).split('?')[0]);
        const notes=countFor(chartId);if(!notes)continue;
        const match=cells[2].textContent.match(/^\s*([\d,]+)/);if(!match)continue;
        const value=compute(Number(match[1].replaceAll(',','')),notes);
        if(value!==null)cells[2].append(pill(value));
      }
    }
  }
  async function profileRows(id){
    if(!db)return [];
    const rows=[];
    for(let start=0;start<10000;start+=1000){
      const {data,error}=await db.from('mdkr_rankings').select('chart_id,judge,detail_score,early,late,great,miss').eq('user_id',id).range(start,start+999);
      if(error)throw error;
      rows.push(...(data||[]));
      if(!data||data.length<1000)break;
    }
    return rows;
  }
  async function addProfilePrecision(){
    const thisRun=++seq;
    fixViewLayout();if(!profileRoute())return;
    const grid=root.querySelector('.profile-head .profile-grid');
    if(!grid||grid.querySelector('.mdkr-v3-precision-box'))return;
    const box=document.createElement('div');box.className='statbox mdkr-v3-precision-box';
    box.innerHTML='<strong>—</strong><small>평균 세부 정밀도</small><div class="mdkr-v3-precision-helper">AP 채보 기준 · 계산 중</div>';
    grid.append(box);
    annotateProfileRows();
    const p=params();let userId=p.get('user');
    if(!userId&&p.has('me')&&db){
      try{const {data}=await db.auth.getUser();userId=data?.user?.id||null}catch{}
    }
    if(!userId||!db)return;
    try{
      const ranks=await profileRows(userId);
      if(thisRun!==seq||!profileRoute()||!box.isConnected)return;
      const ap=ranks.filter(x=>x.judge==='AP'),matched=[];
      for(const r of ap){
        const noteCount=countFor(r.chart_id);
        if(!noteCount)continue;
        const detail=Number.isFinite(Number(r.detail_score))?Number(r.detail_score):
          (Number(r.early||0)+Number(r.late||0)+Number(r.great||0)+Number(r.miss||0)*2);
        const value=compute(detail,noteCount);if(value!=null)matched.push(value);
      }
      box.querySelector('strong').textContent=matched.length?fmt(matched.reduce((a,b)=>a+b,0)/matched.length):'—';
      box.querySelector('.mdkr-v3-precision-helper').textContent=matched.length
        ?`AP ${matched.length}곡 / 전체 ${ap.length}곡 · 노트 수 확인된 채보만 계산`
        :'노트 수 확인된 AP 채보 없음';
    }catch(e){if(box.isConnected)box.querySelector('.mdkr-v3-precision-helper').textContent='정밀도 통계 조회 실패';console.warn('[MDKR precision]',e)}
  }
  async function addChartPrecision(chartId){
    fixViewLayout();
    if(!route().startsWith('#/chart/')||decodeURIComponent(route().slice(8))!==chartId)return;
    const notes=countFor(chartId),detail=root.querySelector('.detail');
    if(!detail)return;
    if(!detail.querySelector('.mdkr-v3-note-info')){
      const el=document.createElement('div');el.className='mdkr-v3-note-info';
      el.textContent=notes?`세부 정밀도 기준 · ${notes.toLocaleString('ko-KR')}노트`:'세부 정밀도 · 노트 수 확인 중';
      const info=detail.children[1]||detail;
      info.append(el);
    }
    if(!db||!notes)return;
    try{
      const {data,error}=await db.from('mdkr_rankings').select('user_id,judge,detail_score,early,late,great,miss,rank').eq('chart_id',chartId).order('rank',{ascending:true}).limit(100);
      if(error)throw error;
      if(!route().startsWith('#/chart/')||decodeURIComponent(route().slice(8))!==chartId)return;
      const body=root.querySelector('#ranksbody');if(!body)return;
      const byUser=new Map((data||[]).map(x=>[String(x.user_id),x]));
      const headers=[...root.querySelectorAll('.ranks thead th')].map(x=>x.textContent.trim());
      const column=headers.findIndex(s=>s.includes('세부'));const fallback=headers.findIndex(s=>s.includes('E / L')||s.includes('EARLY'));
      const targetCol=column>=0?column:fallback;
      for(const tr of body.querySelectorAll('tr')){
        if(tr.querySelector('.mdkr-v3-precision'))continue;
        const userHref=tr.querySelector('a[href^="#/players?user="]')?.getAttribute('href');
        if(!userHref)continue;
        const uid=new URLSearchParams(userHref.split('?')[1]||'').get('user');
        const r=byUser.get(uid);if(!r||r.judge!=='AP')continue;
        const detailValue=Number(r.detail_score??(Number(r.early||0)+Number(r.late||0)+Number(r.great||0)+Number(r.miss||0)*2));
        const value=compute(detailValue,notes);
        const cells=tr.querySelectorAll('td');
        if(value!=null&&targetCol>=0&&cells[targetCol])cells[targetCol].append(pill(value));
      }
    }catch(e){console.warn('[MDKR chart precision]',e)}
  }
  // Wrap only render endpoints; preserve the existing backend and other wrappers.
  if(typeof players==='function'){
    const original=players;
    players=async function(...args){
      const result=await original.apply(this,args);
      fixViewLayout();
      if(profileRoute())await addProfilePrecision();
      return result;
    };
  }
  if(typeof chartPage==='function'){
    const original=chartPage;
    chartPage=async function(id){
      const result=await original.call(this,id);
      await addChartPrecision(id);
      return result;
    };
  }
  // Also handle auth-driven direct rerenders and the old two-column class.
  new MutationObserver(()=>{fixViewLayout();if(profileRoute())annotateProfileRows()}).observe(root,{childList:true});
  window.addEventListener('hashchange',()=>{seq++;fixViewLayout()});
  fixViewLayout();
})();
