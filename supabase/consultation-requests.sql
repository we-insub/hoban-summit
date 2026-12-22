create table public.consultation_requests (
  id uuid primary key,
  ctx text not null check (ctx = '광주_챔피언스시티'),
  model_house_id text references public.model_houses(id),
  visitor_name text not null check (char_length(visitor_name) between 1 and 80),
  phone text not null check (phone ~ '^0[0-9]{8,10}$'),
  visit_at timestamptz not null,
  consultation_content text not null,
  status text not null default 'pending' check (status in ('pending','confirmed','cancelled','completed')),
  notification_status text not null default 'awaiting_configuration'
    check (notification_status in ('awaiting_configuration','pending','sent','failed')),
  notified_at timestamptz,
  submission_key text not null,
  created_at timestamptz not null default now()
);
comment on table public.consultation_requests is '외부 챔피언스시티 사이트 방문 상담 신청. 기존 회원 예약과 별도 접수.';
comment on column public.consultation_requests.visit_at is '방문 희망 일시. 입력은 한국 시간(Asia/Seoul), 저장은 timestamptz.';
alter table public.consultation_requests enable row level security;
revoke all on public.consultation_requests from public, anon, authenticated;
grant select, insert, update, delete on public.consultation_requests to service_role;
create index consultation_requests_phone_created on public.consultation_requests(phone, created_at);
create index consultation_requests_submission_created on public.consultation_requests(submission_key, created_at);
create index consultation_requests_ctx_created on public.consultation_requests(ctx, created_at desc);
create index consultation_requests_model_house on public.consultation_requests(model_house_id);

create function public.submit_champions_city_consultation(
  p_id uuid, p_name text, p_phone text, p_visit_at timestamptz,
  p_submission_key text, p_notifications_enabled boolean
) returns jsonb language plpgsql security invoker set search_path = '' as $$
declare existing public.consultation_requests; result public.consultation_requests;
begin
  perform pg_advisory_xact_lock(hashtextextended(p_phone, 0));
  perform pg_advisory_xact_lock(hashtextextended(p_submission_key, 1));
  select * into existing from public.consultation_requests where id = p_id;
  if found then
    if existing.visitor_name <> p_name or existing.phone <> p_phone or existing.visit_at <> p_visit_at then
      raise exception 'request_conflict';
    end if;
    return jsonb_build_object('id', existing.id, 'is_new', false);
  end if;
  if (select count(*) from public.consultation_requests where phone = p_phone and created_at > now()-interval '1 hour') >= 3
    or (select count(*) from public.consultation_requests where submission_key = p_submission_key and created_at > now()-interval '1 hour') >= 10 then
    raise exception 'rate_limit';
  end if;
  if p_visit_at <= now() then raise exception 'past_visit'; end if;
  insert into public.consultation_requests (
    id, ctx, model_house_id, visitor_name, phone, visit_at,
    consultation_content, submission_key, notification_status
  ) values (
    p_id, '광주_챔피언스시티',
    (select id from public.model_houses where name = '챔피언스시티' order by id limit 1),
    p_name, p_phone, p_visit_at,
    '광주 챔피언스시티 방문 상담 신청' || chr(10) ||
    '이름: ' || p_name || chr(10) || '전화번호: ' || p_phone || chr(10) ||
    '방문 희망 일시: ' || to_char(p_visit_at at time zone 'Asia/Seoul', 'YYYY-MM-DD HH24:MI') || ' (한국 시간)',
    p_submission_key,
    case when p_notifications_enabled then 'pending' else 'awaiting_configuration' end
  ) returning * into result;
  return jsonb_build_object('id',result.id,'is_new',true);
end $$;
revoke all on function public.submit_champions_city_consultation(uuid,text,text,timestamptz,text,boolean) from public,anon,authenticated;
grant execute on function public.submit_champions_city_consultation(uuid,text,text,timestamptz,text,boolean) to service_role;
