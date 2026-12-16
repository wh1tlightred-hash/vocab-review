'use strict';
// Run with node build.cjs. Authoring format: @id|title|summary|pattern|trap|example|translation
// Each item: NN[A-D]|stem|translation|correct|why|wrong|why|wrong|why|wrong|why.
// Never recycle IDs: progress records reference orig-<topic>-NN.
const fs = require('node:fs');
const validate = require('./validate.cjs');
const pack = {schemaVersion:1,source:'原创专项练习',topics:[],questions:[]};
let topicId;
for (const line of fs.readFileSync('source.txt','utf8').split(/\r?\n/)) {
  if (!line.trim()) continue;
  const fields = line.split('|').map(s=>s.trim());
  if (line.startsWith('@') && fields.length===7) {
    const [key,title,summary,pattern,trap,example,translation]=fields;
    topicId=key.slice(1); pack.topics.push({id:topicId,title,summary,pattern,trap,example,translation});
  } else if (topicId && /^\d{2,}[A-D]$/.test(fields[0]) && fields.length===11) {
    const [key,stem,translation,correct,explanation,w1,e1,w2,e2,w3,e3]=fields;
    const id='orig-'+topicId+'-'+key.slice(0,-1),answer='ABCD'.indexOf(key.at(-1));
    const options=[w1,w2,w3],explanations=[e1,e2,e3];
    options.splice(answer,0,correct); explanations.splice(answer,0,explanation);
    pack.questions.push({id,topicId,source:pack.source,stem,options,answer,explanation,explanations,translation});
  } else throw new Error('Malformed line: '+line);
}
console.log(validate(pack));
fs.writeFileSync('grammar.json',JSON.stringify(pack,null,2)+'\n');
fs.writeFileSync('grammar.js','globalThis.TEM4_GRAMMAR = '+JSON.stringify(pack)+';\n');
