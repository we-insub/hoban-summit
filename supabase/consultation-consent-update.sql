alter table public.consultation_requests
  add column privacy_consent boolean,
  add column privacy_consent_at timestamptz,
  add column privacy_consent_version text,
  add column privacy_consent_snapshot jsonb;
alter table public.consultation_requests add constraint consultation_name_hangul
  check (visitor_name ~ '^[가-힣]{1,6}$') not valid;
alter table public.consultation_requests add constraint consultation_phone_eleven_digits
  check (phone ~ '^[0-9]{11}$') not valid;
alter table public.consultation_requests drop constraint consultation_requests_phone_check;
comment on column public.consultation_requests.privacy_consent_snapshot is
  '접수 당시 서버에서 제공한 동의 고지 내용. 기존 접수에는 소급해서 동의를 기재하지 않음.';
