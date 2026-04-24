#!/usr/bin/env python3
"""
Reverse IP Lookup - RapidDNS API
Usage: python3 murrez.py domainlist.txt
"""

import os
import requests
import sys
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

API_KEY = ""
BASE_URL = "https://rapiddns.io/api/search"
DEBUG = "--debug" in sys.argv or "-d" in sys.argv

# ANSI colors
R = "\033[91m"      # Red
G = "\033[92m"      # Green
Y = "\033[93m"      # Yellow
B = "\033[94m"      # Blue
M = "\033[95m"      # Magenta
C = "\033[96m"      # Cyan
W = "\033[97m"      # White
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"
BLINK = "\033[5m"
UNDERLINE = "\033[4m"
BG_BLACK = "\033[40m"


def c(txt, color=""):
    return f"{color}{txt}{RESET}" if sys.stdout.isatty() else txt


def banner():
    return f"""
{R}{R}
{R}{M}{BOLD}                                                                          {R}{R}
{R}{M}{BOLD}   ███╗   ███╗██╗   ██╗██████╗ ██████╗ ███████╗███████╗              {R}{R}
{R}{M}{BOLD}   ████╗ ████║██║   ██║██╔══██╗██╔══██╗██╔════╝╚══███╔╝   {C}Reverse IP{R}{R}
{R}{M}{BOLD}   ██╔████╔██║██║   ██║██████╔╝██████╔╝█████╗    ███╔╝     {Y}v2.0 Pro{R}{R}
{R}{M}{BOLD}   ██║╚██╔╝██║██║   ██║██╔══██╗██╔══██╗██╔══╝   ███╔╝              {R}{R}
{R}{M}{BOLD}   ██║ ╚═╝ ██║╚██████╔╝██║  ██║██║  ██║███████╗███████╗              {R}{R}
{R}{M}{BOLD}   ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝              {R}{R}
{R}                                                                          {R}{R}
{R}  {C}[{Y} Fast {C}|{G} Secure {C}|{B} API {C}|{M} Precise {C}]                              {R}{R}
{R}{RESET}
"""


def resolve_to_ip(domain):
    domain = domain.strip().lower()
    if not domain:
        return None
    parts = domain.replace(":", ".").split(".")
    if len(parts) == 4 and all(p.isdigit() for p in parts):
        return domain
    try:
        return socket.gethostbyname(domain)
    except Exception as e:
        if DEBUG:
            print(c(f"  [DEBUG] DNS fail {domain}: {e}", R))
        return None


def reverse_ip(ip_or_domain):
    ip = resolve_to_ip(ip_or_domain)
    if not ip:
        return []
    domains = set()
    page = 1
    pagesize = 500
    headers = {"X-API-KEY": API_KEY, "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    session = requests.Session()
    session.headers.update(headers)
    while True:
        try:
            url = f"{BASE_URL}/{ip}?page={page}&pagesize={pagesize}&search_type=ip"
            r = session.get(url, timeout=10)
            if DEBUG and page == 1:
                print(c(f"  [DEBUG] {ip} -> HTTP {r.status_code}, body: {r.text[:500]}", DIM))
            if r.status_code != 200:
                if DEBUG:
                    print(c(f"  [DEBUG] HTTP {r.status_code} for {ip}", R))
                break
            data = r.json()
            status = data.get("status")
            if status not in (200, "ok"):
                if DEBUG:
                    print(c(f"  [DEBUG] API status={status}, msg={data.get('msg','')}", R))
                break
            inner = data.get("message") or data.get("data") or {}
            if isinstance(inner, dict):
                records = inner.get("data", []) or inner.get("records", [])
            elif isinstance(inner, list):
                records = inner
            else:
                records = []
            if DEBUG and page == 1 and not records and r.status_code == 200:
                print(c(f"  [DEBUG] Empty records. Response keys: {list(data.keys())}", R))
            if not records:
                break
            for rec in records:
                d = (rec.get("subdomain") or rec.get("domain") or rec.get("name") or "").strip().lower()
                if d and "." in d and len(d) > 3:
                    if d.startswith("www."):
                        d = d[4:]
                    domains.add(d)
            if len(records) < pagesize:
                break
            page += 1
            if page > 100:
                break
        except Exception as e:
            if DEBUG:
                print(c(f"  [DEBUG] Exception: {e}", R))
            break
    return list(domains)


def domain_count_color(n):
    if n == 0:
        return R
    if n < 5:
        return Y
    if n < 50:
        return G
    return C


def main():
    if sys.platform == "win32":
        os.system("")  # Enable Windows ANSI
    socket.setdefaulttimeout(10)
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(banner())
        print(c("  ", M) + c("┌", C) + c("─" * 50, C) + c("┐", C))
        print(c("  │ ", C) + c("Usage:", BOLD) + c(" python murrez.py ", Y) + c("domainlist.txt        ", G) +
              c(" ", DIM) + c("  │", C))
        print(c("  ", M) + c("└", C) + c("─" * 50, C) + c("┘", C))
        print(c("\n  Example: ", DIM) + c("python murrez.py domains_cleaned.txt\n", Y))
        sys.exit(1)
    input_file = args[0]
    if not os.path.exists(input_file):
        print(c(f"\n  ✗ ", R) + c("ERROR: ", BOLD) + c(f"File not found → {input_file}\n", R))
        sys.exit(1)
    with open(input_file, "r", encoding="utf-8") as f:
        items = [l.strip() for l in f if l.strip()]
    if not items:
        print(c("\n  ✗ ", R) + c("ERROR: ", BOLD) + c("File is empty!\n", R))
        sys.exit(1)
    output_file = f"reverse_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    total_found = 0
    seen = set()
    print(banner())
    print(c("  ", R) + c("╭", M) + c("─" * 66, M) + c("╮", M))
    print(c("  │ ", M) + c("🎯", Y) + c(f" TARGET: ", C) + c(f"{len(items)}", BOLD) + c(" domains  ", W) +
          c("│  ", M) + c("💾", G) + c(f" OUTPUT: ", C) + c(f"{output_file}", Y) + c("  │", M))
    print(c("  ", R) + c("╰", M) + c("─" * 66, M) + c("╯", M))
    print(c("\n  ", DIM) + c("━" * 70, DIM))
    print(c("  ", C) + c("  #", B) + c("  DOMAIN", B) + c(" " * 32, "") + c("FOUND", B) + c("  ", "") +
          c("PROGRESS", B) + c("\n  ", "") + c("━" * 70, DIM) + c("\n", DIM))
    start = datetime.now()
    with ThreadPoolExecutor(max_workers=30) as ex:
        futures = {ex.submit(reverse_ip, item): item for item in items}
        with open(output_file, "a", encoding="utf-8") as out:
            for i, future in enumerate(as_completed(futures), 1):
                item = futures[future]
                try:
                    domains = future.result()
                    for d in domains:
                        if d not in seen:
                            seen.add(d)
                            total_found += 1
                            out.write(d + "\n")
                    cnt = len(domains)
                    col = domain_count_color(cnt)
                    filled = min(cnt, 20)
                    bar_char = "█" if cnt else "░"
                    bar = c(bar_char * filled, col if cnt else DIM) + c("░" * (20 - filled), DIM)
                    arrow = c(" ➜ ", M) if cnt else c(" ✗ ", R)
                    icon = c("✓", G) if cnt else c("○", DIM)
                    print(c(f"  {icon} ", "") + c(f"[{i:>3}/{len(items)}]", B) + c(" │ ", DIM) +
                          c(f"{item[:34]:<34}", W) + arrow + c(f"{cnt:>5}", col) + c(" domain" + ("s" if cnt != 1 else "") + " ", col) +
                          c("┃", M) + bar + c("┃", M))
                except Exception as e:
                    print(c(f"  ✗ ", R) + c(f"[{i:>3}/{len(items)}]", B) + c(" │ ", DIM) +
                          c(f"{item[:34]:<34}", W) + c(" ➜ ", R) + c(f"Error: {e}", R))
    elapsed = (datetime.now() - start).total_seconds()
    speed = total_found / elapsed if elapsed > 0 else 0
    print()
    print(c("  ", G) + c("╔", G) + c("═" * 68, G) + c("╗", G))
    print(c("  ║", G) + c(" " * 68, "") + c("║", G))
    print(c("  ║  ", G) + c("🎉 COMPLETED! ", BOLD) + c("━" * 54, DIM) + c("  ║", G))
    total_str = f"{total_found:,}".replace(",", ".")
    print(c("  ║  ", G) + c("✦ ", M) + c(total_str, BOLD) + c(" unique domains found", G) + c("  ║", G))
    speed_str = f"⚡ {speed:.1f} domains/s"
    print(c("  ║  ", G) + c("✦ ", M) + c(f"⏱  {elapsed:.1f}s", Y) + c("  │  ", DIM) +
          c(speed_str, C) + c(" " * (52 - len(speed_str)) + "║", G))
    pad = max(0, 55 - len(output_file))
    print(c("  ║  ", G) + c("✦ ", M) + c(f"💾 {output_file}", C) + c(" " * pad + "║", G))
    print(c("  ║", G) + c(" " * 68, "") + c("║", G))
    print(c("  ", G) + c("╚", G) + c("═" * 68, G) + c("╝", G))
    print(c("\n  ", M) + c("━" * 35, M) + c(" MURREZ ", BOLD) + c("━" * 35, M) + c("\n", RESET))


if __name__ == "__main__":
    main()
