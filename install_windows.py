#!/usr/bin/env python3
"""把本仓库安装/更新到 Agent 的 skill 目录（默认 WorkBuddy，Windows 友好）。

用法:
    python install_windows.py                     # 默认装到 ~/.workbuddy/skills/
    python install_windows.py --dest <目录>        # 装到其它 Agent 的 skill 目录
    python install_windows.py --force             # 目标已存在也覆盖（先整目录备份）
    python install_windows.py --sync              # 开发循环用：原地覆盖 + 清理已删文件，不留备份

开发循环：改源码 → git commit → python install_windows.py --sync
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
# 开发期产生、不该被同步过去的文件
EXCLUDE_PATTERNS = ("*.bak*", "*.pyc", ".DS_Store")


def is_excluded(name: str) -> bool:
    if name in EXCLUDE_DIRS:
        return True
    return any(Path(name).match(pat) for pat in EXCLUDE_PATTERNS)


def prune(dest: Path, src: Path) -> int:
    """删掉目标里源码已不存在的文件，返回删除数量。"""
    removed = 0
    for path in sorted(dest.rglob("*"), reverse=True):
        rel = path.relative_to(dest)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.is_dir():
            if not path.iterdir():
                path.rmdir()
            continue
        if is_excluded(path.name):
            continue
        if not (src / rel).exists():
            path.unlink()
            removed += 1
    return removed


def main():
    ap = argparse.ArgumentParser(description="安装 screen-demo-video skill")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的安装（先备份）")
    ap.add_argument("--sync", action="store_true",
                    help="原地覆盖并删除目标中源码已不存在的文件（开发循环用）")
    ap.add_argument("--dest", default=None,
                    help="目标目录；默认 ~/.workbuddy/skills/screen-demo-video")
    ap.add_argument("--commands-dest", default=None,
                    help="斜杠命令目录；默认 ~/.codebuddy/commands（/ 下拉里能补全）")
    args = ap.parse_args()

    src = Path(__file__).resolve().parent
    if not (src / "SKILL.md").exists():
        print("✗ 当前目录找不到 SKILL.md，请在仓库根目录运行。")
        return 1

    if args.dest:
        dest = Path(args.dest).expanduser().resolve()
    else:
        dest = Path.home() / ".workbuddy" / "skills" / SKILL_NAME

    if dest.exists() and args.sync:
        removed = prune(dest, src)
        print(f"已清理 {removed} 个源码中不存在的文件")
    elif dest.exists():
        if not args.force:
            print(f"⚠ 目标已存在：{dest}")
            print("  更新请加 --sync（原地覆盖）或 --force（先备份），或手动删除后重跑。")
            return 3
        # 备份必须放技能目录外，否则 .bak 目录会被 Agent 当成第二个技能扫描（重名）
        backup_root = dest.parent.parent / "skill-backups"
        backup_root.mkdir(parents=True, exist_ok=True)
        backup = backup_root / f"{SKILL_NAME}.bak.{datetime.now():%Y%m%d%H%M%S}"
        shutil.move(str(dest), str(backup))
        print(f"已备份旧版本到：{backup}（技能目录外，不会被当成技能）")

    dest.mkdir(parents=True, exist_ok=True)

    def ignore(_dir, names):
        return [n for n in names if is_excluded(n)]

    shutil.copytree(src, dest, dirs_exist_ok=True, ignore=ignore)

    # 斜杠命令装到用户级命令目录，否则 / 下拉里看不到 /video-*（skill 内部命令不会自动注册）
    cmd_src = src / "commands"
    cmd_dest = Path(args.commands_dest).expanduser().resolve() if args.commands_dest \
        else Path.home() / ".codebuddy" / "commands"
    installed_cmds = []
    if cmd_src.is_dir():
        cmd_dest.mkdir(parents=True, exist_ok=True)
        for f in sorted(cmd_src.glob("*.md")):
            shutil.copy2(f, cmd_dest / f.name)
            installed_cmds.append(f"/{f.stem}")

    print(f"✓ 已安装到：{dest}")
    print(f"  确认能看到 SKILL.md：{'是' if (dest / 'SKILL.md').exists() else '否'}")
    if installed_cmds:
        print(f"✓ 斜杠命令已装到：{cmd_dest}")
        print(f"  {', '.join(installed_cmds)}")
        print("  （输入 / 应该能补全；若没有，重启 Agent 或重开任务）")
    print("  下一步：输入 /video-init")
    return 0


if __name__ == "__main__":
    sys.exit(main())
