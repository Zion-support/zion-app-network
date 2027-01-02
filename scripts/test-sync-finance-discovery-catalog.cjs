'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const script=path.join(__dirname,'sync-finance-discovery-catalog.cjs');
const root='https://github.com/Zion-support/';
const finance=['cash-flow-forecaster','ar-collections-copilot','aml-screening-ai','fraud-transaction-monitor'];
const documented=['mine-safety-sentinel','ore-grade-predictor','mining-fleet-optimizer','tailings-dam-monitor'];
const rows=links=>links.map(x=>root+x).join('\n')+'\n';
const catalog='This catalog contains 9 unique linked repositories.\n'+rows([...finance,...documented,'existing-source']);
const index=rows([...finance,'existing-source']);
const without=(s,id)=>s.replace(root+id+'\n','');
function fixture(t){
 const cwd=fs.mkdtempSync(path.join(os.tmpdir(),'finance-catalog-'));
 t.after(()=>fs.rmSync(cwd,{recursive:true,force:true}));
 return {
  cwd,
  write:(f,s)=>fs.writeFileSync(path.join(cwd,f),s),
  read:f=>fs.readFileSync(path.join(cwd,f),'utf8'),
  run:()=>spawnSync(process.execPath,[script],{cwd,env:{PATH:process.env.PATH||'',HOME:cwd},encoding:'utf8'}),
 };
}
test('missing second input leaves first input unchanged',t=>{
 const f=fixture(t),before=without(catalog,finance[0]);
 f.write('CATALOG.md',before);
 const r=f.run(); assert.notEqual(r.status,0); assert.match(r.stderr,/Missing catalog input: APPS_INDEX/);
 assert.equal(f.read('CATALOG.md'),before);
 assert.equal(fs.existsSync(path.join(f.cwd,'APPS_INDEX.md')),false);
});
test('symlink second input leaves both inputs unchanged',t=>{
 const f=fixture(t),before=without(catalog,finance[0]);
 f.write('CATALOG.md',before);f.write('target.md',index);
 fs.symlinkSync('target.md',path.join(f.cwd,'APPS_INDEX.md'));
 const r=f.run(); assert.notEqual(r.status,0);assert.match(r.stderr,/must be a regular file: APPS_INDEX/);
 assert.equal(f.read('CATALOG.md'),before);assert.equal(f.read('target.md'),index);
});
test('complete catalog is a byte-preserving no-op on both passes',t=>{
 const f=fixture(t);f.write('CATALOG.md',catalog);f.write('APPS_INDEX.md',index);
 for(let i=0;i<2;i++){const r=f.run();assert.equal(r.status,0,r.stderr);assert.equal(f.read('CATALOG.md'),catalog);assert.equal(f.read('APPS_INDEX.md'),index);}
});
test('missing index concept adds only intended source and is idempotent',t=>{
 const f=fixture(t),before=without(index,finance[0]);f.write('CATALOG.md',catalog);f.write('APPS_INDEX.md',before);
 const first=f.run();assert.equal(first.status,0,first.stderr);const repaired=f.read('APPS_INDEX.md');
 assert.ok(repaired.startsWith(before));assert.equal(repaired.split(root+finance[0]).length,2);assert.ok(repaired.includes('no forecast engine verified'));assert.equal(f.read('CATALOG.md'),catalog);
 const second=f.run();assert.equal(second.status,0,second.stderr);assert.equal(f.read('APPS_INDEX.md'),repaired);assert.equal(f.read('CATALOG.md'),catalog);
});
