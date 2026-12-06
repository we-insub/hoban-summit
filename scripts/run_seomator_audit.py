#!/usr/bin/env python3
"""Run tuned SEOmator technical/a11y/CWV audits on built dist/hoban bundles or live URLs."""
import argparse
import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL_CLI = ROOT / 'seo-audit-skill' / 'dist' / 'cli.js'
CONFIG_PATH = ROOT / 'seomator.toml'


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ReuseServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def resolve_cli_cmd():
    if LOCAL_CLI.exists():
        return ['node', str(LOCAL_CLI)]
    global_bin = shutil.which('seomator')
    if global_bin:
        return [global_bin]
    raise SystemExit('SEOmator CLI not found. Build seo-audit-skill or install @seomator/seo-audit.')


def start_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    srv = ReuseServer(('127.0.0.1', 0), handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, port


def run_audit(target_url: str, staging: bool, cwv: bool, mobile: bool, crawl: bool, fail_under: int):
    cmd = resolve_cli_cmd() + [
        'audit',
        target_url,
        '--config', str(CONFIG_PATH),
        '--no-save',
        '--fail-under', str(fail_under),
        '--format', 'json',
    ]
    if crawl:
        cmd.extend(['--crawl', '-m', '20', '--concurrency', '5'])
    if staging:
        cmd.append('--staging')
    if cwv:
        cmd.append('--cwv')
    if mobile:
        cmd.append('--mobile')
    env = os.environ.copy()
    env['SEOMATOR_NO_UPDATE_CHECK'] = '1'
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=str(ROOT))
    if proc.returncode == 2:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        raise SystemExit(2)
    return json.loads(proc.stdout), proc.returncode


def print_report(label: str, data: dict, ignore_local_http: bool):
    local_env_rules = {
        'core-canonical-http-mismatch',
        'crawl-schema-noindex-conflict',
        'crawl-isolated-url',
        'crawl-sitemap-domain',
        'links-localhost',
        'security-https',
        'security-https-redirect',
        'security-ssl-expiry',
        'security-ssl-protocol',
        'security-x-content-type-options',
        'security-x-frame-options',
        'security-coop',
        'security-csp',
        'security-hsts',
        'security-info-disclosure',
        'security-permissions-policy',
        'security-referrer-policy',
        'security-sri',
        'technical-404-page',
        'perf-brotli',
        'perf-text-compression',
        'perf-http2',
        'perf-asset-cache-policy',
        'perf-asset-compression',
        'perf-minify-css',
        'perf-minify-js',
        'url-http-https-duplicate',
    }
    fails = {}
    warns = {}
    for cat in data.get('categoryResults', []):
        for r in cat.get('results', []):
            rid = r['ruleId']
            if ignore_local_http and rid in local_env_rules:
                continue
            if r['status'] == 'fail':
                fails.setdefault(f"{cat['categoryId']}/{rid}", []).append(r['message'])
            elif r['status'] == 'warn':
                warns.setdefault(f"{cat['categoryId']}/{rid}", []).append(r['message'])

    print(f"[{label}] overallScore={data.get('overallScore')} | actionableFails={len(fails)} | actionableWarns={len(warns)}")
    for k, msgs in sorted(fails.items()):
        print(f"  [FAIL] {k} ({len(msgs)}): {msgs[0]}")
    for k, msgs in sorted(warns.items()):
        print(f"  [WARN] {k} ({len(msgs)}): {msgs[0]}")
    return len(fails)


def main():
    parser = argparse.ArgumentParser(description='Run tuned SEOmator audit on dist/hoban or a live URL.')
    parser.add_argument('--version', choices=[f'{n:02d}' for n in range(1, 11)], help='Audit specific version 01-10 in dist/hoban/')
    parser.add_argument('--all', action='store_true', help='Audit all 01-10 versions in dist/hoban/')
    parser.add_argument('--url', help='Audit a live HTTPS URL (without --staging)')
    parser.add_argument('--cwv', action='store_true', help='Include browser render / CWV / axe-core checks on homepage')
    parser.add_argument('--mobile', action='store_true', help='Include mobile parity checks (with --cwv)')
    parser.add_argument('--fail-under', type=int, default=85)
    args = parser.parse_args()

    if args.url:
        data, rc = run_audit(args.url, staging=False, cwv=args.cwv, mobile=args.mobile, crawl=True, fail_under=args.fail_under)
        actionable_fails = print_report(args.url, data, ignore_local_http=False)
        raise SystemExit(1 if (rc != 0 or actionable_fails > 0) else 0)

    versions = [f'{n:02d}' for n in range(1, 11)] if args.all else [args.version or '01']
    total_actionable_fails = 0
    for ident in versions:
        bundle = ROOT / 'dist' / 'hoban' / ident
        if not bundle.exists():
            raise SystemExit(f'{bundle} does not exist. Run python3 scripts/build_concepts.py first.')
        srv, port = start_server(bundle)
        try:
            data, _ = run_audit(f'http://127.0.0.1:{port}/', staging=True, cwv=False, mobile=False, crawl=True, fail_under=args.fail_under)
            total_actionable_fails += print_report(f'dist/hoban/{ident}', data, ignore_local_http=True)
            if args.cwv:
                cwv_data, _ = run_audit(f'http://127.0.0.1:{port}/', staging=True, cwv=True, mobile=args.mobile, crawl=False, fail_under=args.fail_under)
                total_actionable_fails += print_report(f'dist/hoban/{ident} (cwv)', cwv_data, ignore_local_http=True)
        finally:
            srv.shutdown()

    if total_actionable_fails > 0:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
