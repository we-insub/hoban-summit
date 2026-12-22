create function public.limit_champions_consultation_retention()
returns trigger language plpgsql security invoker set search_path='' as $$
begin
 if new.privacy_consent=true and new.status in ('completed','cancelled') and new.status is distinct from old.status then
  new.retention_ends_at=least(new.retention_ends_at,now()+interval '90 days');
 end if;
 return new;
end $$;
revoke all on function public.limit_champions_consultation_retention() from public,anon,authenticated;
create trigger consultation_retention_on_status before update of status on public.consultation_requests
 for each row execute function public.limit_champions_consultation_retention();
select cron.schedule('champions-consent-retention', '0 * * * *',
 $job$delete from public.consultation_marketing_contacts where expires_at <= now() or withdrawn_at is not null;
 delete from public.consultation_requests where privacy_consent=true and retention_ends_at <= now();$job$);

