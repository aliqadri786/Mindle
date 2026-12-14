-- IdeaVerse Row Level Security policies
-- Run after schema.sql and functions.sql.
-- IMPORTANT: Never disable RLS to make the app work.

alter table public.posts enable row level security;
alter table public.likes enable row level security;

-- Force RLS for table owners too (defense in depth in managed contexts).
alter table public.posts force row level security;
alter table public.likes force row level security;

-- ---------------------------------------------------------------------------
-- posts policies
-- ---------------------------------------------------------------------------
drop policy if exists "Public can read published posts" on public.posts;
create policy "Public can read published posts"
on public.posts
for select
to anon, authenticated
using (is_published = true);

drop policy if exists "Anyone can submit valid posts" on public.posts;
create policy "Anyone can submit valid posts"
on public.posts
for insert
to anon, authenticated
with check (
    is_published = true
    and length(btrim(author_name)) between 1 and 60
    and length(btrim(original_content)) between 1 and 12000
    and length(btrim(original_plaintext)) between 1 and 10000
    and ai_status in ('pending', 'completed', 'failed', 'skipped')
    and likes_count = 0
);

-- No update/delete policies for anon/authenticated: visitors cannot edit or
-- delete other people's posts. Updates to ai_summary/ai_status/likes_count
-- are performed via privileged service-side operations or SECURITY DEFINER
-- functions where appropriate.

-- ---------------------------------------------------------------------------
-- likes policies
-- ---------------------------------------------------------------------------
drop policy if exists "Public can read likes" on public.likes;
create policy "Public can read likes"
on public.likes
for select
to anon, authenticated
using (true);

drop policy if exists "Users can insert their own likes" on public.likes;
create policy "Users can insert their own likes"
on public.likes
for insert
to authenticated
with check (auth.uid() = user_id);

drop policy if exists "Users can delete their own likes" on public.likes;
create policy "Users can delete their own likes"
on public.likes
for delete
to authenticated
using (auth.uid() = user_id);

-- No update policy on likes: likes are immutable toggles (insert/delete only).

-- ---------------------------------------------------------------------------
-- shares policies
-- ---------------------------------------------------------------------------
drop policy if exists "Public can read shares" on public.shares;
create policy "Public can read shares"
on public.shares
for select
to anon, authenticated
using (true);

drop policy if exists "Users can insert their own shares" on public.shares;
create policy "Users can insert their own shares"
on public.shares
for insert
to authenticated
with check (auth.uid() = user_id);

drop policy if exists "Users can delete their own shares" on public.shares;
create policy "Users can delete their own shares"
on public.shares
for delete
to authenticated
using (auth.uid() = user_id);

-- No update policy on shares: shares are immutable toggles (insert/delete only).

-- ---------------------------------------------------------------------------
-- Grants (least privilege; RLS still applies)
-- ---------------------------------------------------------------------------
grant usage on schema public to anon, authenticated;
grant select, insert on public.posts to anon, authenticated;
grant select, insert, delete on public.likes to anon, authenticated;
grant select, insert, delete on public.shares to anon, authenticated;

-- Do NOT grant update/delete on posts to anon/authenticated.
revoke update, delete on public.posts from anon, authenticated;
revoke update on public.likes from anon, authenticated;
revoke update on public.shares from anon, authenticated;
