#!/usr/bin/env bash
# 把本仓库安装/更新到 Agent 的 skill 目录（默认 WorkBuddy）
# 用法:
#   ./install.sh                       # 装到 ~/.workbuddy/skills/
#   ./install.sh --dest <目录>         # 装到其它 Agent 的 skill 目录
#   ./install.sh --force               # 目标已存在也覆盖（会先备份）
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${HOME}/.workbuddy/skills/screen-demo-video"
FORCE=0

while [ $# -gt 0 ]; do
  case "$1" in
    --force) FORCE=1; shift ;;
    --dest) DEST="$2"; shift 2 ;;
    *) echo "未知参数: $1"; exit 2 ;;
  esac
done

if [ ! -f "$SRC/SKILL.md" ]; then
  echo "✗ 当前目录找不到 SKILL.md，请在仓库根目录运行本脚本。"
  exit 1
fi

if [ -e "$DEST" ]; then
  if [ "$FORCE" -eq 0 ]; then
    echo "⚠ 目标已存在：$DEST"
    echo "  这是更新操作吗？用 ./install.sh --force 覆盖（会先备份）。"
    echo "  或手动删除后重跑。"
    exit 3
  fi
  BACKUP="${DEST}.bak.$(date +%Y%m%d%H%M%S)"
  mv "$DEST" "$BACKUP"
  echo "已备份旧版本到：$BACKUP"
fi

mkdir -p "$(dirname "$DEST")"
mkdir -p "$DEST"
# 复制仓库内容（排除 git 与本地产物）
if command -v rsync >/dev/null 2>&1; then
  rsync -a --exclude '.git' --exclude '__pycache__' --exclude '01-素材' \
        --exclude '02-配音' --exclude '03-字幕' --exclude '04-成片' \
        --exclude '05-封面' --exclude '06-归档' --exclude '.screen-demo-video' \
        "$SRC"/ "$DEST"/
else
  cp -R "$SRC"/. "$DEST"/
  rm -rf "$DEST/.git" "$DEST/scripts/__pycache__"
fi

echo "✓ 已安装到：$DEST"
echo "  确认目录下能看到 SKILL.md：$([ -f "$DEST/SKILL.md" ] && echo 是 || echo 否)"
echo "  下一步：重启你的 Agent，然后输入 /video-init"
