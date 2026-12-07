#!/usr/bin/env python3
"""把本仓库安装/更新到 Agent 的 skill 目录（默认 WorkBuddy，Windows 友好）。

用法:
    python install_windows.py                     # 默认装到 ~/.workbuddy/skills/
    python install_windows.py --dest <目录>        # 装到其它 Agent 的 skill 目录
    python install_windows.py --force             # 目标已存在也覆盖（会先备份）
"""

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

SKILL_NAME = "screen-demo-video"
EXCLUDE_DIRS = {
    ".git", "__pycache__", "01-素材", "02-配音", "03-字幕",
    "04-成片", "05-封面", "06-归档", ".screen-demo-video", ".venv", "venv",
}


def main():
    ap = argparse.ArgumentParser(description="安装 screen-demo-video skill")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的安装（先备份）")
    ap.add_argument("--dest", default=None,
                    help="目标目录；默认 ~/.workbuddy/skills/screen-demo-video")
    args = ap.parse_args()

    src = Path(__file__).resolve().parent
    if not (src / "SKILL.md").exists():
        print("✗ 当前目录找不到 SKILL.md，请在仓库根目录运行。")
        return 1

    if args.dest:
        dest = Path(args.dest).expanduser().resolve()
    else:
        dest = Path.home() / ".workbuddy" / "skills" / SKILL_NAME

    if dest.exists():
        if not args.force:
            print(f"⚠ 目标已存在：{dest}")
            print("  更新请加 --force（会先备份），或手动删除后重跑。")
            return 3
        backup = dest.with_name(f"{SKILL_NAME}.bak.{datetime.now():%Y%m%d%H%M%S}")
        shutil.move(str(dest), str(backup))
        print(f"已备份旧版本到：{backup}")

    dest.mkdir(parents=True, exist_ok=True)

    def ignore(_dir, names):
        return [n for n in names if n in EXCLUDE_DIRS]

    shutil.copytree(src, dest, dirs_exist_ok=True, ignore=ignore)

    print(f"✓ 已安装到：{dest}")
    print(f"  确认能看到 SKILL.md：{'是' if (dest / 'SKILL.md').exists() else '否'}")
    print("  下一步：重启你的 Agent，然后输入 /video-init")
    return 0


if __name__ == "__main__":
    sys.exit(main())
