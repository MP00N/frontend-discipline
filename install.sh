#!/bin/sh
# 装技能。
#
#   sh install.sh [--full|--lite] [目标目录]      默认 --full，目标 $HOME/.claude/skills
#
#   --full   默认：skills/ 13 个自建 + vendors/ 40 个上游 = 53 个技能
#   --lite   只装 skills/：13 个自建技能，100 文件，零第三方依赖（受限环境用）
#
# 装完会自动重建技能索引（skill-router），这样 agent 才知道有哪些技能可用。
set -e

MODE=full
DEST=""
for arg in "$@"; do
  case "$arg" in
    --lite) MODE=lite ;;
    --full) MODE=full ;;
    -*) echo "未知参数: $arg" >&2; exit 2 ;;
    *) DEST=$arg ;;
  esac
done

if [ -z "$DEST" ]; then
  if [ -d "$HOME/.claude/skills" ] || [ -w "$HOME" ]; then
    DEST="$HOME/.claude/skills"
  else
    echo "请指定目标目录：sh install.sh --full <目录>" >&2
    exit 2
  fi
fi

HERE=$(cd "$(dirname "$0")" && pwd)
S=$HERE/skills
V=$HERE/vendors
say() { printf '  %s\n' "$1"; }

if [ -e "$DEST" ] && [ ! -d "$DEST" ]; then
  echo "目标不是目录：$DEST" >&2
  exit 2
fi
mkdir -p "$DEST" || exit 2

# 幂等拷贝：覆盖同名目录但不往里面再套一层（重复 install 不会变成 x/x/x）
copydir() {
  mkdir -p "$2"
  cp -a "$1"/. "$2"/
}

echo "▸ 自建技能（13 个）"
for d in "$S"/*/; do
  copydir "$d" "$DEST/$(basename "$d")"
done
say "prompt-enhancer coding-standard code-guardian workflow"
say "ui-polish ui-a11y-rules web-motion motion-quality ai-slop-zh"
say "git-love github-readme skill-router skill-guard"

if [ "$MODE" = full ]; then
  if [ ! -d "$V" ]; then
    echo "找不到 vendors/（$V）。用 git clone 拿完整仓库，或改用 --lite。" >&2
    exit 2
  fi
  echo "▸ 上游技能（40 个）"

  for name in scroll-world diagram-design video-shotcraft; do
    copydir "$V/$name" "$DEST/$name"
    say "$name"
  done

  for d in "$V"/jakub-skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; done
  say "jakub-skills → 8 个"
  for d in "$V"/emil-skills/skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; done
  say "emil-skills → 21 个"
  for d in "$V"/uizze/skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; done
  say "uizze → 5 个"
  copydir "$V"/taste-skill/skills/design-taste-frontend "$DEST/design-taste-frontend"
  copydir "$V"/make-interfaces-feel-better/skills/make-interfaces-feel-better "$DEST/make-interfaces-feel-better"
  copydir "$V"/impeccable/.agent/skills/impeccable "$DEST/impeccable"
  say "taste-skill / make-interfaces-feel-better / impeccable"
  say "vercel-web-interface-guidelines 是规则清单，没有 SKILL.md，不装：$V/vercel-web-interface-guidelines"
fi

if command -v python3 >/dev/null 2>&1 && [ -f "$DEST/skill-router/scripts/cost.py" ]; then
  echo "▸ 上下文成本（估算）"
  python3 "$DEST/skill-router/scripts/cost.py" --skills "$DEST" | tail -4
fi

if command -v python3 >/dev/null 2>&1 && [ -f "$DEST/skill-router/scripts/router.py" ]; then
  echo "▸ 重建技能索引"
  python3 "$DEST/skill-router/scripts/router.py" --skills "$DEST" --refresh | tail -2
else
  echo "▸ 跳过索引重建（没有 python3 或没装 skill-router）"
fi

echo "▸ 完成：$(ls "$DEST" | wc -l) 个目录在 $DEST"