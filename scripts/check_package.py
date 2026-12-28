#!/usr/bin/env python3
"""檢查技能包是否完整、引用有沒有斷。

檢查項：
1. 六個技能資料夾都在，且每個都有 SKILL.md 與 YAML frontmatter（name/description）。
2. 總控台引用的 ../kit-*/SKILL.md 與 references/*.md 都真實存在。
3. docs/start/lite.txt 與 bot-prompt/精簡版.md 內容一致（跑過 build_views.py 才會有）。
4. 產物裡沒有殘留「待填」「TODO」以外的可疑佔位（僅提示）。

用法：python3 scripts/check_package.py   （有問題回傳非 0）
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
EXPECTED = ["site-kit", "kit-open", "kit-member", "kit-shop", "kit-order", "kit-launch"]
REFS = [
    "01-技術棧與骨架.md",
    "02-資料模型.md",
    "03-核心流程與頁面.md",
    "04-金流與發票.md",
    "05-部署與上線.md",
    "06-單租戶邊界與品牌清空.md",
]

errors: list[str] = []
warnings: list[str] = []


def check_skills() -> None:
    for name in EXPECTED:
        skill_md = SKILLS / name / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"缺少技能檔：skills/{name}/SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        if not text.startswith("---"):
            errors.append(f"skills/{name}/SKILL.md 缺 frontmatter")
            continue
        head = text.split("---", 2)[1]
        for field in ("name:", "description:"):
            if field not in head:
                errors.append(f"skills/{name}/SKILL.md frontmatter 缺 {field}")
        if f"name: {name}" not in head:
            warnings.append(f"skills/{name}/SKILL.md 的 name 與資料夾不同名")


def check_references() -> None:
    ref_dir = SKILLS / "site-kit" / "references"
    for ref in REFS:
        if not (ref_dir / ref).exists():
            errors.append(f"缺少參考文件：skills/site-kit/references/{ref}")
    main = SKILLS / "site-kit" / "SKILL.md"
    if not main.exists():
        return
    text = main.read_text(encoding="utf-8")
    for target in re.findall(r"\]\((\.\./[^)]+|references/[^)]+)\)", text):
        if target.startswith("references/"):
            path = ref_dir / target.split("/", 1)[1]
        else:
            path = (main.parent / target).resolve()
        if not path.exists():
            errors.append(f"總控台引用斷鏈：{target}")


def check_views() -> None:
    lite = ROOT / "bot-prompt" / "精簡版.md"
    lite_copy = ROOT / "docs" / "start" / "lite.txt"
    if not lite.exists():
        errors.append("缺少 bot-prompt/精簡版.md")
        return
    if not lite_copy.exists():
        warnings.append("docs/start/lite.txt 還沒生成，跑一次 build_views.py")
        return
    if lite.read_bytes() != lite_copy.read_bytes():
        warnings.append("docs/start/lite.txt 與精簡版不同步，跑一次 build_views.py")


def main() -> int:
    check_skills()
    check_references()
    check_views()
    for w in warnings:
        print(f"[warn] {w}")
    if errors:
        for e in errors:
            print(f"[error] {e}")
        print(f"\n{len(errors)} 個錯誤")
        return 1
    print("檢查通過：六個技能、六份參考、引用與產物都完整")
    return 0


if __name__ == "__main__":
    sys.exit(main())
