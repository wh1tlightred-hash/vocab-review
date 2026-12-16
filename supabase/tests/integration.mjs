// Run in an isolated folder with the dependencies listed in ../README.md.
// No real credentials, remote databases or network are used by this test.
import { PGlite } from '@electric-sql/pglite';
import { indexedDB } from 'fake-indexeddb';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
const dir = process.argv[2] || '.';
const migration = readFileSync(dir + '/supabase/migrations/001_tem4.sql', 'utf8');
const js = readFileSync(dir + '/app/auth.js', 'utf8');
const owner = '11111111-1111-4111-8111-111111111111';
const other = '22222222-2222-4222-8222-222222222222';
const sql = new PGlite();
await sql.exec(`
  create role authenticated;
  create role anon;
  create schema auth;
  create table auth.users (id uuid primary key);
  insert into auth.users values ('${owner}'), ('${other}');
  create function auth.uid() returns uuid language sql stable as
    $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
  grant usage on schema auth to authenticated;
`);
await sql.exec(migration);
async function who(uid) {
  await sql.exec('reset role; set role ' + (uid ? 'authenticated' : 'anon'));
  await sql.query("select set_config('request.jwt.claim.sub',$1,false)", [uid || '']);
}
async function rpc(since, ops) {
  const { rows } = await sql.query('select public.tem4_sync($1, $2) as response',
    [since, JSON.stringify(ops)]);
  return rows[0].response;
}
await who(owner);
await assert.rejects(rpc(0, []), {code:'42501'});
await assert.rejects(sql.query('insert into tem4_private.owner(owner_id) values($1)', [owner]), {code:'42501'});
await sql.exec("reset role; insert into tem4_private.owner(owner_id) values ('" + owner + "');");
await assert.rejects(sql.query('insert into tem4_private.owner(owner_id) values($1)', [other]), {code:'23505'});
await who(null);
await assert.rejects(rpc(0, []), {code:'42501'});
await who(other);
await assert.rejects(rpc(0, []), {code:'42501'});
await assert.rejects(sql.query("insert into tem4_private.records values ($1,'a','b','{}',1)", [owner]), {code:'42501'});
await assert.rejects(sql.query("insert into tem4_private.records values ($1,'a','b','{}',1)", [other]), {code:'42501'});
await who(owner);
await assert.rejects(sql.query('update tem4_private.owner set owner_id=$1', [other]), {code:'42501'});
assert.deepEqual(await rpc(0, []), {owner, accepted:true, revision:0, changes:[]});
console.log('PASS: migration, no owner provisioned, anonymous, second owner, unauthorized RPC and direct SQL, immutable owner');
let offline = false, expired = false, refreshes = 0, calls = 0;
const http = (status, payload) => ({ok:status>=200 && status<300, status, json:async()=>payload});
const token = id => http(200, {user:{id,email:id+'@example.invalid'}, access_token:id, refresh_token:id});
async function mockFetch(path, opts) {
  calls++;
  if (offline) throw new TypeError('offline');
  const body = JSON.parse(opts.body);
  if (path.endsWith('grant_type=password')) return token(body.email === 'owner' ? owner : other);
  if (path.endsWith('grant_type=refresh_token')) {
    expired = false; refreshes++; return token(body.refresh_token);
  }
  if (path.endsWith('logout?scope=local')) return http(204);
  assert.ok(path.endsWith('rpc/tem4_sync'));
  if (expired) return http(401);
  await who(opts.headers.Authorization?.slice(7));
  try {
    return http(200, await rpc(body.p_since, body.p_ops));
  } catch (e) {
    if (e.code === '42501') return http(403);
    throw e;
  }
}
const config = {url:'https://example.supabase.co', key:'sb_publishable_'+'x'.repeat(24)};
function tab(dataset = config, storage = new Map()) {
  const window = new EventTarget();
  vm.runInNewContext(js, {
    document:{currentScript:{dataset}}, window, indexedDB,
    sessionStorage:{setItem:(k,v)=>storage.set(k,v), getItem:k=>storage.get(k), removeItem:k=>storage.delete(k)},
    fetch:mockFetch, setTimeout, clearTimeout, AbortController, CustomEvent
  });
  return window.TEM4Auth;
}
for (const conf of [{}, {...config,key:'sb_secret_'+'x'.repeat(24)}, {...config,url:'https://example.supabase.co.invalid'}]) {
  const bad = tab(conf);
  assert.equal((await bad.init()).configured,false);
  await assert.rejects(bad.signIn('owner','test'));
  await assert.rejects(bad.load());
  await assert.rejects(bad.save({}));
  assert.equal(calls, 0);
}
const a = tab(), b = tab();
await assert.rejects(a.signIn('other','test'));
assert.equal(a.status().owner, false);
await assert.rejects(a.load());
assert.ok((await a.signIn('owner','test')).owner);
assert.ok((await b.signIn('owner','test')).owner);
await a.load(); await b.load();
await a.save({mistakes:{a:{updatedAt:10, wrong:2}}});
await b.save({mistakes:{a:{updatedAt:5, wrong:1}}, attempts:{b:{correct:true}}});
const fresh = await a.sync();
assert.equal(fresh.mistakes.a.wrong,2);
assert.equal(fresh.attempts.b.correct,true);
console.log('PASS: fail-closed configuration, rejected non-owner, concurrent writes, newer timestamp wins');
offline = true;
fresh.notes = {n:{text:'one'}};
assert.equal((await a.save(fresh)).pending,1);
fresh.notes.n.text = 'two';
assert.equal((await a.save(fresh)).pending,2);
await a.signOut();
await assert.rejects(a.load());
offline = false;
await assert.rejects(a.signIn('other','test'));
assert.equal(a.status().pending,0);
const storage = new Map();
const c = tab(config,storage);
await c.signIn('owner','test');
assert.equal((await c.load()).notes.n.text,'two');
assert.equal(c.status().pending,0);
expired = true;
const tampered = new Map(storage);
for (const [k,v] of tampered) tampered.set(k, JSON.stringify({...JSON.parse(v),uid:other}));
expired = false;
assert.equal((await tab(config,tampered).init()).owner, false);
expired = true;
const d = tab(config,storage);
assert.ok((await d.init()).owner);
assert.equal(refreshes,1);
const changed = await d.load();
delete changed.mistakes.a;
await d.save(changed);
assert.equal((await b.sync()).mistakes.a,undefined);
console.log('PASS: offline outbox, re-authentication, reload, refresh, cross-device deletion');
const big = await d.load();
big.grammar = Object.fromEntries(Array.from({length:1100}, (_,j)=>[j, {text:'Q'.repeat(4096)}]));
assert.equal((await d.save(big)).pending,0);
assert.equal(Object.keys((await b.sync()).grammar).length,1100);
await who(other);
assert.equal((await sql.query('select * from tem4_private.records')).rows.length,0);
await sql.exec('reset role; delete from tem4_private.owner;');
await assert.rejects(b.sync());
assert.equal(b.status().owner, false);
console.log('PASS: 4.5 MB bank, >1000 items, direct RLS read, server revocation');
await sql.close();
