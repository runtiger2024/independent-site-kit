#!/usr/bin/env python3
"""把 skills/ 的內容同步成給人用的兩份產物。

1. bot-prompt/完整版.md：總控台 + 五個模組 + 六份參考，合併成一個可直接貼給 AI 的檔案。
2. docs/start/lite.txt：精簡版副本，給網站上「一鍵複製」讀取。

用法：python3 scripts/build_views.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
BOT = ROOT / "bot-prompt"
DOCS_LITE = ROOT / "docs" / "start" / "lite.txt"

MAIN = SKILLS / "site-kit" / "SKILL.md"
REFERENCES = [
    "01-技術棧與骨架.md",
    "02-資料模型.md",
    "03-核心流程與頁面.md",
    "04-金流與發票.md",
    "05-部署與上線.md",
    "06-單租戶邊界與品牌清空.md",
]
MODULES = ["kit-open", "kit-member", "kit-shop", "kit-order", "kit-launch"]



def strip_frontmatter(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4 :].lstrip()
    return text


def build_full() -> Path:
    parts: list[str] = []
    parts.append("# 獨立站開站手冊（完整版）\n")
    parts.append(
        "> 用法：整份貼給支援長文的 AI，或當附件上傳，然後說「我要開一個賣東西的獨立站，帶我從第一步開始」。\n"
        "> 這份是把總控台、五個模組、六份參考合併而成；內容由 skills/ 生成，不要直接改這個檔案。\n"
    )
    parts.append("\n---\n")
    parts.append(strip_frontmatter(MAIN.read_text(encoding="utf-8")))

    for name in MODULES:
        path = SKILLS / name / "SKILL.md"
        parts.append("\n\n---\n\n")
        parts.append(strip_frontmatter(path.read_text(encoding="utf-8")))

    for name in REFERENCES:
        path = SKILLS / "site-kit" / "references" / name
        body = path.read_text(encoding="utf-8")
        # 參考文件的 H1 降一級，避免與模組標題同級混亂
        body = body.replace("\n# ", "\n## ", 1) if body.lstrip().startswith("# ") else body
        parts.append("\n\n---\n\n")
        parts.append(body)

    target = BOT / "完整版.md"
    target.write_text("".join(parts).rstrip() + "\n", encoding="utf-8")
    return target


def sync_lite() -> Path:
    lite = BOT / "精簡版.md"
    DOCS_LITE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(lite, DOCS_LITE)
    return DOCS_LITE


def main() -> None:
    full = build_full()
    lite_copy = sync_lite()
    for p in (full, lite_copy):
        print(f"寫入 {p.relative_to(ROOT)}  ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
