-- Dedicated Supabase project. Run ONCE as its administrator, then provision
-- the only owner separately (see ../README.md). No credentials belong here.
begin;

create schema tem4_private;
revoke all on schema tem4_private from public, anon, authenticated;
grant usage on schema tem4_private to authenticated;

-- A single pre-provisioned row, never a first-visitor-wins registration.
create table tem4_private.owner (
  only_row boolean not null default true primary key check (only_row),
  owner_id uuid not null unique references auth.users(id) on delete restrict,
  revision bigint not null default 0 check (revision >= 0)
);

create table tem4_private.records (
  owner_id uuid not null references tem4_private.owner(owner_id) on delete cascade,
  bucket text not null check (bucket ~ '^[A-Za-z][A-Za-z0-9_]{0,63}$'
                                and bucket not in ('prototype','constructor')),
  item_key text not null check (length(item_key) between 1 and 512
                                and item_key not in ('__proto__','prototype','constructor')),
  value jsonb, -- null = tombstone so another device can see a deletion
  revision bigint not null check (revision > 0),
  primary key (owner_id, bucket, item_key)
);
create index tem4_records_since on tem4_private.records (owner_id, revision);

alter table tem4_private.owner enable row level security;
alter table tem4_private.records enable row level security;
revoke all on tem4_private.owner, tem4_private.records from public, anon, authenticated;
grant select, update (revision) on tem4_private.owner to authenticated;
grant select, insert, update (value, revision) on tem4_private.records to authenticated;

create policy tem4_own_header on tem4_private.owner for select to authenticated
  using ((select auth.uid()) = owner_id);
create policy tem4_own_revision on tem4_private.owner for update to authenticated
  using ((select auth.uid()) = owner_id) with check ((select auth.uid()) = owner_id);
create policy tem4_own_read on tem4_private.records for select to authenticated
  using ((select auth.uid()) = owner_id);
create policy tem4_own_create on tem4_private.records for insert to authenticated
  with check ((select auth.uid()) = owner_id and exists (select 1 from tem4_private.owner));
create policy tem4_own_write on tem4_private.records for update to authenticated
  using ((select auth.uid()) = owner_id) with check ((select auth.uid()) = owner_id);

-- Keep tem4_private out of the exposed schemas. One RPC, one row lock.
-- A stale client receives only the missing records, then merges and retries.
create function public.tem4_sync(p_since bigint, p_ops jsonb)
returns jsonb language plpgsql security invoker set search_path = ''
as $$
declare
  uid uuid := auth.uid();
  current_rev bigint;
  changes jsonb := '[]'::jsonb;
  accepted boolean;
begin
  select o.revision into current_rev from tem4_private.owner o
  where o.owner_id = uid for update;
  if not found then
    raise exception 'Not the provisioned owner' using errcode = '42501';
  end if;
  if p_since is null or p_since < 0 or p_since > current_rev or
     jsonb_typeof(p_ops) is distinct from 'array' or jsonb_array_length(p_ops) > 20000 then
    raise exception 'Invalid synchronization request' using errcode = '22023';
  end if;

  accepted := current_rev = p_since or p_ops = '[]'::jsonb;
  if current_rev > p_since then
    select coalesce(jsonb_agg(jsonb_build_object(
      'bucket', r.bucket, 'key', r.item_key, 'value', r.value
    )), '[]'::jsonb) into changes
      from tem4_private.records r where r.owner_id = uid and r.revision > p_since;
  elsif p_ops <> '[]'::jsonb then
    if exists (select 1 from jsonb_array_elements(p_ops) as t(op)
               where jsonb_typeof(op) <> 'object' or not (op ?& array['bucket','key','value'])) then
      raise exception 'Invalid patch' using errcode = '22023';
    end if;
    current_rev := current_rev + 1;
    update tem4_private.owner set revision = current_rev where owner_id = uid;
    insert into tem4_private.records (owner_id, bucket, item_key, value, revision)
      select uid, op->>'bucket', op->>'key', nullif(op->'value', 'null'::jsonb), current_rev
        from jsonb_array_elements(p_ops) as t(op)
      on conflict (owner_id, bucket, item_key) do update
        set value = excluded.value, revision = excluded.revision;
  end if;
  return jsonb_build_object('owner', uid, 'accepted', accepted, 'revision', current_rev, 'changes', changes);
end;
$$;

revoke all on function public.tem4_sync(bigint,jsonb) from public, anon, authenticated;
grant execute on function public.tem4_sync(bigint,jsonb) to authenticated;
commit;
