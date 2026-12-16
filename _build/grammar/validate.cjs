'use strict';
// node validate.cjs grammar.json [grammar.js]
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
function validate(pack) {
  const text = (o,k) => assert(typeof o[k] === 'string' && o[k].trim() === o[k] && o[k].length > 0, o.id+' invalid '+k);
  const chinese = (o,k) => { text(o,k); assert(/[\u4e00-\u9fff]/.test(o[k]),o.id+' missing Chinese '+k); };
  assert.equal(pack.schemaVersion,1);
  chinese(pack,'source');
  const counts = new Map(), ids = new Set(), stems = new Set(), answers = [0,0,0,0];
  for (const t of pack.topics) {
    assert(/^[a-z][a-z-]+$/.test(t.id) && !counts.has(t.id), t.id);
    counts.set(t.id,0);
    for (const k of ['title','summary','trap','translation']) chinese(t,k);
    for (const k of ['pattern','example']) text(t,k);
  }
  for (const q of pack.questions) {
    assert(counts.has(q.topicId),q.id);
    counts.set(q.topicId,counts.get(q.topicId)+1);
    assert(new RegExp('^orig-'+q.topicId+'-[0-9]{2,}$').test(q.id) && !ids.has(q.id), q.id);
    ids.add(q.id);
    assert.equal(q.source,pack.source);
    text(q,'stem'); chinese(q,'translation'); chinese(q,'explanation');
    assert(!stems.has(q.stem),q.id); stems.add(q.stem);
    assert.equal(q.options.length,4); assert.equal(q.explanations.length,4);
    assert.equal(new Set(q.options).size,4,q.id); assert.equal(new Set(q.explanations).size,4,q.id);
    for (let i=0;i<4;i++) { text(q.options,i); chinese(q.explanations,i); }
    assert(Number.isInteger(q.answer) && q.answer>=0 && q.answer<4,q.id);
    answers[q.answer]++;
    assert.equal(q.explanation,q.explanations[q.answer],q.id);
  }
  assert(counts.size>0 && [...counts.values()].every(v=>v>=5));
  assert(answers.every(v=>v>0));
  return {topics:counts.size, questions:ids.size, answers};
}
module.exports = validate;
if (require.main === module) {
  const pack = JSON.parse(fs.readFileSync(process.argv[2] || 'grammar.json','utf8'));
  console.log(validate(pack));
  if (process.argv[3]) {
    const env = Object.create(null);
    vm.runInNewContext(fs.readFileSync(process.argv[3],'utf8'),env,{timeout:1000});
    assert.deepEqual(JSON.parse(JSON.stringify(env.TEM4_GRAMMAR)),pack);
    console.log('Browser data matches JSON.');
  }
}
