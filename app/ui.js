(() => {
'use strict';
const $ = selector => document.querySelector(selector);
const auth = window.TEM4Auth;
const view = $('#view');
const frame = $('#words');
const file = 'TEM4与考研英语一熟词僻义词汇全集.html';
const legacy = window.legacyQuestions || [];
const lexical = window.TEM4_WORD_PRACTICE || {legacy:{},questions:[]};
const pack = window.TEM4_GRAMMAR || {topics:[], questions:[]};
const revised = window.TEM4_SUPPLEMENT || {pack:{topics:[],questions:[]},index:{sections:[],sets:[],vocab:[]}};
const book = revised.index;
const supplemental = revised.pack;
const knowledge = window.TEM4_KNOWLEDGE || [];
const transfer = window.TEM4_TRANSFER || {sets:[],questions:[]};
const transferLabel = transfer.sets.length > 1 ? `${transfer.sets.length} 套` : (transfer.sets[0]?.name || '分套复盘');
const standardIds = new Set(pack.topics.map(t=>t.id));
const supplementalIds = new Set(supplemental.questions.map(q=>q.id));
const panels = {home:'首页',words:'词库',train:'训练',wrong:'错题',me:'我的'};
const paths = {
  home:'M3 10L12 3L21 10V21H15V14H9V21H3Z',
  words:'M12 6Q8 3 2 4V19Q8 18 12 21Q16 18 22 19V4Q16 3 12 6V21',
  train:'M19 10V20H4V5H13 M10 11L19 2L22 5L13 14L9 15Z',
  wrong:'M6 3H20V21H6Q3 21 3 18V6Q3 3 6 3ZM3 18Q3 15 6 15H20M9 7L13 11M9 11L13 7',
  me:'M3 21C3 11 21 11 21 21M16 7A4 4 0 1 1 8 7A4 4 0 1 1 16 7Z',
  sun:'M16 12A4 4 0 1 1 8 12A4 4 0 1 1 16 12ZM12 1v3M12 20v3M1 12h3M20 12h3M4 4l2 2M18 18l2 2M20 4l-2 2M6 18l-2 2',
  moon:'M21 14A9 9 0 0 1 10 3A9 9 0 1 0 21 14Z',
  arrow:'M4 12H20M14 6L20 12L14 18',
  right:'M9 6L15 12L9 18',
  clock:'M22 12A10 10 0 1 0 2 12A10 10 0 1 0 22 12ZM12 6V12L16 14',
  grammar:'M3 4H21V18H10L5 22V18H3ZM7 9H17M7 13H13',
  date:'M4 5H20V21H4ZM4 10H20M8 3V7M16 3V7',
  check:'M4 12L9 17L20 6'
};
const icon = name => `<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.8" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const blank = () => ({grammar:{},topics:{},attempts:{},mistakes:{},notes:{}});
const guest = blank();
let state = guest, status = {owner:false}, page = '', active, deck, topics, library, anchor;
let filter = 'pending', noticeTimer, inTransition = false, saveQueue = Promise.resolve();
let topicChoice = '', sourceChoice = 'all', modeChoice = 'random', feedback = 'instant', count = 10;
let knowledgeQuery = '', knowledgeFocus = '';
let transferSet = '', transferQuery = '';
let theme = 'light', bookFilter = 'all', bookQuery = '';
try { theme = localStorage.getItem('compendium_theme') === 'dark' ? 'dark' : 'light'; } catch {}
document.documentElement.dataset.theme = theme;
const now = () => Date.now();
const day = ms => new Date(ms).toLocaleDateString('sv-SE');
const uid = () => Array.from(crypto.getRandomValues(new Uint32Array(4)), x=>x.toString(16).padStart(8,'0')).join('');
const percent = items => items.length ? Math.round(100 * items.filter(a=>a.correct).length / items.length) + '%' : '—';
const due = item => !item.mastered && item.due <= now();
const errors = () => Object.values(state.mistakes).filter(m=>!m.hidden && (deck.has(m.id) || state.notes[m.id]));
const byId = id => deck.get(id) || state.notes[id];
const attempts = () => Object.values(state.attempts);
const pick = (array, n) => {
  const shuffled = array.slice();
  for(let i=shuffled.length-1;i>0;i--){
    const j = Math.floor(Math.random()*(i+1));
    [shuffled[i],shuffled[j]] = [shuffled[j],shuffled[i]];
  }
  return shuffled.slice(0,n);
};
function indexData() {
  topics = new Map();
  for (const t of [...pack.topics,...supplemental.topics,...Object.values(state.topics)]) {
    if (!topics.has(t.id)) topics.set(t.id,t);
  }
  for (const r of transfer.sets) topics.set('transfer-'+r.id,{id:'transfer-'+r.id,title:r.name,reviewOnly:true});
  deck = new Map();
  for (const q of [...legacy,...pack.questions,...supplemental.questions,...lexical.questions,...transfer.questions,...Object.values(state.grammar)]) {
    if (deck.has(q.id)) continue;
    const category = topics.get(q.topicId)?.title || q.category || '其他';
    const answer = typeof q.answer === 'number' ? q.answer : 'ABCD'.indexOf(q.answer);
    const pool = q.scope || (supplementalIds.has(q.id) ? 'supplement' : state.grammar[q.id] ? 'private' : 'grammar');
    deck.set(q.id, {...q,...lexical.legacy[q.id],category,answer,pool});
  }
}
function toast(msg) {
  clearTimeout(noticeTimer);
  $('#notice').textContent = msg;
  $('#notice').hidden = false;
  noticeTimer = setTimeout(()=>$('#notice').hidden=true,4500);
}
function identity() {
  $('#identity').innerHTML = `<a href="#me"><span class="badge">${icon('me')}</span><span>${status.owner?'个人账户':'公开预览'}<small>${status.owner ? (status.pending?'有更改待同步':'查看同步状态') : '进度仅本次有效'}</small></span></a>`;
}
function save() {
  if (!status.owner) return;
  const snapshot = state;
  saveQueue = saveQueue.then(async()=>{
    if(snapshot !== state || !status.owner) return;
    const next = await auth.save(snapshot);
    if(snapshot === state) { status = next; identity(); }
  }).catch(()=>toast('同步未完成，请到「我的」重试。'));
}
function record(q,choice,correct,session) {
  const at = now();
  state.attempts[uid()] = {qid:q.id,choice,correct,session,updatedAt:at};
  const m = state.mistakes[q.id];
  if (m || !correct) {
    // Repeated correct answers within one interval cannot inflate mastery.
    const stage = correct ? Math.min(4, (m.stage || 0) + Number(due(m))) : 0;
    const next = [1,3,7,14,30][stage];
    state.mistakes[q.id] = {
      id:q.id, stage, lastWrong:correct ? m.lastWrong : choice,
      times:(m?.times || 0) + Number(!correct),
      mastered:correct && (m.mastered || stage >= 4),
      due:correct && !due(m) ? m.due : at + next * 86400000,
      updatedAt:at
    };
  }
}
function heading(title,label) {
  return `<header><div><small class="eyebrow">${label}</small><h1>${title}</h1></div>
    <div class="tools"><span class="date">${icon('date')}${new Date().toLocaleDateString('zh-CN',{month:'long',day:'numeric',weekday:'short'})}</span>
    <button class="square" data-act="theme" aria-label="切换明暗主题">${icon(theme==='light'?'moon':'sun')}</button></div></header>`;
}
const link = (hash,label) => `<a class="link" href="#${hash}">${label} ${icon('right')}</a>`;
const action = (act,label,cls='primary',id='') => `<button type="button" data-act="${act}" data-id="${esc(id)}" class="${cls}">${label}</button>`;
function home() {
  const today = attempts().filter(a=>day(a.updatedAt) === day(now()));
  const done = today.length, review = errors().filter(due).length;
  const cards = [
    ['words','熟词僻义','524 张词卡','words'],
    ['grammar','语法专项',`${knowledge.length || standardIds.size} 个专题 · 查知识点`,'knowledge'],
    ['wrong','错题复习',`${review} 题待复习`,'wrong'],
    ...(transfer.sets.length?[['grammar','讲题复盘',`${transferLabel} · ${transfer.questions.length} 道举一反三`,'review']]:[])
  ];
  const rows = [
    ['main','熟词僻义自测','Part 1–6'],
    ['tem4-50','专四偏难辨析','Part 8'],
    ['vocab-practice','专四词汇辨析 · 新题','华研资料与历年考法 · 原创练习'],
    ['transfer','讲题复盘 · 巩固练习',`${transferLabel} · 原创练习`],
    ['grammar','语法与句法','原创练习'],
    ['supplement','原创专项补练','按资料考点编写'],
    ['private','个人题库','仅本人']
  ];
  return heading('今日学习','STUDY ROOM') + `
  <div class="hero-grid">
    <section class="hero"><small>DAILY PRACTICE</small>
      <h2>${active && !active.done ? '接着上次练习' : '每日一练'}</h2>
      <p>${active && !active.done?`已完成 ${active.choices.filter(c=>c!=null).length} / ${active.list.length} 题`:'随机抽取 10 题，做完即看解析'}</p>
      ${action('quick', (active && !active.done?'继续练习':'开始练习') + icon('arrow'),'white')}
    </section>
    <section class="card summary">
      <div class="row"><h2>今日进度</h2>${link('me','统计')}</div>
      <div class="progressbox">
        <div class="ring" style="--fill:${Math.min(100,done*10)}%"><strong>${done}</strong><small>目标 10 题</small></div>
        <div><strong>${percent(today)}</strong><small>正确率</small></div>
      </div>
    </section>
  </div>
  <h2 class="section">学习入口</h2>
  <div class="quick-grid${transfer.sets.length?' has-review':''}">${cards.map(([i,t,sub,url])=>`
    <a href="#${url}" class="card shortcut"><span class="tile ${i}">${icon(i)}</span><span><b>${t}</b><small>${sub}</small></span>${icon('right')}</a>`).join('')}</div>
  <a href="#train/index" class="card shortcut index-shortcut">
    <span class="tile">${icon('words')}</span>
    <span><b>专四资料页码索引</b><small>${book.sections.length} 节语法 · ${book.sets.length} 套模拟 · ${supplemental.questions.length} 道原创补练</small></span>
    ${icon('right')}
  </a>
  <div class="row section"><h2>我的题库</h2>${link('train','自定义训练')}</div>
  <div class="card banks">${rows.map(([pool,title,label])=>{
    const qs = [...deck.values()].filter(q=>q.pool===pool);
    if (!qs.length) return '';
    const seen = new Set(attempts().map(a=>a.qid));
    const n = qs.filter(q=>seen.has(q.id)).length;
    return `<a href="#train/${pool}" class="bank"><div><b>${title}</b><small>${label}</small></div><progress aria-label="${title}练习进度" value="${n}" max="${qs.length}"></progress><span>${n} / ${qs.length} 题</span>${icon('right')}</a>`;
  }).join('')}</div>
  ${status.owner?'':'<p class="foot">公开预览 · 进度只保留到刷新页面为止。<a href="#me">个人账户</a></p>'}`;
}

const sourceNames = {all:'全部题库',main:'熟词僻义自测','tem4-50':'专四偏难辨析','vocab-practice':'专四词汇辨析 · 新题',grammar:'原创语法练习',supplement:'原创专项补练',transfer:'讲题复盘 · 巩固练习',private:'个人题库'};
const pools = () => [...deck.values()].filter(q=>sourceChoice==='all' || sourceChoice===q.pool);
const chapter = q => q.topicId ? q.category : q.pool==='main' ? q.source.split(' · ')[0]+' · 熟词僻义' : q.category;
const option = (value,label,current) => `<option value="${esc(value)}" ${value===current?'selected':''}>${esc(label)}</option>`;
const segment = (name,values,current) => `<div class="segment">${Object.entries(values).map(([id,label])=>
  `<label><input type="radio" name="${name}" value="${esc(id)}" ${id===current?'checked':''}><span>${esc(label)}</span></label>`).join('')}</div>`;
function selection() {
  const list = pools();
  if (modeChoice==='topic') return list.filter(q=>chapter(q)===topicChoice);
  if (modeChoice==='set') return list.slice(Number(topicChoice)*20,Number(topicChoice)*20+20);
  return list;
}
function grammarCard(t) {
  if (!t || t.reviewOnly) return '';
  return `<details class="lesson"><summary>${esc(t.title)} · 知识点</summary>
    <p>${esc(t.summary)}</p><b>${esc(t.pattern)}</b>
    <p lang="en">${esc(t.example)}</p>${esc(t.translation)}
    ${t.trap ? `<p class="hint">易错点：${esc(t.trap)}</p>`:''}</details>`;
}
function launcher() {
  const list = pools();
  const isSet = modeChoice==='set';
  const choices = isSet
    ? Array.from({length:Math.ceil(list.length/20)},(_,i)=>[String(i),`第 ${i+1} 套 · 第 ${20*i+1}–${Math.min(20*i+20,list.length)} 题`])
    : [...new Set(list.map(chapter))].map(c=>[c,`${c}（${list.filter(q=>chapter(q)===c).length} 题）`]);
  if (!choices.some(([k])=>k===topicChoice)) topicChoice = choices[0]?.[0] || '';
  const chosen = selection();
  const size = isSet ? chosen.length : Math.min(count,chosen.length);
  return heading('习题训练','PRACTICE')+`<div class="index-toolbar">${link('knowledge','语法知识库')}${transfer.sets.length?link('review','讲题复盘'):''}${link('train/index','查阅资料页码索引')}</div><section class="card form">
    <h2>设置练习</h2>
    <label>题库<select id="pool">${Object.entries(sourceNames).map(([s,label])=>{
      const n=[...deck.values()].filter(q=>s==='all'||q.pool===s).length;
      return n ? option(s, `${label}（${n} 题）`,sourceChoice):'';
    }).join('')}</select></label>
    <fieldset><legend>组题方式</legend>${segment('mode',{random:'随机抽题',topic:'专项训练',set:'套卷练习'},modeChoice)}</fieldset>
    ${modeChoice==='random'?'':`<label>${isSet?'按题库顺序分卷，每卷最多 20 题':'选择专项'}<select id="chapter">${choices.map(([id,label])=>option(id,label,topicChoice)).join('')}</select></label>`}
    ${isSet?'':`<label>题量<select id="size">${[5,10,15,20,30,50,100000].map(n=>option(n,n===100000?'全部':n+' 题',count)).join('')}</select></label>`}
    <fieldset><legend>批改方式</legend>${segment('feedback',{instant:'即时反馈',submit:'交卷批改'},feedback)}</fieldset>
    <button class="primary" data-act="begin" ${size?'':'disabled'}>开始练习 · ${size} 题 ${icon('arrow')}</button>
    ${modeChoice==='topic'?grammarCard(topics.get(chosen[0]?.topicId)):''}
  </section>
  <p class="foot">${legacy.length} 道原站自测题 + ${pack.questions.length} 道原创语法题 + ${supplemental.questions.length} 道原创专项补练 + ${lexical.questions.length} 道词汇新题${transfer.questions.length?' + '+transfer.questions.length+' 道复盘巩固':''}。线上套卷为练习分组，并非原 PDF 模拟套卷或历年真题。</p>`;
}
function explanation(q,choice) {
  const right = q.answer===choice;
  const lexicalItem=['main','tem4-50','vocab-practice','transfer'].includes(q.pool) || ['book-near-words','book-phrasal-verbs'].includes(q.topicId);
  const detailed=Array.isArray(q.explanations) && q.explanations.length===4;
  return `<div class="feedback ${right?'yes':'no'}"><b>${choice==null?'未作答':right?'回答正确':'回答错误'} · 正确答案 ${'ABCD'[q.answer]} ${esc(q.options[q.answer])}</b>
    <p>${esc(q.explanation)}</p></div>
    ${q.translation?`<p class="question-translation"><b>整句翻译：</b>${esc(q.translation)}</p>`:''}
    ${detailed?`<details class="option-analysis" ${lexicalItem?'open':''}><summary>逐项详解</summary>
      <ol>${q.explanations.map((s,i)=>`<li><b>${'ABCD'[i]}. ${esc(q.options[i])}${i===q.answer?'（正解）':''}</b><p>${esc(s)}</p></li>`).join('')}</ol>
      </details>`:''}
    ${q.reference?`<small class="muted">参考考点：${esc(q.reference)}（本题为原创）</small>`:''}
    ${grammarCard(topics.get(q.topicId))}
    ${q.pool==='transfer'&&q.topicId?link('review/'+q.topicId.replace('transfer-',''),'回到本套考点'):''}
    ${q.pool==='main'||q.pool==='tem4-50'?action('locate','在词库中查看原题','link',q.id):''}`;
}
function begin(list, grading='instant') {
  if (!list.length) return toast('暂时没有可用的题目。');
  if (active && !active.done && !confirm('要结束当前练习并另开一组吗？未交卷的答案不会保留。')) return;
  active = {list,grading,id:uid(),i:0,done:false,choices:Array(list.length).fill(null)};
  go('train');
}
function finish() {
  const a=active;
  if (!a || a.done) return;
  const unanswered = a.choices.filter(c=>c==null).length;
  if(unanswered && !confirm(`还有 ${unanswered} 题没答，交卷后将按错题记录。确认交卷吗？`)) return;
  a.done=true;
  a.list.forEach((q,i)=>{
    if(a.grading==='submit' || a.choices[i]==null) record(q,a.choices[i],q.answer===a.choices[i],a.id);
  });
  save();
  a.i=Math.max(0,a.list.findIndex((q,i)=>q.answer!==a.choices[i]));
  render(true);
}


const normalizeNote = value => String(value ?? '').normalize('NFKC').toLowerCase()
  .replace(/[’‘]/g,"'").replace(/\s+/g,' ').trim();
const noteText = p => normalizeNote(Object.values(p).join(' '));
function updateKnowledge() {
  const query = normalizeNote(knowledgeQuery);
  const words = query.split(' ').filter(Boolean);
  const pageNo = Number(/^(?:pdf\s*)?(\d+)(?:\s*页)?$/.exec(query)?.[1]);
  const exact = pageNo ? knowledge.filter(ch=>+ch.pdf===pageNo||+ch.drill===pageNo) : [];
  const hits = p => words.length && words.every(word=>noteText(p).includes(word));
  const cueHit = p => query.length>1 && normalizeNote(p.cue).includes(query);
  const exactForms = !pageNo && words.length && knowledge.some(ch=>ch.points.some(cueHit));
  const found = exact.length ? exact : knowledge.filter((ch,i) => {
    if (pageNo) return +ch.pdf<=pageNo && pageNo < +(knowledge[i+1]?.pdf ?? book.vocab[0]?.first ?? 104);
    if (exactForms) return ch.points.some(cueHit);
    const chapterLabel = normalizeNote([ch.title,ch.focus,...ch.tags].join(' '));
    return words.every(word=>chapterLabel.includes(word)) || ch.points.some(hits);
  });
  $('#knowledge-count').textContent = knowledgeQuery.trim()
    ? `找到 ${found.length} 个专题`
    : `全部 ${knowledge.length} 个专题 · ${knowledge.reduce((n,ch)=>n+ch.points.length,0)} 条考点与用法`;
  $('#knowledge-results').innerHTML = found.length ? found.map(ch=>{
    const matching = words.length && !pageNo ? ch.points.filter(exactForms ? cueHit : hits) : [];
    const points = matching.length ? [...matching, ...ch.points.filter(p=>!matching.includes(p))] : ch.points;
    return knowledgeCard(ch,ch.id===knowledgeFocus || !!words.length && found.length===1,points,matching.length);
  }).join('')
    : `<p class="card empty">${knowledge.length?'没有找到这个考点。试试「非谓语」、英文结构或页码。':'知识库暂时不可用。'} ${link('train/index','查资料页码')}</p>`;
}
function knowledgeCard(ch, open, points, matches) {
  const drills = ch.practice.flatMap(id => ['grammar','supplement'].map(pool => {
    const n = [...deck.values()].filter(q=>q.pool===pool && q.topicId===id).length;
    if(!n || !topics.has(id)) return '';
    return link(`train/${pool}/${encodeURIComponent(id)}`,
      `${esc(topics.get(id).title)} · ${pool==='grammar'?'练习':'补练'} ${n} 题`);
  })).filter(Boolean);
  const renderPoint = p => `<div class="point">
          <h3>${esc(p.cue)}</h3>
          <p><b>怎么判</b><span>${esc(p.rule)}</span></p>
          ${p.trap?`<p><b>易混项</b><span>${esc(p.trap)}</span></p>`:''}
          <p class="point-example"><b>例句</b><span lang="en">${esc(p.example)}</span></p>
        </div>`;
  return `<details class="card knowledge-card" id="knowledge-${esc(ch.id)}" ${open?'open':''}>
    <summary>
      <div><h2>${esc(ch.title)}</h2><p>${esc(ch.focus)}</p></div>
      <span class="chapter-page">PDF ${esc(ch.pdf)}</span>${icon('right')}
    </summary>
    <div class="knowledge-body">
      <p class="chapter-tags">${ch.tags.map(tag=>`<span>${esc(tag)}</span>`).join('')}</p>
      ${matches && matches<points.length ? `<p class="matched-count">先看匹配的 ${matches} 条</p>` : ''}
      <div class="point-list">${points.slice(0,matches||points.length).map(renderPoint).join('')}</div>
      ${matches && matches<points.length ? `<details class="more-points">
        <summary>看本章其余 ${points.length-matches} 条</summary>
        <div class="point-list">${points.slice(matches).map(renderPoint).join('')}</div>
      </details>` : ''}
      <div class="chapter-actions">
        <small>原资料：讲解从第 ${esc(ch.pdf)} 页，训练从第 ${esc(ch.drill)} 页开始（PDF 页码）。</small>
        ${drills.length?`<div class="chapter-drills"><b>做本章专项：</b>${drills.join('')}</div>`:'<small>本章没有单列线上题组，可以先按上面的页码做原资料训练。</small>'}
        ${transfer.sets.some(r=>r.chapters.includes(ch.id))?`<div class="chapter-drills"><b>讲题复盘：</b>${transfer.sets.filter(r=>r.chapters.includes(ch.id)).map(r=>link('review/'+r.id,esc(r.name))).join('')}</div>`:''}
      </div>
    </div>
  </details>`;
}
function knowledgeLibrary() {
  return heading('专四语法知识库','GRAMMAR NOTES')+`
    <div class="knowledge-nav">${link('home','回到首页')} <div>${link('train/grammar','进入语法训练')} ${link('train/index','资料页码索引')}</div></div>
    <section class="card knowledge-intro">
      <h2>看考法，不只背规则</h2>
      <p>按原资料的 16 章整理。每章先看题干里会出现的形式，再对照选项的易混用法和例句；也可以直接搜英文结构。</p>
      <label for="knowledge-query">搜索专题、考点、英文结构或 PDF 页码</label>
      <input id="knowledge-query" type="search" placeholder="例如 as much as、非谓语、PDF 93" value="${esc(knowledgeQuery)}">
      <div class="knowledge-pills" role="group" aria-label="快速搜索">
        ${['as much as','非谓语','倒装','反意疑问句','限定词'].map(k=>action('find-knowledge',k,'',k)).join('')}
      </div>
    </section>
    <p class="index-summary muted" id="knowledge-count" role="status"></p>
    <div id="knowledge-results"></div>`;
}

function transferReview(){
  return heading('讲题复盘','LANGUAGE USAGE')+`
    <div class="knowledge-nav">${link('home','回到首页')}<div>${link('train/transfer','全部巩固练习')}${link('knowledge','语法知识库')}</div></div>
    <section class="card knowledge-intro">
      <h2>把讲过的题，变成会做的新题</h2>
      <p>按插班生英语与专四模拟题共 ${esc(transferLabel)} 整理：先看用法和干扰项，再做换过语境的题。这里是原创复习材料，不是原卷或答案表。</p>
      <label for="transfer-query">搜索考点或英文结构</label>
      <input id="transfer-query" type="search" placeholder="例如 consider、charge、虚拟语气" value="${esc(transferQuery)}">
      <div class="transfer-tabs" role="group" aria-label="选择复盘套题">${[['','全部'],...transfer.sets.map(r=>[r.id,r.name])].map(([id,label])=>
        `<a class="link" href="#review${id?'/'+id:''}" aria-current="${transferSet===id?'true':'false'}">${label}</a>`).join('')}</div>
    </section>
    <p id="transfer-count" class="index-summary muted" role="status"></p>
    <div id="transfer-results"></div>`;
}
function updateTransfer(){
  const words=normalizeNote(transferQuery).split(' ').filter(Boolean);
  const groups=transfer.sets.filter(r=>!transferSet || r.id===transferSet).map(r=>({
    ...r,notes:r.notes.filter(n=>words.every(w=>normalizeNote(Object.values(n).join(' ')).includes(w)))
  })).filter(r=>r.notes.length);
  $('#transfer-count').textContent=(words.length?'找到 ':'共 ')+groups.reduce((n,r)=>n+r.notes.length,0)+' 条考点';
  $('#transfer-results').innerHTML=groups.map(r=>{
    const size=transfer.questions.filter(q=>q.topicId==='transfer-'+r.id).length;
    return `<details class="card knowledge-card transfer-card" ${transferSet||words.length?'open':''}>
      <summary><div><h2>${esc(r.name)} · ${esc(r.summary)}</h2><p>${r.notes.length} 条考点 · ${size} 道原创练习</p></div>${icon('right')}</summary>
      <div class="knowledge-body">
        <div class="transfer-actions">${link('train/transfer/transfer-'+r.id,'做本套巩固 · '+size+' 题')}</div>
        <div class="point-list">${r.notes.map(p=>`<article class="point">
          <h3>${esc(p.title)}</h3>
          <p><b>正确用法</b><span>${esc(p.rule)}</span></p>
          ${p.trap?`<p><b>易混点</b><span>${esc(p.trap)}</span></p>`:''}
          <p class="point-example"><b>例句</b><span>${esc(p.example)}</span></p>
        </article>`).join('')}</div>
        <div class="chapter-drills transfer-actions"><b>回看相关语法：</b>${r.chapters.map(id=>{
          const ch=knowledge.find(k=>k.id===id);
          return ch?link('knowledge/'+id,esc(ch.title)):'';
        }).join('')}</div>
      </div>
    </details>`;
  }).join('') || '<p class="card empty">没找到这个考点，试试更短的关键词。</p>';
}
function bookIndex() {
  return heading('专四资料页码索引','REFERENCE INDEX')+`
    <section class="card index-intro">
      <div class="row"><div><h2>《专四语法与词汇1000题》</h2><small>华研外语 · PDF 298 页</small></div>${link('train/supplement','做原创补练')}</div>
      <p>请在自己的 PDF 阅读器里跳到对应页码。这里标的是 PDF 页码，不是印刷页码；起始页可能与上一节共页。</p>
      <small>索引不包含原书题目、答案或 PDF 文件。原创补练与原书模拟套卷是两回事。</small>
      <div class="index-search">
        <label>搜索<input id="book-query" type="search" placeholder="如 非谓语、25 套、PDF 223" value="${esc(bookQuery)}"></label>
        <label>范围<select id="book-filter">
        ${Object.entries({all:'全部资料',sections:'语法讲解',vocab:'词汇与方法',sets:'模拟套题'}).map(([id,label])=>option(id,label,bookFilter)).join('')}
        </select></label>
      </div>
    </section>
    <div id="book-results" aria-live="polite">${bookResults()}</div>`;
}
function bookResults() {
  const parsed=bookQuery.normalize('NFKC').toLowerCase().replace(/\s+/g,'');
  const setMatch=/^(?:第)?(\d+)套$/.exec(parsed);
  const pageMatch=/^(?:pdf)?(?:第)?(\d+)(?:页)?$/.exec(parsed);
  const pageNo=pageMatch?Number(pageMatch[1]):null;
  const topicLinks = refs => refs.map(id=>{
    const t=topics.get(id);
    return t ? link('train/supplement/'+encodeURIComponent(id),esc(t.title)) : '';
  }).join('');
  const sections = bookFilter==='all'||bookFilter==='sections' ? book.sections.filter(r=>
    !parsed || !setMatch && (pageNo!==null
      ? r.lesson===pageNo || r.drill===pageNo
      : r.title.normalize('NFKC').toLowerCase().includes(parsed))
  ) : [];
  const vocab = bookFilter==='all'||bookFilter==='vocab' ? book.vocab.filter(r=>
    !parsed || !setMatch && (pageNo!==null
      ? r.first<=pageNo && pageNo<=r.last
      : r.title.normalize('NFKC').toLowerCase().includes(parsed))
  ) : [];
  const sets = bookFilter==='all'||bookFilter==='sets' ? book.sets.filter(r=>
    !parsed || (setMatch ? r.number===Number(setMatch[1])
      : pageNo!==null && (r.drill===pageNo || r.solution===pageNo || /^\d+$/.test(parsed)&&r.number===pageNo))
  ) : [];
  const table = (title,fields,rows) => `<section class="card reference">
    <h2>${title}</h2>
    <table><thead><tr>${fields.map(f=>`<th scope="col">${f}</th>`).join('')}</tr></thead>
      <tbody>${rows.map(([label,...cells])=>`<tr><th scope="row">${label}</th>${cells.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody>
    </table></section>`;
  const n = sections.length + vocab.length + sets.length;
  return `<p class="index-summary muted">${parsed || bookFilter!=='all' ? `找到 ${n} 条` : `${sections.length} 节语法 · ${vocab.length} 个词汇与方法入口 · ${sets.length} 套模拟`}</p>`+
    (sections.length?table('语法专题',['专题','讲解起页','训练起页','题量'],
      sections.map(r=>[esc(r.title)+`<div class="index-links">${topicLinks(r.topics)}</div>`,r.lesson,r.drill,r.count])):'')+
    (vocab.length?table('词汇与做题方法',['内容','PDF 页码'],
      vocab.map(r=>[esc(r.title)+`<div class="index-links">${topicLinks(r.topics)}</div>`,r.first===r.last?r.first:`${r.first}–${r.last}`])):'')+
    (sets.length?table('模拟套题',['套号','题目起页','解析起页'],
      sets.map(r=>[`第 ${r.number} 套`,r.drill,r.solution])):'')+
    (!n?'<p class="card empty">没有找到。可以试试专题关键词、「第 25 套」或「PDF 223」。</p>':'');
}


function training() {
  if (!active) return launcher();
  const {list,grading,choices,i,done} = active;
  const q=list[i], choice=choices[i];
  const n=choices.filter(c=>c!==null).length;
  const marked = done || (grading==='instant' && choice!=null);
  const score=list.filter((q,j)=>q.answer===choices[j]).length;
  const title = done ? `答对 ${score} / ${list.length} 题` : `第 ${i+1} / ${list.length} 题`;
  return heading(title,done?'REVIEW':grading==='instant'?'即时反馈':'交卷批改')+`
    <div class="row"><span class="muted">${done?`正确率 ${Math.round(100*score/list.length)}%`:`已答 ${n} 题`}</span>
    ${action('close',done?'返回训练':'结束练习','link')}</div>
    <progress value="${done?list.length:n}" max="${list.length}" aria-label="答题进度"></progress>
    <article class="card quiz"><small>${esc(q.category)} · ${esc(q.source)}</small>
      <h2 lang="en">${esc(q.stem)}</h2>
      ${q.options.map((s,j)=>`<button class="opt ${marked?(j===q.answer?'yes':j===choice?'no':''):(j===choice?'picked':'')}" data-act="pick" data-id="${j}" aria-pressed="${j===choice}" ${marked?'disabled':''}><b>${'ABCD'[j]}</b><span>${esc(s)}</span>${marked && j===choice ? '<small>所选</small>':''}</button>`).join('')}
      ${marked?explanation(q,choice):''}
    </article>
    <div class="row"><button data-act="prev" ${i?'':'disabled'}>上一题</button>
      ${!done && i<list.length-1 ? action('finish','交卷','link'):''}
      ${i===list.length-1 ? (done?action('close','完成复盘'):action('finish','交卷')) : action('next','下一题')}</div>
    <details class="sheet" ${done?'open':''}><summary>答题卡</summary><div>
      ${list.map((item,j)=>action('jump',j+1,(done||grading==='instant') && (done||choices[j]!=null) ? (item.answer===choices[j]?'yes':'no') : choices[j]!=null?'picked':'',j)).join('')}
    </div></details>
    ${done && score<list.length ? action('redo','只重练错题'):''}`;
}

function notebook() {
  const all = errors().sort((a,b)=>a.due-b.due);
  const list = all.filter(m=>({pending:!m.mastered,due:due(m),mastered:m.mastered,manual:!!state.notes[m.id]})[filter]);
  const online = list.filter(m=>deck.has(m.id));
  return heading('错题本','MISTAKES')+`
    <div class="row"><b>${all.filter(due).length} 题到期 · 已掌握 ${all.filter(m=>m.mastered).length} 题</b>
      ${online.length ? action('retry',`重练 ${online.length} 题`):''}</div>
    <p class="muted">答错后隔 1 天复习，到期答对后依次间隔 3、7、14 天，再答对即掌握。</p>
    <details class="card add"><summary>＋ 录入纸上错题</summary>
      <form id="add" class="form">
        <label>题干 / 知识点<textarea name="stem" required maxlength="3000" placeholder="把题目和选项一起粘贴到这里"></textarea></label>
        <label>正确答案与解析<textarea name="explanation" required maxlength="5000"></textarea></label>
        <label>关联词（选填）<input name="word" maxlength="80" placeholder="如 address"></label>
        <label>错因或来源（选填）<input name="source" maxlength="160"></label>
        <button class="primary">加入错题本</button>
      </form>
    </details>
    ${segment('filter',{pending:'待掌握',due:'到期',mastered:'已掌握',manual:'纸上错题'},filter)}
    ${list.length ? list.map(m=>{
      const q=byId(m.id), manual=!!state.notes[m.id];
      return `<article class="card mistake"><small>${esc(q.category)} · ${esc(q.source || '自录')} · 错 ${m.times} 次 · ${m.mastered?'已掌握':due(m)?'待复习':day(m.due)+' 复习'}</small>
        <p>${esc(q.stem)}</p>
        <details><summary>查看答案与解析</summary>
          ${manual ? `<p>${esc(q.explanation)}</p>
            ${q.word?action('word','查词：'+esc(q.word),'link',q.word):''}
            <div class="row">${action('miss','还没记住','',m.id)}${action('recall','已想起','primary',m.id)}</div>` :
          q.options.map((s,i)=>`<p>${'ABCD'[i]}. ${esc(s)}</p>`).join('')+explanation(q,m.lastWrong)}
        </details>
        <div class="row">${action('master',m.mastered?'重新学习':'标为掌握','link',m.id)}
          ${manual?action('delete','移除','link',m.id):action('single','重做这题','',m.id)}</div>
      </article>`;
    }).join('') : '<section class="card empty">这里还没有错题。<a href="#train">去做几道题</a></section>'}`;
}
function account() {
  const history = attempts();
  const byTopic = new Map();
  for (const a of history) {
    const q=byId(a.qid);
    if (!q) continue;
    const name=chapter(q);
    if (!byTopic.has(name)) byTopic.set(name,[]);
    byTopic.get(name).push(a);
  }
  const sorted=[...byTopic].sort((a,b)=>parseInt(percent(a[1]))-parseInt(percent(b[1])));
  return heading('我的','PROFILE')+`
    <div class="two">
    <section class="card form"><h2>${status.owner?'个人账户':'公开预览'}</h2>
      ${status.owner?`<b>${esc(status.email)}</b><span>${status.pending?`${status.pending} 批记录待同步`:'个人数据已连接'}</span>
        <div class="row">${action('sync','同步进度')}${action('logout','退出登录','')}</div>
        <label>导入个人题库（JSON）<input type="file" accept=".json,application/json" id="import"></label>
        <small>仅导入自己有权使用的资料。相同编号或相同题目自动跳过，不覆盖原内容。</small>` :
        `<p>现有公开词库与练习可直接试用。预览进度刷新后清空，不会上传到账户。</p>
        ${status.configured ? `<form class="form" id="login">
          <label>邮箱<input type="email" name="email" autocomplete="username" required></label>
          <label>密码<input type="password" name="password" autocomplete="current-password" required></label>
          <button class="primary">登录个人账户</button><small>仅供所有者使用，不开放注册。</small>
        </form>` : '<small>尚未配置个人登录与同步服务。</small>'}`}
      <small role="status" id="authmsg">${esc(status.error)}</small>
    </section>
    <section class="card form"><h2>学习统计</h2>
      <div class="row"><span>累计作答</span><b>${history.length} 次</b></div>
      <div class="row"><span>正确率</span><b>${percent(history)}</b></div>
      <div class="row"><span>错题掌握</span><b>${errors().filter(m=>m.mastered).length} / ${errors().length} 题</b></div>
      <h3>专项正确率 · 从低到高</h3>
      ${sorted.map(([k,group])=>`<div class="row"><span>${esc(k)} · ${group.length} 次</span><b>${percent(group)}</b></div>`).join('') || '<small>完成练习后，这里会显示需要加强的知识点。</small>'}
    </section></div>
    <p class="foot">${link('words','打开完整词库')} · ${link('train','习题训练')}</p>`;
}
function importPack(data) {
  if(!status.owner) throw Error('请先登录。');
  const bad = () => { throw Error('题库格式不正确，未导入。请检查编号、选项、答案及解析。'); };
  const validId = x => typeof x==='string' && /^[A-Za-z0-9_-]{1,100}$/.test(x) && x!=='prototype' && !(x in Object.prototype);
  const text = x => typeof x==='string' && !!x.trim();
  const list = x => Array.isArray(x) && x.length===4 && x.every(text);
  if (data?.schemaVersion!==1 || !Array.isArray(data.questions)||!Array.isArray(data.topics)) bad();
  const incoming = blank(), stamp = now();
  const key = q => [q.stem,...q.options].map(x=>x.toLowerCase().replace(/\s+/g,' ').trim()).join('\n');
  const known = new Set([...deck.values()].map(key));
  for(const t of data.topics){
    if(!validId(t?.id)||!text(t.title)||[t.summary,t.pattern,t.example,t.translation,t.trap].some(x=>x!=null&&typeof x!=='string')) bad();
    if(!topics.has(t.id)) incoming.topics[t.id] = {id:t.id,title:t.title,summary:t.summary,pattern:t.pattern,example:t.example,translation:t.translation,trap:t.trap,updatedAt:stamp};
  }
  for(const q of data.questions){
    if(!validId(q?.id)||!validId(q.topicId)||!(topics.has(q.topicId)||incoming.topics[q.topicId])||
      [q.source,data.source,q.translation].some(x=>x!=null&&typeof x!=='string')||!text(q.stem)||!list(q.options)||![0,1,2,3].includes(q.answer)||!text(q.explanation)||(q.explanations&&!list(q.explanations))) bad();
    if(byId(q.id)||incoming.grammar[q.id]||known.has(key(q))) continue;
    incoming.grammar[q.id] = {id:q.id,topicId:q.topicId,stem:q.stem,options:q.options,answer:q.answer,
      source:q.source || data.source || '个人题库',explanation:q.explanation,translation:q.translation,explanations:q.explanations,updatedAt:stamp};
    known.add(key(q));
  }
  const n = Object.keys(incoming.grammar).length;
  if (!n) return toast('没有新题，重复内容已跳过。');
  if(!confirm(`将 ${n} 道新题加入个人账户并同步，跳过 ${data.questions.length-n} 道重复题，确认导入？`))return;
  Object.assign(state.topics,incoming.topics);
  Object.assign(state.grammar,incoming.grammar);
  indexData(); save(); render();
  toast(`已加入 ${n} 道新题。`);
}

function setTheme(next) {
  theme=next;
  document.documentElement.dataset.theme=theme;
  try {localStorage.setItem('compendium_theme',theme);} catch {}
  const btn=$('[data-act=theme]');
  if(btn)btn.innerHTML=icon(theme==='light'?'moon':'sun');
  if(frame.contentDocument && frame.contentDocument.documentElement.dataset.theme!==theme) {
    frame.contentDocument.querySelector('#themeToggle')?.click();
  }
}
function locate() {
  const doc=frame.contentDocument;
  if(!anchor || !doc?.querySelector('.word-card')) return;
  const {type,id}=anchor;
  anchor=null;
  const search=doc.getElementById('searchInput');
  search.value='';
  doc.querySelector('.pill[data-source="全部"]')?.click();
  search.dispatchEvent(new Event('input'));
  if(type==='word') {
    if(!library?.goTo(id)) {
      search.value=id;
      search.dispatchEvent(new Event('input'));
      doc.defaultView.scrollTo(0,0);
    }
    return;
  }
  const el=type==='quiz'?doc.querySelector('[data-qid="'+CSS.escape(id)+'"]'):doc.getElementById(id);
  el?.scrollIntoView({block:'center',behavior:'instant'});
}
let removeWordMenuListener = () => {};
function mountWordMenu(doc) {
  const bar = doc.querySelector('.topbar');
  const row = bar?.querySelector('.topbar-row');
  const filters = bar?.querySelector('.pill-bar');
  const search = row?.querySelector('.search-box');
  const contents = search && [...row.children].slice([...row.children].indexOf(search)+1);
  if (!filters || !contents?.length) return;
  const media = window.matchMedia('(max-width:880px)');
  const style = doc.createElement('style');
  style.textContent = `
    .word-menu-toggle { display:none; }
    @media (max-width:880px) { html { scroll-padding-top:56px; } }
    .word-menu-controls { display:contents; }
    .word-menu-compact { padding:4px 8px; max-height:52dvh; overflow:auto; }
    .word-menu-compact .topbar-row { display:grid; grid-template-columns:auto minmax(0,1fr) auto; gap:6px; }
    .word-menu-compact .search-box { min-width:0; }
    .word-menu-compact .search-box input { min-height:44px; font-size:16px; }
    .word-menu-compact .word-menu-toggle { display:inline-block; }
    .word-menu-compact .word-menu-toggle,
    .word-menu-compact #toggleSidebar { min-height:44px; padding:6px; white-space:nowrap; }
    .word-menu-compact .word-menu-controls { display:flex; grid-column:1/-1; gap:6px; flex-wrap:wrap; align-items:center; }
    .word-menu-compact:not(.word-menu-open) .word-menu-controls,
    .word-menu-compact:not(.word-menu-open) #word-menu-filters { display:none; }
    @media print { .word-menu-toggle { display:none!important; } }
  `;
  doc.head.append(style);
  const toggle = doc.createElement('button');
  toggle.type='button';
  toggle.className='btn-icon word-menu-toggle';
  const tools = doc.createElement('div');
  tools.id='word-menu-tools';
  tools.className='word-menu-controls';
  filters.id='word-menu-filters';
  toggle.setAttribute('aria-controls','word-menu-tools word-menu-filters');
  search.querySelector('input')?.setAttribute('aria-label','搜索词库');
  tools.append(...contents);
  row.append(toggle,tools);
  let open=false;
  const update = () => {
    bar.classList.toggle('word-menu-compact',media.matches);
    bar.classList.toggle('word-menu-open',open);
    toggle.setAttribute('aria-expanded',String(open));
    toggle.textContent=open?'收起菜单':'展开菜单';
  };
  toggle.addEventListener('click',()=>{open=!open;update();});
  media.addEventListener('change',update);
  removeWordMenuListener = () => media.removeEventListener('change',update);
  update();
}
frame.addEventListener('load',()=>{
  removeWordMenuListener();
  const doc=frame.contentDocument;
  if(!frame.getAttribute('src'))return;
  if (!doc) {toast('请通过同源网站打开，独立词库仍可使用。');return;}
  mountWordMenu(doc);
  doc.getElementById('themeToggle')?.addEventListener('click',()=>setTheme(doc.documentElement.dataset.theme));
  window.LegacyQuiz?.addExplanations(lexical.legacy,doc);
  window.LegacyQuiz?.onAnswer((q,letter,ok)=>{
    record(q,'ABCD'.indexOf(letter),ok,'legacy'); save();
  },doc);
  library=window.VocabExam?.mount(doc);
  locate();
});
function render(top=false) {
  identity();
  $('#nav').innerHTML=Object.entries(panels).map(([key,name])=>`<a href="#${key}" ${key===page||(key==='train'&&['book-index','knowledge','review'].includes(page))?'aria-current="page"':''}>${icon(key)}${name}</a>`).join('');
  view.hidden=page==='words';
  $('#library').hidden=!view.hidden;
  if(view.hidden) {
    view.replaceChildren();
    if(!frame.getAttribute('src'))frame.src=file;
    else locate();
  } else view.innerHTML=({home,train:training,wrong:notebook,me:account,'book-index':bookIndex,knowledge:knowledgeLibrary,review:transferReview})[page]();
  if (page==='knowledge') updateKnowledge();
  if (page==='review') updateTransfer();
  if(top) window.scrollTo(0,0);
}
function route(){
  const [hash,source,topicId]=location.hash.slice(1).split('/');
  page=hash==='review' ? 'review' : hash==='knowledge' ? 'knowledge' : hash==='train' && source==='index' ? 'book-index' : Object.hasOwn(panels,hash)?hash:'home';
  if(page==='review'){transferSet=transfer.sets.some(r=>r.id===source)?source:''; transferQuery='';}
  if(page==='knowledge'){
    knowledgeFocus=knowledge.some(ch=>ch.id===source)?source:'';
    if(knowledgeFocus) knowledgeQuery='';
  }
  if (/^(part\d+|p\d+-[\w-]+|overview|quizzes|errata)$/.test(hash)) {
    anchor={type:'section',id:hash}; page='words';
  }
  if(page==='train' && source && Object.hasOwn(sourceNames,source) && [...deck.values()].some(q=>q.pool===source)){
    if(!active || active.done || confirm('切换题库会结束当前练习。要继续吗？')) {
      active=null;
      sourceChoice=source;
      const hasTopic=[...deck.values()].some(q=>q.pool===source&&q.topicId===topicId&&topics.has(topicId));
      modeChoice=source==='grammar'||hasTopic?'topic':'random';
      topicChoice=hasTopic ? topics.get(topicId).title : '';
    }
    history.replaceState(null,'','#train');
  }
  render(true);
  if(page==='knowledge'&&knowledgeFocus) {
    document.getElementById('knowledge-'+knowledgeFocus)?.scrollIntoView({block:'start'});
  }
}
function go(hash){
  if(location.hash==='#'+hash) route();
  else location.hash=hash;
}
function reset(data){
  state=data;
  active=null;
  topicChoice=''; sourceChoice='all'; modeChoice='random'; filter='pending'; anchor=null;
  // Remove iframe answer markings when switching identities.
  if (frame.getAttribute('src')) frame.removeAttribute('src');
  library=null;
  indexData(); render(true);
}
async function accountAction(type,form) {
  if(inTransition)return;
  inTransition=true;
  $('#main').inert=true;
  try {
    await saveQueue;
    if(type==='logout'){
      if(status.pending && !confirm('有记录尚未同步，退出后需要在此设备重新登录才能上传。仍然退出？'))return;
      status=await auth.signOut();
      if(state!==guest) reset(guest);
    } else if(type==='login'){
      status=await auth.signIn(form.get('email'),form.get('password'));
      const fresh=await auth.load();
      reset({...blank(),...fresh});
      toast('已登录个人账户。');
    } else {
      const fresh=await auth.sync();
      status=auth.status();
      state={...blank(),...fresh}; indexData(); render(); toast('进度已同步。');
    }
  } catch(e) { toast(e.message); }
  finally { inTransition=false; $('#main').inert=false; }
}
window.addEventListener('tem4auth',event=>{
  const previous=status;
  status=event.detail;
  if(previous.owner&&!status.owner) reset(guest);
  else identity();
  if($('#authmsg'))$('#authmsg').textContent=status.error||'';
});
view.addEventListener('click',event=>{
  const el=event.target.closest('[data-act]');
  if(!el||el.disabled)return;
  const {act,id}=el.dataset, a=active, m=state.mistakes[id];
  switch(act){
    case 'find-knowledge':
      knowledgeFocus='';
      knowledgeQuery=id;
      $('#knowledge-query').value=id;
      updateKnowledge();
      $('#knowledge-query').focus();
      return;
    case 'theme':return setTheme(theme==='dark'?'light':'dark');
    case 'quick':return a&&!a.done?go('train'):begin(pick([...deck.values()],10));
    case 'begin':return begin(modeChoice==='set'?selection():pick(selection(),count),feedback);
    case 'close':
      if(!a.done && !confirm('结束当前练习？未批改的答案不会保留。'))return;
      active=null;return render(true);
    case 'pick':{
      const q=a.list[a.i];
      if(a.done || (a.grading==='instant' && a.choices[a.i]!=null))return;
      a.choices[a.i]=Number(id);
      if(a.grading==='instant') {record(q,Number(id),Number(id)===q.answer,a.id);save();}
      return render();
    }
    case 'prev':a.i--;return render(true);
    case 'next':a.i++;return render(true);
    case 'jump':a.i=Number(id);return render(true);
    case 'finish':return finish();
    case 'redo':return begin(a.list.filter((q,i)=>q.answer!==a.choices[i]));
    case 'retry':return begin(errors().filter(m=>deck.has(m.id) && ({pending:!m.mastered,due:due(m),mastered:m.mastered})[filter]).map(m=>deck.get(m.id)));
    case 'single':return begin([deck.get(id)]);
    case 'word': case 'locate':anchor={type:act==='word'?'word':'quiz',id};return go('words');
    case 'master':m.mastered=!m.mastered;m.stage=m.mastered?4:0;m.updatedAt=m.due=now();break;
    case 'delete':
      if(!confirm('从错题本移除这道自录题？'))return;
      delete state.notes[id];delete state.mistakes[id];break;
    case 'miss':case 'recall':record(state.notes[id],null,act==='recall','manual');break;
    case 'sync':case 'logout':return accountAction(act);
    default:return;
  }
  save();render();
});
view.addEventListener('input',event=>{
  if(event.target.id==='transfer-query'){transferQuery=event.target.value;updateTransfer();return;}
  if (event.target.id==='knowledge-query') {
    knowledgeFocus='';
    knowledgeQuery=event.target.value;
    updateKnowledge();
  } else if(event.target.id==='book-query') {
    bookQuery=event.target.value;
    $('#book-results').innerHTML=bookResults();
  }
});
view.addEventListener('change',async event=>{
  const el=event.target;
  switch(el.name || el.id){
    case 'book-filter':bookFilter=el.value;$('#book-results').innerHTML=bookResults();return;
    case 'pool':sourceChoice=el.value;topicChoice='';break;
    case 'chapter':topicChoice=el.value;break;
    case 'mode':modeChoice=el.value;topicChoice='';break;
    case 'size':count=Number(el.value);break;
    case 'feedback':feedback=el.value;break;
    case 'filter':filter=el.value;break;
    case 'import':{
      const chosen=el.files[0];el.value='';
      if(!chosen)return;
      if(chosen.size>4*1024*1024)return toast('请拆成 4 MB 以内的小题库。');
      const ownerState=state;
      try {
        const data=JSON.parse(await chosen.text());
        if(state===ownerState)importPack(data);
      } catch(e) {toast(e instanceof SyntaxError?'无法解析 JSON 文件。':e.message);}
      return;
    }
    default:return;
  }
  render();
});
view.addEventListener('submit',event=>{
  event.preventDefault();
  const data=new FormData(event.target);
  if(event.target.id==='login')return accountAction('login',data);
  if(event.target.id!=='add')return;
  const stem=data.get('stem').trim(), explanation=data.get('explanation').trim();
  if(!stem||!explanation)return toast('请写下题干和答案。');
  if(Object.values(state.notes).some(q=>q.stem===stem))return toast('这道题已经在错题本里啦。');
  const id=uid(),at=now();
  state.notes[id]={id,category:'纸上错题',stem,explanation,word:data.get('word').trim(),source:data.get('source').trim(),updatedAt:at};
  state.mistakes[id]={id,times:1,stage:0,due:at+86400000,mastered:false,updatedAt:at};
  filter='manual';save();render();toast('已加入错题本。');
});
async function init(){
  try{
    if(auth){
      status=await auth.init();
      if(status.owner)state={...blank(),...await auth.load()};
    }
  }catch{status={owner:false};toast('个人账户加载失败，当前仅为公开预览。');}
  indexData();
  window.addEventListener('hashchange',route);
  route();
}
init();
})();
