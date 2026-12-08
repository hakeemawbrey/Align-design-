-- Instagram comment-to-DM log: one row per comment that matched a keyword.
-- The primary key is what stops anyone getting the same DM twice, and the
-- table doubles as the list of everyone who asked (export it from the
-- Table Editor). Only the Edge Function writes here, with the service-role
-- key; row-level security is on with no policies, so app clients can't read it.

create table public.ig_comment_dms (
  comment_id  text primary key,
  account_id  text not null,                 -- the Instagram account that was commented on
  media_id    text,                          -- the post or reel
  from_id     text,                          -- the commenter's Instagram-scoped id
  username    text,
  comment     text,
  rule        text,
  keyword     text,
  status      text not null check (status in ('sending', 'sent', 'failed')),
  error       text,
  created_at  timestamptz not null default now(),
  sent_at     timestamptz
);

create index ig_comment_dms_created_at on public.ig_comment_dms (created_at desc);

alter table public.ig_comment_dms enable row level security;
