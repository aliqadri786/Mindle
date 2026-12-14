-- IdeaVerse indexes
-- Run after schema.sql.

-- Feed: latest / oldest
create index if not exists idx_posts_published_created_at
    on public.posts (created_at desc)
    where is_published = true;

create index if not exists idx_posts_published_created_at_asc
    on public.posts (created_at asc)
    where is_published = true;

-- Feed: most liked (tie-breaker by recency)
create index if not exists idx_posts_published_likes_created
    on public.posts (likes_count desc, created_at desc)
    where is_published = true;

-- Feed: most shared (tie-breaker by recency)
create index if not exists idx_posts_published_shares_created
    on public.posts (shares_count desc, created_at desc)
    where is_published = true;

-- Likes lookups
create index if not exists idx_likes_post_id on public.likes (post_id);
create index if not exists idx_likes_user_id on public.likes (user_id);
create index if not exists idx_likes_post_user on public.likes (post_id, user_id);

-- Shares lookups
create index if not exists idx_shares_post_id on public.shares (post_id);
create index if not exists idx_shares_user_id on public.shares (user_id);
create index if not exists idx_shares_post_user on public.shares (post_id, user_id);
