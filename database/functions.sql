-- IdeaVerse database functions
-- Run after schema.sql and before/with policies as needed.

-- ---------------------------------------------------------------------------
-- Like count maintenance (atomic, server-side)
-- ---------------------------------------------------------------------------
create or replace function public.handle_like_insert()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    update public.posts
    set likes_count = likes_count + 1
    where id = new.post_id;
    return new;
end;
$$;

create or replace function public.handle_like_delete()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    update public.posts
    set likes_count = greatest(likes_count - 1, 0)
    where id = old.post_id;
    return old;
end;
$$;

drop trigger if exists trg_likes_after_insert on public.likes;
create trigger trg_likes_after_insert
after insert on public.likes
for each row
execute function public.handle_like_insert();

drop trigger if exists trg_likes_after_delete on public.likes;
create trigger trg_likes_after_delete
after delete on public.likes
for each row
execute function public.handle_like_delete();

-- ---------------------------------------------------------------------------
-- Toggle like (safe, atomic, idempotent from client perspective)
-- Returns: liked (bool), likes_count (int)
-- ---------------------------------------------------------------------------
create or replace function public.toggle_like(p_post_id uuid)
returns table(liked boolean, likes_count integer)
language plpgsql
security definer
set search_path = public
as $$
declare
    v_user_id uuid;
    v_existing uuid;
    v_likes integer;
begin
    v_user_id := auth.uid();
    if v_user_id is null then
        raise exception 'Authentication required' using errcode = '42501';
    end if;

    if not exists (select 1 from public.posts p where p.id = p_post_id and p.is_published = true) then
        raise exception 'Post not found' using errcode = 'P0002';
    end if;

    select l.id into v_existing
    from public.likes l
    where l.post_id = p_post_id and l.user_id = v_user_id
    for update;

    if v_existing is not null then
        delete from public.likes where id = v_existing;
        select p.likes_count into v_likes from public.posts p where p.id = p_post_id;
        return query select false, coalesce(v_likes, 0);
    else
        insert into public.likes (post_id, user_id)
        values (p_post_id, v_user_id)
        on conflict (post_id, user_id) do nothing;

        -- If conflict did nothing (race), treat as liked.
        select p.likes_count into v_likes from public.posts p where p.id = p_post_id;
        return query select true, coalesce(v_likes, 0);
    end if;
end;
$$;

revoke all on function public.toggle_like(uuid) from public;
grant execute on function public.toggle_like(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Share count maintenance (atomic, server-side)
-- ---------------------------------------------------------------------------
create or replace function public.handle_share_insert()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    update public.posts
    set shares_count = shares_count + 1
    where id = new.post_id;
    return new;
end;
$$;

create or replace function public.handle_share_delete()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    update public.posts
    set shares_count = greatest(shares_count - 1, 0)
    where id = old.post_id;
    return old;
end;
$$;

drop trigger if exists trg_shares_after_insert on public.shares;
create trigger trg_shares_after_insert
after insert on public.shares
for each row
execute function public.handle_share_insert();

drop trigger if exists trg_shares_after_delete on public.shares;
create trigger trg_shares_after_delete
after delete on public.shares
for each row
execute function public.handle_share_delete();

-- ---------------------------------------------------------------------------
-- Toggle share (safe, atomic, idempotent)
-- Returns: shared (bool), shares_count (int)
-- ---------------------------------------------------------------------------
create or replace function public.toggle_share(p_post_id uuid)
returns table(shared boolean, shares_count integer)
language plpgsql
security definer
set search_path = public
as $$
declare
    v_user_id uuid;
    v_existing uuid;
    v_shares integer;
begin
    v_user_id := auth.uid();
    if v_user_id is null then
        raise exception 'Authentication required' using errcode = '42501';
    end if;

    if not exists (select 1 from public.posts p where p.id = p_post_id and p.is_published = true) then
        raise exception 'Post not found' using errcode = 'P0002';
    end if;

    select l.id into v_existing
    from public.shares l
    where l.post_id = p_post_id and l.user_id = v_user_id
    for update;

    if v_existing is not null then
        delete from public.shares where id = v_existing;
        select p.shares_count into v_shares from public.posts p where p.id = p_post_id;
        return query select false, coalesce(v_shares, 0);
    else
        insert into public.shares (post_id, user_id)
        values (p_post_id, v_user_id)
        on conflict (post_id, user_id) do nothing;

        select p.shares_count into v_shares from public.posts p where p.id = p_post_id;
        return query select true, coalesce(v_shares, 0);
    end if;
end;
$$;

revoke all on function public.toggle_share(uuid) from public;
grant execute on function public.toggle_share(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Set AI summary (separate from original content)
-- SECURITY DEFINER so the publishable anon key can update only AI fields.
-- ---------------------------------------------------------------------------
create or replace function public.set_post_ai_summary(
    p_post_id uuid,
    p_summary text,
    p_status text
)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
    if p_status not in ('pending', 'completed', 'failed', 'skipped') then
        raise exception 'Invalid AI status' using errcode = '22023';
    end if;
    if char_length(coalesce(p_summary, '')) > 4000 then
        raise exception 'AI summary is too long' using errcode = '22023';
    end if;

    update public.posts
       set ai_summary = nullif(btrim(coalesce(p_summary, '')), ''),
           ai_status = p_status
     where id = p_post_id
       and is_published = true;
end;
$$;

revoke all on function public.set_post_ai_summary(uuid, text, text) from public;
grant execute on function public.set_post_ai_summary(uuid, text, text) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Feed RPC: posts with viewer like state (efficient single query)
-- ---------------------------------------------------------------------------
create or replace function public.get_posts_feed(
    p_sort text default 'latest',
    p_limit integer default 10,
    p_offset integer default 0
)
returns table(
    id uuid,
    author_name varchar,
    original_content text,
    ai_summary text,
    ai_status varchar,
    likes_count integer,
    shares_count integer,
    created_at timestamptz,
    viewer_has_liked boolean,
    viewer_has_shared boolean
)
language sql
stable
security definer
set search_path = public
as $$
    select
        p.id,
        p.author_name,
        p.original_content,
        p.ai_summary,
        p.ai_status,
        p.likes_count,
        p.shares_count,
        p.created_at,
        exists (
            select 1
            from public.likes l
            where l.post_id = p.id
              and l.user_id = auth.uid()
        ) as viewer_has_liked,
        exists (
            select 1
            from public.shares s
            where s.post_id = p.id
              and s.user_id = auth.uid()
        ) as viewer_has_shared
    from public.posts p
    where p.is_published = true
    order by
        case when p_sort = 'most_liked' then p.likes_count end desc nulls last,
        case when p_sort = 'oldest' then p.created_at end asc nulls last,
        case when p_sort = 'latest' then p.created_at end desc nulls last,
        p.created_at desc
    limit greatest(1, least(coalesce(p_limit, 10), 50))
    offset greatest(0, coalesce(p_offset, 0));
$$;

revoke all on function public.get_posts_feed(text, integer, integer) from public;
grant execute on function public.get_posts_feed(text, integer, integer) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Stats RPC
-- ---------------------------------------------------------------------------
create or replace function public.get_community_stats()
returns table(total_ideas bigint, total_likes bigint, unique_contributors bigint)
language sql
stable
security definer
set search_path = public
as $$
    select
        count(*)::bigint as total_ideas,
        coalesce(sum(p.likes_count), 0)::bigint as total_likes,
        count(distinct lower(btrim(p.author_name)))::bigint as unique_contributors
    from public.posts p
    where p.is_published = true;
$$;

revoke all on function public.get_community_stats() from public;
grant execute on function public.get_community_stats() to anon, authenticated;
