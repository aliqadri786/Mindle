-- IdeaVerse database schema
-- Run in Supabase SQL editor (or via migrations) before deploying the app.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------------
-- posts
-- ---------------------------------------------------------------------------
create table if not exists public.posts (
    id uuid primary key default gen_random_uuid(),
    author_name varchar(60) not null,
    original_content text not null,
    original_plaintext text not null default '',
    ai_summary text,
    ai_status varchar(20) not null default 'pending'
        constraint posts_ai_status_check
        check (ai_status in ('pending', 'completed', 'failed', 'skipped')),
    likes_count integer not null default 0
        constraint posts_likes_count_non_negative check (likes_count >= 0),
    shares_count integer not null default 0
        constraint posts_shares_count_non_negative check (shares_count >= 0),
    is_published boolean not null default true,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    constraint posts_author_name_not_blank check (length(btrim(author_name)) > 0),
    constraint posts_original_content_not_blank check (length(btrim(original_content)) > 0),
    constraint posts_original_content_length check (char_length(original_content) <= 12000),
    constraint posts_plaintext_length check (char_length(original_plaintext) <= 10000)
);

comment on table public.posts is 'Public idea posts submitted to IdeaVerse.';
comment on column public.posts.original_content is 'Sanitized HTML rich-text content authored by the user.';
comment on column public.posts.original_plaintext is 'Plain-text extraction used for AI analysis and validation.';
comment on column public.posts.ai_summary is 'AI-generated explanation; never replaces original_content.';
comment on column public.posts.ai_status is 'pending | completed | failed | skipped';

-- ---------------------------------------------------------------------------
-- likes
-- ---------------------------------------------------------------------------
create table if not exists public.likes (
    id uuid primary key default gen_random_uuid(),
    post_id uuid not null references public.posts(id) on delete cascade,
    user_id uuid not null,
    created_at timestamptz not null default now(),
    constraint likes_post_user_unique unique (post_id, user_id)
);

comment on table public.likes is 'One like per anonymous authenticated user per post.';

-- ---------------------------------------------------------------------------
-- shares
-- ---------------------------------------------------------------------------
create table if not exists public.shares (
    id uuid primary key default gen_random_uuid(),
    post_id uuid not null references public.posts(id) on delete cascade,
    user_id uuid not null,
    created_at timestamptz not null default now(),
    constraint shares_post_user_unique unique (post_id, user_id)
);

comment on table public.shares is 'One share per anonymous authenticated user per post.';

-- ---------------------------------------------------------------------------
-- shares
-- ---------------------------------------------------------------------------
create table if not exists public.shares (
    id uuid primary key default gen_random_uuid(),
    post_id uuid not null references public.posts(id) on delete cascade,
    user_id uuid not null,
    created_at timestamptz not null default now(),
    constraint shares_post_user_unique unique (post_id, user_id)
);

comment on table public.shares is 'One share per anonymous authenticated user per post.';

-- ---------------------------------------------------------------------------
-- updated_at trigger
-- ---------------------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists trg_posts_set_updated_at on public.posts;
create trigger trg_posts_set_updated_at
before update on public.posts
for each row
execute function public.set_updated_at();
