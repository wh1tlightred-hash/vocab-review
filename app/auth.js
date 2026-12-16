/* TEM4 private account. No client-side allowlist: access requires tem4_sync to
 * succeed under the signed-in user's JWT and the server's owner-only policies. */
(() => {
  'use strict';
  const { url = '', key = '' } = document.currentScript?.dataset || {};
  const base = url.trim().replace(/\/$/, '');
  const configured = /^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(base) &&
    /^sb_publishable_[a-zA-Z0-9_-]{16,}$/.test(key);
  const sessionKey = 'tem4:auth:v1:' + base;
  const copy = x => JSON.parse(JSON.stringify(x));
  const validId = s => typeof s === 'string' && s.length > 0 && s.length <= 512 &&
    !['__proto__', 'constructor', 'prototype'].includes(s);
  const map = obj => !!obj && typeof obj === 'object' && !Array.isArray(obj);
  const check = (bucket, id) => {
    if (!/^[a-zA-Z][a-zA-Z0-9_]{0,63}$/.test(bucket) || !validId(bucket) || !validId(id))
      throw new Error('数据字段或记录编号无效。');
  };
  let session, account, error = '', pending = 0, rev = 0, data = {}, shown = {};
  let tail = Promise.resolve();
  function run(fn) {
    const task = tail.then(fn);
    tail = task.catch(() => {});
    return task;
  }
  function status() {
    return { configured, owner: !!account, email: account ? session.email : '', pending, error };
  }
  function announce() {
    window.dispatchEvent(new CustomEvent('tem4auth', { detail: status() }));
    return status();
  }
  function persist() {
    try {
      if (session) sessionStorage.setItem(sessionKey, JSON.stringify(session));
      else sessionStorage.removeItem(sessionKey);
    } catch { /* Without sessionStorage, reauthenticate on reload. */ }
  }
  function clear(message = '') {
    session = account = null;
    rev = pending = 0;
    data = {};
    shown = {};
    error = message;
    persist();
    return announce();
  }
  function requireOwner() {
    if (!account) throw new Error('请先登录已授权的个人账号。');
  }

  // Persist pending edits only, not tokens or a second copy of the whole bank.
  // Auto-increment keys let distinct tabs enqueue edits without overwriting one another.
  let db;
  async function outbox(action) {
    if (typeof indexedDB === 'undefined') throw new Error('请开启浏览器的本地数据库存储再登录。');
    if (!db) {
      db = await new Promise((resolve, reject) => {
        const open = indexedDB.open('tem4-outbox-v1', 1);
        open.onupgradeneeded = () => {
          const store = open.result.createObjectStore('edits', { autoIncrement: true, keyPath: 'seq' });
          store.createIndex('account', 'account');
        };
        open.onsuccess = () => resolve(open.result);
        open.onerror = () => reject(open.error);
        open.onblocked = () => reject(new Error('请先关闭其他复习页面再试。'));
      });
    }
    return new Promise((resolve, reject) => {
      const tx = db.transaction('edits', 'readwrite');
      const req = action(tx.objectStore('edits'));
      tx.oncomplete = () => resolve(req?.result);
      tx.onabort = () => reject(new Error('浏览器未能保存待同步记录，请检查存储空间。'));
    });
  }
  const queued = () => outbox(s => s.index('account').getAll(account));
  async function enqueue(ops) {
    await outbox(s => {
      for (let i = 0; i < ops.length; i += 1000)
        s.add({ account, ops: ops.slice(i, i + 1000) });
    });
    pending += Math.ceil(ops.length / 1000);
  }

  async function post(path, body, token) {
    if (!configured) throw new Error('尚未配置个人登录。');
    if (window.navigator?.onLine === false) throw new Error('网络已断开，联网后再试。');
    const stop = new AbortController();
    const timer = setTimeout(() => stop.abort(), 15000);
    try {
      const r = await fetch(base + path, {
        method: 'POST', credentials: 'omit', cache: 'no-store', redirect: 'error',
        referrerPolicy: 'no-referrer', signal: stop.signal,
        headers: { apikey: key, 'Content-Type': 'application/json',
          ...(token ? { Authorization: 'Bearer ' + token } : {}) },
        body: JSON.stringify(body)
      });
      if (!r.ok) {
        const message = r.status === 429 ? '操作太频繁，稍后再试。' :
          r.status === 403 ? '这个账号没有个人库权限。' :
          r.status === 401 ? '登录已过期，请重新登录。' :
          path.includes('grant_type=password') ? '登录失败，请检查邮箱和密码。' :
          '同步请求失败，请检查服务配置（' + r.status + '）。';
        throw Object.assign(new Error(message), { status: r.status });
      }
      return r.status === 204 ? null : await r.json();
    } catch (e) {
      if (e.status) throw e;
      throw new Error('暂时连不上同步服务，请检查网络。');
    } finally { clearTimeout(timer); }
  }
  function parseSession(t) {
    if (!/^[\da-f]{8}-(?:[\da-f]{4}-){3}[\da-f]{12}$/i.test(t?.user?.id) ||
        !t.access_token || !t.refresh_token) throw new Error('登录信息无效。');
    return { uid: t.user.id, email: t.user.email || '', access: t.access_token, refresh: t.refresh_token };
  }
  async function rpc(ops) {
    const request = () => post('/rest/v1/rpc/tem4_sync', { p_since: rev, p_ops: ops }, session.access);
    let result;
    try { result = await request(); }
    catch (e) {
      if (e.status !== 401) throw e;
      const refreshed = await post('/auth/v1/token?grant_type=refresh_token',
        { refresh_token: session.refresh }).catch(err => {
          if ([400, 401, 403].includes(err.status))
            throw Object.assign(new Error('登录已过期，请重新登录。'), { status: 401 });
          throw err;
        });
      const replacement = parseSession(refreshed);
      if (replacement.uid !== session.uid) throw Object.assign(new Error('账号已变更。'), {status: 401});
      session = replacement;
      if (account) persist();
      result = await request();
    }
    if (result?.owner !== session.uid)
      throw Object.assign(new Error('账号验证失败，请重新登录。'), { status: 403 });
    if (!Number.isSafeInteger(result.revision) || result.revision < rev ||
        typeof result.accepted !== 'boolean' || !Array.isArray(result.changes) ||
        (!ops.length && !result.accepted)) throw new Error('同步服务返回了无效的数据。');
    apply(result.changes);
    rev = result.revision;
    return result.accepted;
  }

  // Keep a separate snapshot of what the UI actually saw, so saving a stale tab
  // does not delete unrelated records that arrived from another device.
  function diff(next) {
    if (!map(next)) throw new Error('个人数据格式错误。');
    const ops = [];
    for (const bucket of new Set([...Object.keys(next), ...Object.keys(shown)])) {
      if (!validId(bucket) || (Object.hasOwn(next, bucket) && !map(next[bucket])))
        throw new Error('个人数据应按编号保存。');
      const before = Object.hasOwn(shown, bucket) ? shown[bucket] : {};
      const after = Object.hasOwn(next, bucket) ? next[bucket] : {};
      for (const id of new Set([...Object.keys(before), ...Object.keys(after)])) {
        check(bucket, id);
        const value = Object.hasOwn(after, id) ? after[id] : null;
        if (!Object.hasOwn(before, id) || JSON.stringify(before[id]) !== JSON.stringify(value))
          ops.push({ bucket, key: id, value });
      }
    }
    return ops;
  }
  function apply(ops) {
    for (const { bucket, key: id, value } of ops) {
      check(bucket, id);
      if (!Object.hasOwn(data, bucket)) data[bucket] = {};
      if (value == null) delete data[bucket][id];
      else data[bucket][id] = value;
    }
  }
  const stamp = item => Number(item?.updatedAt) || Date.parse(item?.updatedAt) || 0;
  function mergeable({ bucket, key: id, value }) {
    const local = stamp(value), remote = stamp(data[bucket]?.[id]);
    return !remote || !local || local >= remote;
  }
  async function flush(pull) {
    requireOwner();
    let queue = await queued();
    pending = queue.length;
    try {
      if (pull) await rpc([]);
      for (const batch of queue) {
        for (let retry = 0; ; retry++) {
          const ops = batch.ops.filter(mergeable);
          if (!ops.length || await rpc(ops)) {
            apply(ops);
            await outbox(s => s.delete(batch.seq));
            pending--;
            break;
          }
          if (retry >= 3) throw new Error('其他设备正在更新，请稍后再同步。');
        }
      }
      error = '';
    } catch (e) {
      if ([401, 403].includes(e.status)) {
        clear(e.message);
        throw e;
      }
      error = e.message;
      queue = await queued();
      pending = queue.length;
      for (const batch of queue) apply(batch.ops.filter(mergeable));
      announce();
      throw e;
    }
    return announce();
  }
  function snapshot() {
    requireOwner();
    shown = copy(data);
    return copy(shown);
  }
  async function connect(candidate) {
    try {
      session = candidate;
      await rpc([]); // Must pass server authorization before reading the local outbox.
      account = sessionKey + ':' + session.uid;
      persist();
      await flush(false).catch(e => { if (!account || !pending) throw e; });
      return status();
    } catch (e) {
      clear(e.message);
      throw e;
    }
  }
  async function init() {
    if (!configured || account) return status();
    let candidate;
    try { candidate = JSON.parse(sessionStorage.getItem(sessionKey)); } catch { /* optional */ }
    if (!candidate?.uid || !candidate.access || !candidate.refresh) return status();
    try { return await connect(candidate); } catch { return status(); }
  }
  async function signIn(email, password) {
    if (account) throw new Error('请先退出当前账号。');
    if (!email?.trim() || !password) throw new Error('请输入邮箱和密码。');
    const token = await post('/auth/v1/token?grant_type=password', { email: email.trim(), password });
    return connect(parseSession(token));
  }
  function signOut() {
    const token = session?.access;
    const result = clear();
    if (token) post('/auth/v1/logout?scope=local', {}, token).catch(() => {});
    return result;
  }
  async function save(next) {
    requireOwner();
    const ops = diff(next);
    if (ops.length) await enqueue(ops);
    shown = next;
    if (!pending) return status();
    try { return await flush(false); }
    catch (e) { if (!account || !pending) throw e; return status(); }
  }
  window.TEM4Auth = Object.freeze({
    status, init: () => run(init), signIn: (email, pw) => run(() => signIn(email, pw)),
    signOut: () => run(signOut), load: () => run(snapshot),
    save: state => { const next = copy(state); return run(() => save(next)); },
    sync: () => run(async () => { await flush(true); return snapshot(); })
  });
  window.addEventListener('online', () => {
    if (account && pending) run(() => flush(true)).catch(() => {});
  });
})();
