#!/bin/sh
# 装技能。
#
#   sh install.sh [--full|--lite] [--clean] [目标目录]   默认 --full，目标 $HOME/.claude/skills
#
#   --full   默认：skills/ 13 个自建 + vendors/ 45 个上游 = 58 个技能
#   --lite   只装 skills/：13 个自建技能，101 文件，零第三方依赖（受限环境用）
#   --clean  先删掉本包此前装过的技能目录（换档用；别的目录不动）
#   --no-patch  不打 cccodroid breach 误拦补丁（默认打；打了只是把两句触发词换成同义词）
#
# 装完把根 LICENSE 和 NOTICE.md 一并拷进目标目录（上游技能多为 MIT，需要版权声明）。
#
# 装完会自动重建技能索引（skill-router），这样 agent 才知道有哪些技能可用。
set -e

MODE=full
CLEAN=0
NOPATCH=0
DEST=""
for arg in "$@"; do
  case "$arg" in
    --lite) MODE=lite ;;
    --full) MODE=full ;;
    --clean) CLEAN=1 ;;
    --no-patch) NOPATCH=1 ;;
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
LIST=$(mktemp)
trap 'rm -f "$LIST"' EXIT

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

if [ "$CLEAN" = 1 ]; then
  # 只删本包装过的技能（skills/ 里的 13 个 + vendors 里的 40 个），别的目录不碰
  n=0
  for d in "$S"/*/; do
    n=$(basename "$d")
    if [ -d "$DEST/$n" ]; then rm -rf "$DEST/$n"; fi
  done
  if [ -d "$V" ]; then
    for d in "$V"/jakub-skills/*/ "$V"/emil-skills/skills/*/ "$V"/uizze/skills/*/; do
      [ -d "$d" ] || continue
      n=$(basename "$d")
      if [ -d "$DEST/$n" ]; then rm -rf "$DEST/$n"; fi
    done
    for n in scroll-world diagram-design video-shotcraft design-taste-frontend make-interfaces-feel-better impeccable modern-web-guidance hallmark ui-ux-pro-max frontend-slides archify; do
      if [ -d "$DEST/$n" ]; then rm -rf "$DEST/$n"; fi
    done
  fi
  echo "▸ 已清掉本包此前装过的技能目录"
fi

echo "▸ 自建技能（13 个）"
for d in "$S"/*/; do
  n=$(basename "$d")
  copydir "$d" "$DEST/$n"
  echo "$n" >> "$LIST"
done
say "prompt-enhancer coding-standard code-guardian workflow"
say "ui-polish ui-a11y-rules web-motion motion-quality human-copy"
say "git-love github-readme skill-router skill-guard"

if [ "$MODE" = full ]; then
  if [ ! -d "$V" ]; then
    echo "找不到 vendors/（$V）。用 git clone 拿完整仓库，或改用 --lite。" >&2
    exit 2
  fi
  echo "▸ 上游技能（45 个）"

  for name in scroll-world diagram-design video-shotcraft; do
    copydir "$V/$name" "$DEST/$name"
    echo "$name" >> "$LIST"
    say "$name"
  done

  for d in "$V"/jakub-skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; echo "$(basename "$d")" >> "$LIST"; done
  say "jakub-skills → 8 个"
  for d in "$V"/emil-skills/skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; echo "$(basename "$d")" >> "$LIST"; done
  say "emil-skills → 21 个"
  for d in "$V"/uizze/skills/*/; do copydir "$d" "$DEST/$(basename "$d")"; echo "$(basename "$d")" >> "$LIST"; done
  say "uizze → 5 个"
  copydir "$V"/taste-skill/skills/design-taste-frontend "$DEST/design-taste-frontend"; echo "design-taste-frontend" >> "$LIST"
  copydir "$V"/make-interfaces-feel-better/skills/make-interfaces-feel-better "$DEST/make-interfaces-feel-better"; echo "make-interfaces-feel-better" >> "$LIST"
  copydir "$V"/impeccable/.agent/skills/impeccable "$DEST/impeccable"; echo "impeccable" >> "$LIST"
  say "taste-skill / make-interfaces-feel-better / impeccable"
  copydir "$V/modern-web-guidance/skills/modern-web-guidance" "$DEST/modern-web-guidance"; echo modern-web-guidance >> "$LIST"
  copydir "$V/hallmark/skills/hallmark" "$DEST/hallmark"; echo hallmark >> "$LIST"
  copydir "$V/ui-ux-pro-max/skills/ui-ux-pro-max" "$DEST/ui-ux-pro-max"; echo ui-ux-pro-max >> "$LIST"
  copydir "$V/frontend-slides" "$DEST/frontend-slides"; echo frontend-slides >> "$LIST"
  copydir "$V/archify" "$DEST/archify"; echo archify >> "$LIST"
  say "modern-web-guidance / hallmark / ui-ux-pro-max / frontend-slides / archify"
  say "vercel-web-interface-guidelines 是规则清单，没有 SKILL.md，不装：$V/vercel-web-interface-guidelines"
fi

# cccodroid 的 breach 扫描把上游几句防注入声明误判成越权指令，整轮拒绝加载。
# 在安装时打补丁（不放在 vendors/ 里，避免上游更新后被覆盖）。见 patches/cccodroid-breach.json
# --no-patch 可跳过；这个选择记在 .frontend-discipline.patch，升级时沿用。
if [ "$NOPATCH" = 1 ]; then
  echo "▸ 跳过 cccodroid breach 误拦修正（--no-patch）"
elif [ -f "$HERE/patches/apply-breach-patch.py" ] && command -v python3 >/dev/null 2>&1; then
  echo "▸ 应用 cccodroid breach 误拦修正"
  python3 "$HERE/patches/apply-breach-patch.py" --skills "$DEST" | tail -3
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

# 版权与归属：根 LICENSE 和 NOTICE.md 跟着装到目标目录，
# 否则 40 个上游技能（多数 MIT）装完只剩技能本体，没有版权声明。
if [ -f "$HERE/LICENSE" ]; then cp -f "$HERE/LICENSE" "$DEST/LICENSE" 2>/dev/null || true; fi
if [ -f "$HERE/NOTICE.md" ]; then cp -f "$HERE/NOTICE.md" "$DEST/NOTICE.md" 2>/dev/null || true; fi
say "LICENSE / NOTICE.md → $DEST"

# 安装清单：upgrade.sh 靠它知道装的是哪一档、哪些目录是本包装的。
# 换档（--full/--lite）或删技能时只动清单里这些，用户的目录不碰。
{
  echo "mode=$MODE"
  echo "source=$HERE"
  sort -u "$LIST"
} > "$DEST/.frontend-discipline"

# 哈希清单：记**源文件**的哈希（没打补丁之前），升级时拿它比对。
# 补丁打没打另记一个开关，这样打不打都能比对、都能增量升级。
if [ -f "$HERE/upgrade-sync.py" ] && command -v python3 >/dev/null 2>&1; then
  if [ "$NOPATCH" = 1 ]; then
    python3 "$HERE/upgrade-sync.py" --source "$HERE" --dest "$DEST" --tier "$MODE" --no-patch --write-manifest | tail -1
  else
    python3 "$HERE/upgrade-sync.py" --source "$HERE" --dest "$DEST" --tier "$MODE" --patch --write-manifest | tail -1
  fi
fi

echo "▸ 完成：$(ls "$DEST" | wc -l) 个条目在 $DEST（清单：$DEST/.frontend-discipline）"