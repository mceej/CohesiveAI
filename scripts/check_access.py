#!/usr/bin/env python3
"""Re-verify every access path in ACCESS.md and rewrite its status table.

Read-only by design. Nothing here creates, restarts or modifies anything:
- the scraping service is probed with GET /jobs only, never POST
- Supabase is probed with `select 1` only, and only with --deep
- credential VALUES are never printed, only whether one was found

Usage:  python3 scripts/check_access.py [--deep] [--quiet]
        --deep   also test the Supabase connection (a production read)
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEEP = "--deep" in sys.argv
QUIET = "--quiet" in sys.argv
LEADGEN = "https://cohesive-lead-generation-hkdjgqbthtgfe6ah.eastus-01.azurewebsites.net"


def curl(url, method="GET", data=None, timeout=45):
    """Return (http_code, bytes_downloaded, first 200 chars of body)."""
    out = "/tmp/_access_probe.out"
    cmd = ["curl", "-s", "-m", str(timeout), "-o", out, "-w", "%{http_code} %{size_download}"]
    if method != "GET":
        cmd += ["-X", method]
    if data is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", data]
    cmd.append(url)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True).stdout.split()
        code, size = (r + ["000", "0"])[:2]
    except Exception:
        code, size = "000", "0"
    body = ""
    try:
        with open(out, errors="replace") as fh:
            body = fh.read(200)
    except Exception:
        pass
    return code, int(size or 0), body


def smartlead_key():
    """Assemble the public API key from the memory note. Returns None if absent."""
    note = os.path.join(ROOT, "memory", "reference_smartlead_public_api_key.md")
    try:
        txt = open(note).read()
    except FileNotFoundError:
        return None
    pre = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}_", txt)
    suf = re.search(r"Suffix as of [0-9-]+: `([A-Za-z0-9]+)`", txt)
    return pre.group(0) + suf.group(1) if pre and suf else None


def supabase_url():
    note = os.path.join(ROOT, "memory", "reference_interested_leads_billing_count.md")
    try:
        m = re.search(r"postgres(?:ql)?://[^`\s]+", open(note).read())
    except FileNotFoundError:
        return None
    return m.group(0) if m else None


# ---------- probes: each returns (name, status_symbol, detail) ----------

def p_smartlead():
    k = smartlead_key()
    if not k:
        return ("Smartlead public API", "❌", "no key found in memory note")
    code, _, _ = curl(f"https://server.smartlead.ai/api/v1/campaigns/3726071?api_key={k}")
    ok = code == "200"
    return ("Smartlead public API", "✅" if ok else "❌", f"HTTP {code}" + ("" if ok else " — key may have rotated"))


def p_smartdelivery():
    k = smartlead_key()
    if not k:
        return ("Smartlead smart-delivery", "❌", "no key")
    code, size, _ = curl(f"https://smartdelivery.smartlead.ai/api/v1/spam-test/report?api_key={k}",
                         method="POST", data="{}")
    return ("Smartlead smart-delivery", "✅" if code == "200" else "❌", f"HTTP {code}, {size}b")


def p_internal():
    code, _, _ = curl("https://server.smartlead.ai/api/email-campaigns/3726071")
    return ("Smartlead internal REST", "❌", f"HTTP {code} — needs browser JWT, not on this machine")


def p_hasura():
    code, _, _ = curl("https://fe-gql.smartlead.ai/v1/graphql", method="POST", data='{"query":"{__typename}"}')
    return ("Smartlead Hasura GraphQL", "❌", f"HTTP {code} — needs the same JWT")


def p_leadgen():
    code, size, _ = curl(f"{LEADGEN}/jobs", timeout=90)
    if code != "200":
        return ("Scraping service (/jobs)", "❌", f"HTTP {code}")
    try:
        rows = json.load(open("/tmp/_access_probe.out"))
    except Exception:
        rows = []
    rows = rows if isinstance(rows, list) else rows.get("data") or []
    byst = {}
    for r in rows:
        byst[r.get("status")] = byst.get(r.get("status"), 0) + 1
    noareas = sum(1 for r in rows if not r.get("whitelistedAreas"))
    detail = f"{len(rows)} jobs ({', '.join(f'{k} {v}' for k, v in sorted(byst.items()))})"
    if noareas:
        detail += f" · ⚠️ {noareas} with no whitelistedAreas"
    return ("Scraping service (/jobs)", "⚠️", detail + " · unauthenticated, writes not probed")


def p_blob():
    try:
        rows = json.load(open("/tmp/_leadgen_jobs.json"))
    except Exception:
        return ("Azure blob (lead files)", "?", "skipped — needs the /jobs response")
    keys = [r.get("azureBlobKey") for r in rows if r.get("azureBlobKey")]
    if not keys:
        return ("Azure blob (lead files)", "?", "no blob keys in /jobs")
    code, size, _ = curl("https://cohesive.blob.core.windows.net/leads/" + urllib.parse.quote(keys[0]))
    sym = "⚠️" if code == "200" else "❌"
    note = "world-readable, no credential" if code == "200" else "not reachable"
    return ("Azure blob (lead files)", sym, f"HTTP {code}, {size}b — {note}")


def p_supabase():
    url = supabase_url()
    if not url:
        return ("Supabase production DB", "❌", "no connection string in memory")
    if not DEEP:
        return ("Supabase production DB", "🔑", "credential present; not probed (use --deep)")
    psql = "/Applications/Postgres.app/Contents/Versions/latest/bin/psql"
    if not os.path.exists(psql):
        psql = "psql"
    env = dict(os.environ, PGCONNECT_TIMEOUT="20")
    try:
        r = subprocess.run([psql, url, "-tAc", "select 1"], capture_output=True, text=True, timeout=60, env=env)
        ok = r.returncode == 0 and "1" in r.stdout
        return ("Supabase production DB", "✅" if ok else "❌",
                "connects" if ok else "connection failed — password may have rotated")
    except Exception as e:
        return ("Supabase production DB", "❌", f"{type(e).__name__}")


def p_zapmail():
    code, _, _ = curl("https://api.zapmail.ai/api/v2/domains")
    return ("ZapMail", "❌", f"HTTP {code} — no ZAPMAIL_APP_TOKEN here")


def p_linear():
    key = os.environ.get("LINEAR_API_KEY")
    if not key:
        return ("Linear", "❌", "LINEAR_API_KEY not in env")
    out = "/tmp/_linear_probe.json"
    subprocess.run(["curl", "-s", "-m", "45", "-o", out, "-X", "POST", "https://api.linear.app/graphql",
                    "-H", f"Authorization: {key}", "-H", "Content-Type: application/json",
                    "-d", '{"query":"{viewer{name email}}"}'], capture_output=True, text=True)
    try:
        v = json.load(open(out))["data"]["viewer"]
        return ("Linear", "✅", f"authenticated as {v['name']} ({v['email']})")
    except Exception:
        return ("Linear", "❌", "no viewer returned — key may be invalid")


def p_github():
    try:
        r = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True, timeout=30)
        who = r.stdout.strip()
        if not who:
            return ("GitHub", "❌", "gh not authenticated")
        o = subprocess.run(["gh", "api", "repos/cohesive-app/cohesive-app", "--jq", ".full_name"],
                           capture_output=True, text=True, timeout=30)
        work = bool(o.stdout.strip())
        return ("GitHub", "✅" if work else "❌",
                f"{who}" + ("" if work else " — personal account, no cohesive-app access"))
    except Exception:
        return ("GitHub", "❌", "gh not installed")


def p_mcp():
    try:
        cfg = json.load(open(os.path.join(ROOT, ".mcp.json")))
        names = sorted((cfg.get("mcpServers") or {}).keys())
        return ("MCP servers (project)", "✅", ", ".join(names) or "none configured")
    except Exception:
        return ("MCP servers (project)", "❌", ".mcp.json unreadable")


PROBES = [p_smartlead, p_smartdelivery, p_internal, p_hasura, p_leadgen,
          p_supabase, p_zapmail, p_linear, p_github, p_mcp]


def main():
    # /jobs first so the blob probe can reuse its response
    code, _, _ = curl(f"{LEADGEN}/jobs", timeout=90)
    if code == "200":
        try:
            d = json.load(open("/tmp/_access_probe.out"))
            json.dump(d if isinstance(d, list) else d.get("data") or [], open("/tmp/_leadgen_jobs.json", "w"))
        except Exception:
            pass

    with ThreadPoolExecutor(4) as ex:
        results = list(ex.map(lambda f: f(), PROBES))
    results.append(p_blob())

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"**Last verified {stamp}** (`python3 scripts/check_access.py`"
             + ("" if DEEP else "; Supabase not probed — add `--deep`") + ")", "",
             "| System | | Detail |", "|---|---|---|"]
    for name, sym, detail in results:
        lines.append(f"| {name} | {sym} | {detail} |")
    table = "\n".join(lines)

    path = os.path.join(ROOT, "ACCESS.md")
    txt = open(path).read()
    new = re.sub(r"(?s)<!-- STATUS:BEGIN -->.*?<!-- STATUS:END -->",
                 "<!-- STATUS:BEGIN -->\n" + table + "\n<!-- STATUS:END -->", txt)
    open(path, "w").write(new)
    if not QUIET:
        print(table)
        print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
