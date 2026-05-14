#!/usr/bin/env python3
"""botasaurus-cli — Web scraping from the command line using Botasaurus."""

import argparse
import json
import sys
import os
import shutil
import subprocess
import tempfile


def find_python():
    for ver in ["python3.10", "python3.11", "python3.12", "python3"]:
        if shutil.which(ver):
            r = subprocess.run([ver, "-c", "import ctypes; from botasaurus.request import request; print('ok')"],
                               capture_output=True, text=True, timeout=30)
            if r.returncode == 0:
                return ver
    return sys.executable


PYTHON = find_python()


def run_botasaurus(script):
    tmp = tempfile.mktemp(suffix=".py")
    with open(tmp, "w") as f:
        f.write("import sys\n")
        # Suppress botasaurus status messages by redirecting stderr
        f.write("import io\n")
        f.write("_old_stderr = sys.stderr\n")
        f.write("sys.stderr = io.StringIO()\n")
        f.write(script)
        f.write("\nsys.stderr = _old_stderr\n")
    try:
        result = subprocess.run([PYTHON, tmp], capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "unknown error")
        out = result.stdout.strip()
        # Extract last JSON line (botasaurus prints status before JSON)
        for line in reversed(out.split("\n")):
            line = line.strip()
            if line.startswith("{"):
                return json.loads(line)
        raise RuntimeError(f"no JSON found in output: {out[:200]}")
    finally:
        os.unlink(tmp)


def cmd_scrape(args):
    script = f"""
from botasaurus.request import request, Request
from botasaurus.soupify import soupify
import json

@request
def scrape(req: Request, data):
    resp = req.get({json.dumps(args.url)})
    soup = soupify(resp)
    title = soup.find('title').get_text(strip=True) if soup and soup.find('title') else ''
    return {{'status': resp.status_code, 'length': len(resp.text), 'title': title, 'url': {json.dumps(args.url)}}}

result = scrape({json.dumps(args.url)})
print(json.dumps(result))
"""
    try:
        data = run_botasaurus(script)
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            print(f"  URL:     {data['url']}")
            print(f"  Status:  {data['status']}")
            print(f"  Title:   {data['title']}")
            print(f"  Size:    {data['length']} bytes")
    except Exception as e:
        if args.json:
            print(json.dumps({"ok": False, "error": str(e)}))
        else:
            print(f"error: {e}", file=sys.stderr)
            sys.exit(1)


def cmd_check(args):
    script = f"""
from botasaurus.request import request, Request
import json

@request
def check(req: Request, data):
    resp = req.get({json.dumps(args.url)})
    return {{'status': resp.status_code, 'ok': resp.status_code < 400, 'url': {json.dumps(args.url)}}}

result = check({json.dumps(args.url)})
print(json.dumps(result))
"""
    try:
        data = run_botasaurus(script)
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            print(f"  URL:    {data['url']}")
            print(f"  Status: {data['status']}")
            print(f"  OK:     {'yes' if data['ok'] else 'no'}")
    except Exception as e:
        if args.json:
            print(json.dumps({"ok": False, "error": str(e)}))
        else:
            print(f"error: {e}", file=sys.stderr)
            sys.exit(1)


def cmd_info(args):
    info = {
        "engine": "botasaurus",
        "python": PYTHON,
        "version": "unknown",
        "features": ["request", "browser", "soupify", "parallel", "caching"],
    }
    try:
        r = subprocess.run([PYTHON, "-c", "import botasaurus; print(getattr(botasaurus, '__version__', 'unknown'))"],
                           capture_output=True, text=True, timeout=15)
        info["version"] = r.stdout.strip()
    except:
        pass
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        for k, v in info.items():
            print(f"  {k}: {v}")


def main():
    p = argparse.ArgumentParser(prog="botasaurus-cli", description="Web scraping from the command line")
    p.add_argument("--json", action="store_true", help="JSON output")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("scrape", help="Scrape a URL")
    sp.add_argument("url", help="URL to scrape")
    sp.add_argument("--json", action="store_true", dest="json", help="JSON output")
    sp.set_defaults(func=cmd_scrape)

    sp = sub.add_parser("check", help="Check if URL is accessible")
    sp.add_argument("url", help="URL to check")
    sp.add_argument("--json", action="store_true", dest="json", help="JSON output")
    sp.set_defaults(func=cmd_check)

    sp = sub.add_parser("info", help="Show engine info")
    sp.add_argument("--json", action="store_true", dest="json", help="JSON output")
    sp.set_defaults(func=cmd_info)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
