alter table public.consultation_requests add column retention_ends_at timestamptz;
create table public.consultation_marketing_contacts (
  id uuid primary key,
  ctx text not null check (ctx='광주_챔피언스시티'),
  visitor_name text not null check (visitor_name ~ '^[가-힣]{1,6}$'),
  phone text not null check (phone ~ '^[0-9]{11}$'),
  consented_at timestamptz not null default now(),
  expires_at timestamptz not null,
  phone_ad_consent boolean not null default false,
  consent_version text not null,
  consent_snapshot jsonb not null,
  withdrawn_at timestamptz
);
alter table public.consultation_marketing_contacts enable row level security;
revoke all on public.consultation_marketing_contacts from public,anon,authenticated;
grant select,insert,update,delete on public.consultation_marketing_contacts to service_role;
create index consultation_marketing_expiry on public.consultation_marketing_contacts(expires_at);
create index consultation_booking_expiry on public.consultation_requests(retention_ends_at);

create function public.submit_champions_city_consented(
 p_id uuid,p_name text,p_phone text,p_visit_at timestamptz,p_submission_key text,
 p_notifications_enabled boolean,p_consent jsonb
) returns jsonb language plpgsql security invoker set search_path='' as $$
declare result jsonb;
begin
 if p_consent->>'privacyConsent' is distinct from 'true'
   or p_consent->>'adultConsent' is distinct from 'true'
   or p_consent->'policy'->>'version' is distinct from 'champions-consent-2026-09-30-v1'
 then raise exception 'consent_required'; end if;
 if p_consent->>'phoneAdConsent'='true' and p_consent->>'marketingConsent' is distinct from 'true'
 then raise exception 'marketing_consent_required'; end if;
 result := public.submit_champions_city_consultation(p_id,p_name,p_phone,p_visit_at,p_submission_key,p_notifications_enabled);
 if (result->>'is_new')::boolean then
  update public.consultation_requests set privacy_consent=true,privacy_consent_at=now(),
   privacy_consent_version='champions-consent-2026-09-30-v1',privacy_consent_snapshot=p_consent,
   retention_ends_at=p_visit_at+interval '90 days' where id=p_id;
  if p_consent->>'marketingConsent'='true' then
   insert into public.consultation_marketing_contacts
    (id,ctx,visitor_name,phone,expires_at,phone_ad_consent,consent_version,consent_snapshot)
   values (p_id,'광주_챔피언스시티',p_name,p_phone,now()+interval '3 years',
    (p_consent->>'phoneAdConsent')::boolean,'champions-consent-2026-09-30-v1',p_consent);
  end if;
 elsif (select privacy_consent_snapshot from public.consultation_requests where id=p_id) is distinct from p_consent then
   raise exception 'request_conflict';
 end if;
 return result;
end $$;
revoke all on function public.submit_champions_city_consented(uuid,text,text,timestamptz,text,boolean,jsonb) from public,anon,authenticated;
grant execute on function public.submit_champions_city_consented(uuid,text,text,timestamptz,text,boolean,jsonb) to service_role;

