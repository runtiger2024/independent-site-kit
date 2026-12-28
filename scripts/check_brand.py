#!/usr/bin/env python3
"""掃描專案裡有沒有殘留的品牌、真實數據與憑證。

禁字清單放在專案根目錄的 `.brand-deny.txt`（一行一個字串，這個檔不進 Git）。
另外固定檢查幾種一定不能出現的東西：金鑰樣式、真實連線字串、真 Email。

用法：
    python3 scripts/check_brand.py
    python3 scripts/check_brand.py --root some/other/dir

找到就列 檔案:行號:內容，並回傳非 0。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TEXT_SUFFIXES = {".md", ".html", ".js", ".ts", ".tsx", ".css", ".py", ".json", ".yml", ".yaml", ".txt"}
# 沒有副檔名但一定要掃的檔（授權、宣告、Dockerfile 這類最容易漏）
TEXT_NAMES = {"LICENSE", "NOTICE", "THIRD-PARTY-NOTICES", "Dockerfile", "Makefile"}
DENY_FILE = ".brand-deny.txt"

# 這些是「不管禁字清單怎麼寫」都不能出現的樣式。
BUILTIN_PATTERNS = [
    (re.compile(r"sk_live_[0-9A-Za-z]{6,}"), "疑似金流正式金鑰"),
    (re.compile(r"SG\.[0-9A-Za-z_\-]{10,}\."), "疑似 SendGrid API Key"),
    (re.compile(r"postgres(?:ql)?://[^/\s:@]+:[^/\s@]+@"), "含有帳密的資料庫連線字串"),
    (re.compile(r"ADMIN_EMAIL\s*=\s*[^y\s][^\s]*@"), "ADMIN_EMAIL 填了真 Email（應為 your@…）"),
    (re.compile(r"AKIA[0-9A-Z]{12,}"), "疑似 AWS Access Key"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}


def load_deny(root: Path) -> list[str]:
    path = root / DENY_FILE
    if not path.exists():
        return []
    words = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            words.append(line)
    return words


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.name == DENY_FILE:
            continue  # 禁字清單本身當然含禁字
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES:
            yield path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="要掃描的根目錄")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    deny = load_deny(root)
    if not deny:
        print(f"[提示] 沒找到 {DENY_FILE}，只檢查金鑰與連線字串等固定樣式。")
        print("       把品牌名、內部代號一行一個寫進該檔（不要提交到 Git）。")

    hits: list[str] = []
    for path in iter_files(root):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        rel = path.relative_to(root)
        for no, line in enumerate(lines, 1):
            for word in deny:
                if word and word in line:
                    hits.append(f"{rel}:{no}: 品牌/代號殘留「{word}」")
            for pattern, label in BUILTIN_PATTERNS:
                if pattern.search(line):
                    hits.append(f"{rel}:{no}: {label}")

    if hits:
        for h in hits:
            print("[hit] " + h)
        print(f"\n共 {len(hits)} 筆，發布前請清掉")
        return 1

    print(f"乾淨：掃了 {len(list(iter_files(root)))} 個檔案，沒有品牌殘留或憑證外洩")
    return 0


if __name__ == "__main__":
    sys.exit(main())
