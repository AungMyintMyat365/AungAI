create table if not exists users (
  id text primary key,
  created_at timestamptz default now(),
  metadata jsonb default '{}'::jsonb
);

create table if not exists tasks (
  id text primary key,
  user_id text not null,
  instruction text not null,
  source text not null,
  status text not null,
  plan jsonb default '{}'::jsonb,
  metadata jsonb default '{}'::jsonb,
  created_at timestamptz default now(),
  updated_at timestamptz
);

create table if not exists approvals (
  id uuid primary key default gen_random_uuid(),
  task_id text not null,
  preview text,
  impact text,
  status text not null,
  confirmations_required int not null default 1,
  confirmations_received int not null default 0,
  created_at timestamptz default now(),
  updated_at timestamptz
);

create table if not exists memory (
  id uuid primary key default gen_random_uuid(),
  user_id text not null,
  key text not null,
  value jsonb not null default '{}'::jsonb,
  created_at timestamptz default now()
);

create table if not exists logs (
  id uuid primary key default gen_random_uuid(),
  task_id text,
  level text not null,
  message text not null,
  metadata jsonb default '{}'::jsonb,
  created_at timestamptz default now()
);

create table if not exists settings (
  id uuid primary key default gen_random_uuid(),
  user_id text not null,
  name text not null,
  value jsonb not null,
  created_at timestamptz default now(),
  updated_at timestamptz
);

create index if not exists idx_approvals_task_id on approvals(task_id);
create index if not exists idx_tasks_user_id on tasks(user_id);
create index if not exists idx_logs_task_id on logs(task_id);
create unique index if not exists idx_settings_user_name on settings(user_id, name);

