// Additional coaching is editorial, not inferred from an English wordlist.
// Each record: headword | exam decision | common confusion | original example | translation.
(() => {
  'use strict';
  const notes = new Map();
  const rows = `
academic|academic debate 可指学术讨论；a purely academic question 也可指没有现实意义的问题。|先判断是否涉及学校或研究，再看是否在强调问题只在理论上成立。|Now that the flight has left, the question is purely academic.|飞机已经起飞，这个问题现在已经没有实际意义了。
acute|修饰 pain 时可表示剧烈，修饰 shortage 时表示严重，修饰 hearing 则表示敏锐。|acute 强调短期急性或强烈，chronic 强调长期存在。|The city faces an acute shortage of housing.|这座城市面临严重的住房短缺。
apt|be apt to do 表示往往会，an apt comparison 表示贴切的比喻。|apt to 后接动词原形；adept at 后接名词或动名词，表示擅长。|I am apt to forget names.|我经常忘记人名。
conscious|be conscious of sth 或 be conscious that ... 表示意识到。|conscious 还可指有意识、清醒；conscientious 则形容做事认真负责。|He was conscious of a change in her tone.|他察觉到她的语气有了变化。
address|正式语境下接问题、听众或会议，表示处理或向……讲话。|address a problem 是着手处理，不承诺已经 solve it。|The report addresses the cost of repairs.|报告讨论了维修费用问题。
air|air concerns / grievances 表示公开说出担忧或不满。|air the room 是给房间通风；air a programme 是播出节目。|Residents aired their concerns at the hearing.|居民在听证会上说出了自己的担忧。
anchor|anchor A to B：把 A 固定在 B 上；引申为使观点有依据。|be anchored in evidence 的 in 引出立论依据，不是具体系缆点。|The proposal is anchored in local data.|这份提案以当地数据为依据。
appropriate|作动词时可指正式拨款，也可指擅自占用。名词前常为形容词“合适的”。|拨款用 appropriate money for a project；挪用强调资金被不当占有。|The council appropriated funds for new labs.|市议会为新实验室拨了款。
account|take account of sth 与 take sth into account 都表示考虑某事。|on account of 引原因，account for 则可表示解释或占比。|Take account of delivery times when ordering.|下单时要考虑配送时间。
account for|数字作宾语时常表示占比；原因作主语时常表示解释。|A accounts for 30% of B 中，B 是总量，A 是其中一部分。|Online orders account for half of our sales.|线上订单占我们销售额的一半。
on account of|后接名词性成分，表示原因，较 because of 正式。|要接完整分句，用 because 或 on account of the fact that。|The match was postponed on account of fog.|比赛因大雾延期。
on no account|正式警告语，意为绝不。置于句首限制整个分句时用部分倒装。|助动词移到主语前；放在句中时保持正常语序。|On no account should you open this door.|你绝不能打开这扇门。
by all accounts|转述各方一致的说法，常用作插入语。|不表示算账，也不等于 take everything into account。|By all accounts, the concert was a success.|各方都说这场音乐会很成功。
appreciate|表示感激时接名词或动名词，可用 appreciate your doing sth。|请求对方做某事常用 I would appreciate it if ...，不是 appreciate you to do。|I appreciate your checking the figures.|谢谢你核对这些数字。
capacity|能力、容量、身份三义看介词：capacity for、at full capacity、in one's capacity as。|ability 强调做某事的本领；capacity 还可表示最大容纳量。|The factory is running at full capacity.|工厂正满负荷运转。
adapt|adapt to sth 表示适应；adapt A for B 表示改编或改造。|改编自原作常用 be adapted from，别与 adopt 采纳混写。|We adapted the exercise for beginners.|我们把这道练习改成了适合初学者的版本。
adopt|adopt a child / a policy：收养孩子或采纳政策。|adopt a method 是选用方法；adapt a method 是修改方法。|The team adopted a simpler method.|团队采用了更简单的方法。
adept|be adept at doing 表示熟练，通常含褒义。|adept 在此作形容词；适应某事要用动词 adapt to。|She is adept at spotting small errors.|她很善于发现细小的错误。
arise|arise – arose – arisen；问题、争议自行出现，原因用 from 引出。|不及物；“出现了问题”用 a problem arose，不用 was arisen。|A dispute arose from a missing receipt.|一张遗失的收据引发了争议。
arouse|arouse – aroused – aroused；及物，常接 interest、suspicion、curiosity。|看宾语：引起怀疑可用 arouse suspicion，提出问题常用 raise a question。|The sudden silence aroused my suspicion.|突然的安静引起了我的怀疑。
rise|rise – rose – risen；价格、温度等自行上升，无直接宾语。|rise by 接涨幅，rise to 接终值；两者可在一句中并用。|The fee rose by £5 to £25.|费用上涨了五英镑，涨到了二十五英镑。
raise|raise – raised – raised；及物，可接价格、资金或问题。|Prices rose 主动不及物；prices were raised 强调有人调高价格。|The museum raised its admission fee in May.|博物馆五月上调了门票价格。
charge|收费：charge sb an amount for sth；指控：charge sb with doing sth。|收费对象是人，价格是金额。price a product 指给商品定价；claim 可指索赔。|The shop charged me £8 for delivery.|商店收了我八英镑配送费。
claim|claim that ... 常表示声称；claim compensation 指提出索赔要求。|claim 不表示商家向顾客收费；charge 才表示收取某笔费用。|Passengers may claim compensation for delays.|旅客可因延误申请赔偿。
accuse|accuse sb of doing sth 指控某人做了某事。|of 后接行为；charge sb with 更常用于正式控罪。|The editor accused him of copying the article.|编辑指责他抄袭文章。
blame|blame sb for sth 与 blame sth on sb 的宾语顺序相反。|be to blame 表示应负责任，此处不定式用主动形式。|Who is to blame for the delay?|延误该由谁负责？
condemn|condemn sb for doing sth 公开强烈谴责；condemn sb to sth 判处或迫使承受。|指控是否做过某事侧重 accuse；谴责侧重价值判断。|The committee condemned the decision as unfair.|委员会谴责该决定有失公允。
affect|常作及物动词，影响某人或某事。|affect output 与 have an effect on output 意思接近；前者不加 on。|A small delay can affect the entire schedule.|小小的延误也会影响整个日程。
effect|名词用 have an effect on；正式动词可表示使某事实现。|effect change 是促成改变，affect change 是影响改变的过程或结果。|The reform had little effect on rents.|改革对租金几乎没有影响。
imply|说话人或证据暗示某事，常接 that 从句。|imply 是信息由说话者发出，infer 是读者根据线索推断。|Her reply implied that the seats were taken.|她的回答暗示座位已经有人了。
infer|infer A from B 表示由证据 B 推断出 A。|若主语是读者、研究者且后面有 from 引出证据，优先考虑 infer。|We inferred from the lights that someone was home.|我们根据灯光推断家里有人。
assure|assure sb that ... 或 assure sb of sth，强调使人放心。|宾语通常是人；确保结果用 ensure。|She assured us that the data was safe.|她向我们保证数据安全。
ensure|ensure sth / ensure that ... 表示采取措施确保结果。|与 assure sb that 区分：ensure 通常直接接要实现的结果。|A timer ensures that the lights go off.|定时器能确保灯按时熄灭。
insure|有保单、保险费等线索时，用 insure sth against sth。|美式英语也用 insure 表示确保；保险语境最能消除歧义。|We insured the flat against fire.|我们给公寓投了火灾险。
access|名词用 have access to，动词直接接资源名。|动词 access the file 不加 to；名词 access to the file 要保留 to。|Only tutors can access the answer key.|只有辅导老师能查看答案。
assess|assess the impact / risk 表示根据证据评估程度。|access 是获取权限，assess 是作出评估；注意中间的 ss。|We assessed the risk of flooding.|我们评估了发生洪水的风险。
principle|原则、原理常用 in principle 或 on the principle that。|principal 作形容词指主要的，作名词可指校长或本金。|They agreed in principle to the change.|他们原则上同意这项改动。
principal|形容词表示首要的；名词可指校长或本金。|the principal reason 是主要原因，不是 principle 原则。|Cost was the principal reason for the delay.|成本是造成延误的主要原因。
compliment|称赞某人用 compliment sb on sth；名词搭配 pay sb a compliment。|注意 i：赞美；complement 表示互补。|She complimented me on my presentation.|她夸了我的演讲。
complement|及物动词，指两者互补、相得益彰。|complement each other 是互相补充；compliment each other 是互相称赞。|The two courses complement each other.|这两门课程相辅相成。
respectable|可指体面、值得尊敬，也可表示成绩相当不错。|respectful 是本人表现得有敬意；respectable 是值得别人尊重。|He finished in a respectable fifth place.|他取得了相当不错的第五名。
respectful|形容对人有礼、尊敬，常搭配 respectful of 或 towards。|a respectful audience 是尊重别人的听众，而非受人尊敬的听众。|Be respectful of other people's time.|请尊重别人的时间。
respective|放在复数名词前，把前文几方分别对应到各自的事物。|respective 是各自的；respectively 是副词，表示按顺序分别。|The players returned to their respective teams.|球员回到了各自的队伍。
considerable|修饰数量或程度，意为相当大的。|considerable effort 是大量努力；considerate 是考虑他人感受的。|The change saved us considerable time.|这项改动为我们省了不少时间。
considerate|常用 be considerate of sb 或 It is considerate of sb to do sth。|形容待人体贴，不用来表示数量大。|It was considerate of you to call ahead.|你提前打来电话，真周到。
economic|指经济、经济学或经济状况方面的。|economic growth 是经济增长；节约燃料通常用 economical。|Economic growth slowed last year.|去年经济增长放缓。
economical|强调省钱、省资源或简练，常接 to do 或 with。|an economical car 省油省钱；economic policy 是经济政策。|This printer is economical to run.|这台打印机使用成本低。
attribute|attribute A to B 指把结果 A 归因于原因 B。|contribute to 的主语通常是原因，宾语是结果，方向相反。|She attributes her progress to daily reading.|她把自己的进步归功于每天阅读。
contribute|contribute to sth / doing sth 表示促成，to 是介词。|表促成时不要把 to 后的动词直接写成原形。|Better lighting contributed to reducing errors.|改善照明有助于减少差错。
assume|assume that 表示暂且假定；assume responsibility 是承担责任。|assume a role 不是猜测角色，而是担任这一角色。|She assumed responsibility for the budget.|她承担了预算工作。
consist|consist of 列出组成部分；consist in 引出本质所在。|表示由……组成时用 consist of 或 be composed of，不混用被动。|The test consists of three short tasks.|考试由三项简短任务组成。
promote|promote cooperation 指促进；promote sb to a post 指晋升。|promote a product 常是推广产品，不能一律译作提升。|The exchange promotes mutual understanding.|交流活动促进了相互理解。
adverse|adverse effects / conditions 指客观上的不利影响或条件。|averse to 表示人主观上不愿意；adverse 不直接说明人的态度。|Fog had an adverse effect on visibility.|大雾降低了能见度。
averse|be averse to sth / doing sth 表示反感、不愿意。|not averse to 常委婉表示愿意，to 后仍需名词或动名词。|I am not averse to trying again.|我倒愿意再试一次。
`.trim().split('\n');
  const key = s => s.normalize('NFKC').trim().toLowerCase().replace(/\s+/g, ' ');
  for (const row of rows) {
    const [word, usage, contrast, example, translation] = row.split('|');
    if (!translation || notes.has(key(word))) throw Error('Invalid vocabulary note: ' + word);
    notes.set(key(word), {usage, contrast, example, translation});
  }
  const cache = new WeakMap();
  const list = (el,sel) => Array.from(el.querySelectorAll(sel));
  const read = (el,sel) => el.querySelector(sel)?.textContent.trim() || '';
  const styles = `
    .ve-panel { margin-top:.65rem; border-top:1px solid var(--border); font-size:.88rem; line-height:1.6; overflow-wrap:anywhere }
    .ve-panel summary { color:var(--accent-text); cursor:pointer; padding:.65rem 0 .35rem; font-weight:600 }
    .ve-panel p { margin:.38rem 0 }
    .ve-panel button { margin:.2rem .35rem .2rem 0; border:1px solid var(--border); background:var(--accent-soft); color:var(--accent-text); border-radius:8px; padding:.45rem .7rem; cursor:pointer; font:inherit }
    .ve-panel button:focus-visible, .ve-panel summary:focus-visible {outline:2px solid var(--accent)}
    .ve-panel > div { padding:.6rem .75rem; border-radius:9px; background:var(--surface-alt); margin-bottom:.5rem }
    .ve-focus { outline:2px solid var(--accent); outline-offset:2px }
    [data-vocab-id] { scroll-margin-top:7rem }
  `;
  function extract(node) {
    const card = node.closest('article');
    const part = card.closest('section').id;
    const group = read(card,'.group-id');
    const word = read(node,'.word-headword, .trap-word, .phrase-expr');
    const id = [part,group,encodeURIComponent(key(word))].filter(Boolean).join(':');
    const gloss = read(node,'.summary-row .zh-mask, .trap-meaning, .phrase-meaning');
    const blocks = list(node,'.sense-block');
    const pos = read(node,'.word-pos');
    const senses = (blocks.length ? blocks : [node]).map(block => ({
      meaning: read(block,'.sense-cn') || gloss,
      pos: read(block,'.sense-pos') || pos,
      definition: read(block,'.sense-collins').replace(/^Collins:\s*/,''),
      example: read(block,'.ex-en'),
      translation: read(block,'.ex-zh'),
      collocations: list(block,'.coll-chip').map(chip => ({
        en:read(chip,'.coll-en'), zh:read(chip,'.coll-zh')
      }))
    }));
    return {
      id, word, part, group, kind:card.dataset.kind, pos, ipa:read(node,'.word-ipa'),
      sources: node.matches('.phrase-row') ? read(node,'.badge') : card.dataset.sources,
      family: read(card,'.trap-title, .phrase-card .word-headword'),
      familiar:read(card,'.familiar-row .zh-mask, .familiar-inline .zh-mask'), gloss, senses,
      contrast:read(card,'.core-diff .zh-mask'), trap:read(node,'.trap-warn .zh-mask'),
      poles:list(node,'.pole .zh-mask').map(el=>el.textContent.trim()),
      exam:notes.get(key(word)) || null, related:[], questionIds:[]
    };
  }

  // Presence audit, not a certification of translations or exam quality.
  function audit(entries,byWord) {
    const fields = {
      gloss:e=>e.gloss, pos:e=>e.pos, ipa:e=>e.ipa,
      english:e=>e.senses.every(s=>s.definition),
      examples:e=>e.senses.every(s=>s.example && s.translation),
      collocations:e=>e.senses.every(s=>s.collocations.some(c=>c.en)),
      contrast:e=>e.contrast || e.trap || e.poles.length,
      exactOption:e=>e.questionIds.length, exam:e=>e.exam
    };
    const covered = group => Object.fromEntries(Object.entries(fields).map(([k,test])=>[k,group.filter(test).length]));
    const byPart={};
    for (const part of new Set(entries.map(e=>e.part))) {
      const group=entries.filter(e=>e.part===part);
      byPart[part]={count:group.length, ...covered(group)};
    }
    return {
      count:entries.length, distinct:byWord.size, senses:entries.reduce((n,e)=>n+e.senses.length,0),
      authoredWords:[...notes.keys()].filter(k=>byWord.has(k)).length,
      unmatchedNotes:[...notes.keys()].filter(k=>!byWord.has(k)),
      covered:covered(entries), byPart
    };
  }

  function mount(doc) {
    if (cache.has(doc)) return cache.get(doc);
    const entries=[], byWord=new Map(), byId=new Map(), targets=new Map();
    const quizzes=new Map(), choices=new Map();
    for (const item of list(doc,'.quiz-card[data-qid]')) {
      quizzes.set(item.dataset.qid,item);
      for (const opt of list(item,'.opt-text')) {
        const name=key(opt.textContent);
        if (!choices.has(name)) choices.set(name,new Set());
        choices.get(name).add(item.dataset.qid);
      }
    }
    for (const node of list(doc,'article.word-card, article .trap-item, article .phrase-row')) {
      const e=extract(node), name=key(e.word);
      if (!name || byId.has(e.id)) throw Error('Invalid or duplicate term: '+e.id);
      entries.push(e); byId.set(e.id,e); targets.set(e.id,node);
      if (!byWord.has(name)) byWord.set(name,[]);
      byWord.get(name).push(e);
      e.questionIds=[...(choices.get(name)||[])];
    }
    for (const e of entries) {
      e.related=byWord.get(key(e.word)).filter(x=>x!==e).map(x=>x.id);
    }
    let last;
    function jump(el) {
      if (!el) return false;
      // A pending debounced search may hide the target even if it is still visible.
      if (el.closest('.hidden-item') || doc.getElementById('searchInput')?.value) {
        const search=doc.getElementById('searchInput');
        if (search) {
          search.value='';
          search.dispatchEvent(new doc.defaultView.Event('input',{bubbles:true}));
        }
        doc.querySelector('.pill[data-source="全部"]')?.click();
      }
      last?.classList.remove('ve-focus');
      el.classList.add('ve-focus');
      last=el;
      el.scrollIntoView({block:'center'});
      return true;
    }
    function goTo(wordOrId) {
      return jump(targets.get(wordOrId) || targets.get(byWord.get(key(wordOrId))?.[0]?.id));
    }
    const api={entries,byId,byWord,summary:audit(entries,byWord),goTo};
    if (!entries.length) return api;
    const style=doc.createElement('style');
    style.textContent=styles;
    doc.head.append(style);
    function add(parent,tag,value,mask=false) {
      const n=doc.createElement(tag);
      n.textContent=value;
      if (mask) { n.className='zh-mask zh-mask-line'; n.tabIndex=0; }
      parent.append(n);
      return n;
    }
    function button(parent,label,action) {
      const b=add(parent,'button',label);
      b.type='button'; b.addEventListener('click',action);
    }
    function fill(panel,e) {
      if (e.exam) {
        const block=add(panel,'div','');
        add(block,'p','用法 · '+e.exam.usage,true);
        add(block,'p','辨析 · '+e.exam.contrast,true);
        add(block,'p',e.exam.example);
        add(block,'p',e.exam.translation,true);
      }
      // Retrieve the original example rather than generating dubious distractors.
      for (const s of e.senses) {
        if (!s.example || !s.translation) continue;
        const task=add(panel,'div','');
        add(task,'strong','看中文，试着用 '+e.word+' 还原例句');
        add(task,'p',s.translation,true);
        const answer=add(task,'details','');
        add(answer,'summary','核对原句');
        add(answer,'p',s.example);
      }
      for (const id of e.related) {
        const x=byId.get(id);
        button(panel,'同词 · '+x.part.replace('part','P')+' '+x.group,()=>goTo(id));
      }
      for (const id of e.questionIds) {
        button(panel,'含此选项 · '+id,()=>jump(quizzes.get(id)));
      }
    }
    for (const e of entries) {
      const node=targets.get(e.id);
      node.dataset.vocabId=e.id;
      if (e.exam) node.closest('article').dataset.search+=' '+Object.values(e.exam).join(' ').toLowerCase();
      const panel=add(node,'details','');
      panel.className='ve-panel';
      add(panel,'summary',[e.exam?'应试辨析':'', '例句自测',e.related.length?'同词关联':'',e.questionIds.length?'关联题':''].filter(Boolean).join(' · '));
      panel.addEventListener('toggle',()=>{
        if (!panel.open || panel.childElementCount>1) return;
        fill(panel,e);
      });
    }
    cache.set(doc,api);
    return api;
  }
  window.VocabExam={mount};
})();
