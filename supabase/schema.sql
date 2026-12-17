-- Jeddah Mzlat: run this ONCE in Supabase > SQL Editor
-- First create the client's user in Authentication > Users, then run this.
-- The oldest user becomes the admin automatically.

create table if not exists public.admins (email text primary key);
alter table public.admins enable row level security;
insert into public.admins(email) select email from auth.users order by created_at limit 1 on conflict do nothing;

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from public.admins where lower(email) = lower(coalesce(auth.jwt() ->> 'email','')))
$$;
grant execute on function public.is_admin() to anon, authenticated;

create table if not exists public.categories (
  id uuid primary key default gen_random_uuid(),
  slug text unique not null,
  name text not null,
  description text not null default '',
  sort int not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.posts (
  id uuid primary key default gen_random_uuid(),
  category_id uuid not null references public.categories(id) on delete restrict,
  slug text unique not null,
  title text not null,
  excerpt text not null default '',
  body text not null default '',
  cover_url text,
  published boolean not null default false,
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists posts_cat_idx on public.posts(category_id);
create index if not exists posts_pub_idx on public.posts(published, published_at desc);

alter table public.categories enable row level security;
alter table public.posts enable row level security;

drop policy if exists "cat read" on public.categories;
drop policy if exists "cat write" on public.categories;
create policy "cat read" on public.categories for select using (true);
create policy "cat write" on public.categories for all using (public.is_admin()) with check (public.is_admin());

drop policy if exists "post read" on public.posts;
drop policy if exists "post write" on public.posts;
create policy "post read" on public.posts for select using (published or public.is_admin());
create policy "post write" on public.posts for all using (public.is_admin()) with check (public.is_admin());

-- images bucket (public read, only admin writes)
insert into storage.buckets (id, name, public) values ('media','media', true) on conflict (id) do update set public = true;
drop policy if exists "media write" on storage.objects;
drop policy if exists "media update" on storage.objects;
drop policy if exists "media delete" on storage.objects;
create policy "media write" on storage.objects for insert with check (bucket_id = 'media' and public.is_admin());
create policy "media update" on storage.objects for update using (bucket_id = 'media' and public.is_admin());
create policy "media delete" on storage.objects for delete using (bucket_id = 'media' and public.is_admin());

-- starter sections (the client can rename / add more from the panel)
insert into public.categories (slug, name, description, sort) values
 ('jeddah-shades','مظلات جدة','كل ما يخص المظلات في جدة: أنواعها وأسعارها وطرق التركيب.',1),
 ('car-shades','مظلات سيارات','مقالات عن مظلات السيارات: الخامات والمقاسات والأسعار.',2),
 ('sandwich-panel','ساندوتش بانل','مقالات عن ألواح الساندوتش بانل للأسقف والغرف والهناجر.',3),
 ('school-shades','مظلات مدارس جدة','مظلات المدارس والساحات في جدة.',4),
 ('screens','سواتر','سواتر الحدائق والأسطح والمنازل.',5),
 ('hangars','هناجر','هناجر المستودعات والورش.',6),
 ('pergolas','برجولات','برجولات الحدائق والجلسات الخارجية.',7),
 ('contracting','مقاولات','البناء والملاحق والترميم.',8)
on conflict (slug) do nothing;

-- table privileges (newer Supabase projects do not grant these automatically; RLS above still protects the data)
grant usage on schema public to anon, authenticated;
grant select on public.categories, public.posts to anon, authenticated;
grant insert, update, delete on public.categories, public.posts to authenticated;
grant execute on function public.is_admin() to anon, authenticated;
