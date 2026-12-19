#!/bin/sh
# 装技能。
#
#   sh install.sh [--lite|--full] [目标目录]      不传时默认 --lite（受限环境用）；能跑命令的 agent 用 --full；目标 /skills
#
#   --lite   只装 skills/：13 个自建技能，98 文件，零第三方依赖
#   --full   再装 vendors/：10 个上游仓库，40 个技能（各仓库布局不同，逐个映射）
#
# 装完会自动重建技能索引（skill-router），这样 agent 才知道有哪些技能可用。
set -e

MODE=lite
DEST=/skills
for arg in "$@"; do
  case "$arg" in
    --lite) MODE=lite ;;
    --full) MODE=full ;;
    -*) echo "未知参数: $arg" >&2; exit 2 ;;
    *) DEST=$arg ;;
  esac
done

HERE=$(cd "$(dirname "$0")" && pwd)
S=$HERE/skills
V=$HERE/vendors
say() { printf '  %s\n' "$1"; }

mkdir -p "$DEST"

echo "▸ 自建技能（13 个）"
for d in "$S"/*/; do cp -r "$d" "$DEST/"; done
say "prompt-enhancer coding-standard code-guardian dual-draft"
say "ui-polish ui-a11y-rules web-motion motion-quality ai-slop-zh"
say "git-love github-readme skill-router skill-guard"

if [ "$MODE" = full ]; then
  echo "▸ 上游技能（49 个）"

  for name in scroll-world diagram-design video-shotcraft; do
    cp -r "$V/$name" "$DEST/$name"
    say "$name"
  done

  for d in "$V"/jakub-skills/*/; do cp -r "$d" "$DEST/"; done
  say "jakub-skills → 17 个"
  cp -r "$V"/emil-skills/skills/* "$DEST/"
  say "emil-skills → 21 个"
  cp -r "$V"/uizze/skills/* "$DEST/"
  say "uizze → 5 个"
  cp -r "$V"/taste-skill/skills/design-taste-frontend "$DEST/design-taste-frontend"
  cp -r "$V"/make-interfaces-feel-better/skills/make-interfaces-feel-better "$DEST/make-interfaces-feel-better"
  cp -r "$V"/impeccable/.agent/skills/impeccable "$DEST/impeccable"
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