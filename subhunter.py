#!/usr/bin/env python3
"""subhunter: passive + wordlist subdomain discovery for a domain you own or are authorized to test."""
import argparse
import concurrent.futures
import json
import socket
import sys

import requests

DEFAULT_WORDS = [
    "www", "mail", "ftp", "api", "dev", "staging", "test", "admin", "portal", "vpn",
    "app", "blog", "shop", "cdn", "static", "assets", "img", "media", "docs", "support",
    "git", "gitlab", "jenkins", "ci", "db", "database", "mysql", "redis", "smtp", "pop",
    "ns1", "ns2", "mx", "webmail", "autodiscover", "owa", "remote", "gateway", "proxy",
    "dashboard", "beta", "demo", "internal", "intranet", "secure", "login", "auth", "sso",
]


def resolve(host):
    try:
        return host, socket.gethostbyname(host)
    except socket.gaierror:
        return host, None


def from_crtsh(domain, timeout=15):
    found = set()
    try:
        r = requests.get("https://crt.sh/", params={"q": f"%.{domain}", "output": "json"},
                         timeout=timeout, headers={"User-Agent": "subhunter/1.0"})
        if r.ok:
            for entry in r.json():
                for name in entry.get("name_value", "").splitlines():
                    name = name.strip().lstrip("*.").lower()
                    if name.endswith(domain):
                        found.add(name)
    except (requests.RequestException, ValueError):
        pass
    return found


def main():
    ap = argparse.ArgumentParser(description="Discover subdomains (passive crt.sh + brute wordlist)")
    ap.add_argument("domain")
    ap.add_argument("-w", "--wordlist", help="Custom wordlist file")
    ap.add_argument("--no-passive", action="store_true", help="Skip crt.sh lookup")
    ap.add_argument("-t", "--threads", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    candidates = set()
    if not a.no_passive:
        print(f"[*] Querying crt.sh for {a.domain} ...", file=sys.stderr)
        candidates |= from_crtsh(a.domain)
    words = DEFAULT_WORDS
    if a.wordlist:
        with open(a.wordlist, encoding="utf-8", errors="ignore") as f:
            words = [w.strip() for w in f if w.strip()]
    candidates |= {f"{w}.{a.domain}" for w in words}

    print(f"[*] Resolving {len(candidates)} candidates ...", file=sys.stderr)
    live = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.threads) as ex:
        for host, ip in ex.map(resolve, sorted(candidates)):
            if ip:
                live[host] = ip

    if a.json:
        print(json.dumps(live, indent=2))
    else:
        print(f"\n  Found {len(live)} live subdomains for {a.domain}:\n")
        for host in sorted(live):
            print(f"   {host:45} {live[host]}")


if __name__ == "__main__":
    main()
