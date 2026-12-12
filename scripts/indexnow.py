#!/usr/bin/env python3
"""公開・更新したページを IndexNow（Bing など）に通知する。無料・登録不要。
GitHub Actions のデプロイ後に実行する（.github/workflows/pages.yml）。
  python3 scripts/indexnow.py BEFORE_SHA AFTER_SHA   # サイトの中身が変わったら、サイトマップの全URLを通知（小さなサイトなので全件）
  python3 scripts/indexnow.py --dry-run ...         # 送らずに表示だけ
キーはリポジトリ直下の <32桁の16進>.txt（サイトの /jimu-toolbox/<key>.txt で公開される）。
"""
import glob, json, os, re, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://matsujp.github.io/jimu-toolbox/"
HOST = "matsujp.github.io"
SKIP = ("ops/", "scripts/", ".github/", "README.md", ".gitignore")


def key():
    for p in glob.glob(os.path.join(ROOT, "*.txt")):
        name = os.path.basename(p)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}", name):
            return name
    sys.exit("IndexNow key file not found")


def sitemap_urls():
    for _ in range(6):  # デプロイ直後は反映が遅れることがある
        try:
            with urllib.request.urlopen(SITE + "sitemap.xml", timeout=20) as r:
                return sorted(set(re.findall(r"<loc>([^<]+)</loc>", r.read().decode())))
        except Exception as e:
            print("sitemap retry:", e)
            time.sleep(20)
    return []


def main():
    a = [x for x in sys.argv[1:] if x != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(a) >= 2 and not re.fullmatch(r"0+", a[0]):
        out = subprocess.run(["git", "diff", "--name-only", a[0], a[1]], cwd=ROOT, capture_output=True, text=True).stdout.split()
        changed = [p for p in out if not p.startswith(SKIP) and not re.fullmatch(r"[0-9a-f]{32}\.txt", p)]
    else:
        changed = ["(manual)"]
    print("changed:", changed)
    if not changed:
        return
    urls = sitemap_urls()
    print("urls:", urls)
    if not urls or dry:
        return
    k = key()
    body = json.dumps({"host": HOST, "key": k, "keyLocation": f"{SITE}{k}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("IndexNow:", r.status)
    except Exception as e:
        print("IndexNow error:", e)


if __name__ == "__main__":
    main()
