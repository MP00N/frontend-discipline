#!/bin/sh
# 升级已装的技能。不用删了重下。
#
#   sh upgrade.sh [--dir 目标目录] [--tier full|lite] [--ref main|tag] [--dry-run]
#
# 做什么：
#   1. 读目标目录里的 .frontend-discipline 清单，知道你装的是哪一档、装到哪
#   2. 拉最新代码（git 有就 fetch，没有就下 tarball）
#   3. 覆盖升级；新版里已经删掉的技能会从目标目录移走（进 .removed/，不直接删）
#   4. 重建索引、打印成本、校验审计
#   5. 提示词块如果已经写进 AGENTS.md / CLAUDE.md，自动替换成新版
#
# 不做的事：不碰目标目录里不是本包装的技能；不删你的 .parked/ 和 .removed/。
set -e

DIR=""
TIER=""
REF="main"
DRY=0
# while + shift: `for arg in "$@"` keeps iterating the original list, so a shift inside
# the body moves the wrong positional and `--tier lite` parses as `--tier`.
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) DIR=$2; shift 2 ;;
    --tier) TIER=$2; shift 2 ;;
    --ref) REF=$2; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    -*) echo "未知参数: $1" >&2; exit 2 ;;
    *) echo "多余参数: $1" >&2; exit 2 ;;
  esac
done

if [ -z "$DIR" ]; then
  for cand in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills" "$HOME/.config/opencode/skills"; do
    if [ -f "$cand/.frontend-discipline" ]; then DIR=$cand; break; fi
  done
fi
if [ -z "$DIR" ]; then
  echo "找不到已安装的技能目录（没有 .frontend-discipline 清单）。" >&2
  echo "先装一次：sh install.sh --full <目录>，或显式指定：sh upgrade.sh --dir <目录>" >&2
  exit 2
fi
DIR=$(cd "$DIR" && pwd)
MAN="$DIR/.frontend-discipline"
if [ ! -f "$MAN" ]; then
  echo "目录里没有 .frontend-discipline 清单：$DIR" >&2
  echo "这个目录可能不是本包装的，或者是很早的版本。先跑一次 sh install.sh --full \"$DIR\" 建立清单。" >&2
  exit 2
fi

OLD_MODE=$(sed -n 's/^mode=//p' "$MAN" | head -1)
[ -n "$TIER" ] || TIER=$OLD_MODE
[ -n "$TIER" ] || TIER=full

say() { printf '  %s\n' "$1"; }

# ---- 1. 拿新代码 ----
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=""
if [ -d "$HERE/.git" ] && command -v git >/dev/null 2>&1; then
  echo "▸ 更新本地仓库（$HERE）"
  (cd "$HERE" && git fetch --depth 1 origin "$REF" -q && git checkout -q FETCH_HEAD) || {
    echo "git 更新失败，改用本地已有文件继续" >&2
  }
  SRC=$HERE
else
  TMP=$(mktemp -d)
  trap 'rm -rf "$TMP"' EXIT
  echo "▸ 下载 $REF"
  if command -v git >/dev/null 2>&1; then
    git clone --depth 1 --branch "$REF" https://github.com/MP00N/frontend-discipline "$TMP/fd" -q 2>/dev/null \
      || git clone --depth 1 https://github.com/MP00N/frontend-discipline "$TMP/fd" -q
  fi
  if [ ! -d "$TMP/fd/skills" ]; then
    if command -v curl >/dev/null 2>&1; then
      curl -fsSL "https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/$REF" -o "$TMP/fd.tar.gz"
    else
      python3 - "$TMP/fd.tar.gz" "https://codeload.github.com/MP00N/frontend-discipline/tar.gz/refs/heads/$REF" <<'PY'
import sys, urllib.request
urllib.request.urlretrieve(sys.argv[2], sys.argv[1])
PY
    fi
    mkdir -p "$TMP/fd"
    tar xzf "$TMP/fd.tar.gz" -C "$TMP/fd" --strip-components=1
  fi
  SRC=$TMP/fd
fi

if [ ! -d "$SRC/skills" ]; then
  echo "新版本里没有 skills/：$SRC" >&2
  exit 2
fi

# ---- 2. 对比：哪些是新的、哪些被删了 ----
NEWLIST=$(mktemp)
trap 'rm -f "$NEWLIST"' EXIT
if [ "$TIER" = full ]; then
  for d in "$SRC/skills"/*/; do basename "$d"; done >> "$NEWLIST"
  for d in "$SRC/vendors"/jakub-skills/*/ "$SRC/vendors"/emil-skills/skills/*/ "$SRC/vendors"/uizze/skills/*/; do
    [ -d "$d" ] && basename "$d" >> "$NEWLIST"
  done
  for n in scroll-world diagram-design video-shotcraft; do
    [ -d "$SRC/vendors/$n" ] && echo "$n" >> "$NEWLIST"
  done
  # 这三个上游技能的目录名和仓库里的路径不一样，按 install.sh 的映射来
  [ -d "$SRC/vendors/taste-skill/skills/design-taste-frontend" ] && echo design-taste-frontend >> "$NEWLIST"
  [ -d "$SRC/vendors/make-interfaces-feel-better/skills/make-interfaces-feel-better" ] && echo make-interfaces-feel-better >> "$NEWLIST"
  [ -d "$SRC/vendors/impeccable/.agent/skills/impeccable" ] && echo impeccable >> "$NEWLIST"
  for n in modern-web-guidance hallmark ui-ux-pro-max frontend-slides archify; do
    [ -d "$SRC/vendors/$n" ] && echo "$n" >> "$NEWLIST"
  done
  [ -d "$SRC/vendors/modern-web-guidance/skills/modern-web-guidance" ] && echo modern-web-guidance >> "$NEWLIST"
  [ -d "$SRC/vendors/hallmark/skills/hallmark" ] && echo hallmark >> "$NEWLIST"
  [ -d "$SRC/vendors/ui-ux-pro-max/skills/ui-ux-pro-max" ] && echo ui-ux-pro-max >> "$NEWLIST"
else
  for d in "$SRC/skills"/*/; do basename "$d"; done >> "$NEWLIST"
fi
sort -u "$NEWLIST" -o "$NEWLIST"

OLD_NAMES=$(mktemp)
trap 'rm -f "$NEWLIST" "$OLD_NAMES"' EXIT
sed -e '/^mode=/d' -e '/^source=/d' -e '/^$/d' "$MAN" | sort -u > "$OLD_NAMES"

GONE=$(comm -23 "$OLD_NAMES" "$NEWLIST")
ADDED=$(comm -13 "$OLD_NAMES" "$NEWLIST")
echo "▸ $TIER 档：旧 $(wc -l < "$OLD_NAMES" | tr -d ' ') 个，新 $(wc -l < "$NEWLIST" | tr -d ' ') 个"
if [ -n "$ADDED" ]; then echo "  新增：$(echo "$ADDED" | tr '\n' ' ')"; fi
if [ -n "$GONE" ]; then echo "  移走：$(echo "$GONE" | tr '\n' ' ')"; fi

if [ "$DRY" = 1 ]; then
  echo "▸ --dry-run：只看差异，没有改任何文件"
  exit 0
fi

# ---- 3. 升级 ----
# 按文件哈希比对，只写变了的那几个（2327 个文件里通常只动几个）。
# 清单里记的是**源文件**的哈希；补丁打没打另记在 .frontend-discipline.patch。
# 没有哈希清单（老安装 / 被删了）→ 没法比，只能全量重装。
echo "▸ 升级到 $DIR"
if [ -f "$SRC/upgrade-sync.py" ] && command -v python3 >/dev/null 2>&1 \
   && [ -f "$DIR/.frontend-discipline.sha256" ]; then
  if [ -f "$DIR/.frontend-discipline.patch" ] && [ "$(cat "$DIR/.frontend-discipline.patch")" = "0" ]; then
    PSW="--no-patch"
  else
    PSW="--patch"
  fi
  python3 "$SRC/upgrade-sync.py" --source "$SRC" --dest "$DIR" --tier "$TIER" $PSW --dry-run | head -1
  python3 "$SRC/upgrade-sync.py" --source "$SRC" --dest "$DIR" --tier "$TIER" $PSW | tail -1
  # 清单（mode / source / 技能名）由 install.sh 写；同步不会动它，这里补上
  {
    echo "mode=$TIER"
    echo "source=$SRC"
    cat "$NEWLIST"
  } > "$DIR/.frontend-discipline"
else
  echo "  （没有哈希清单，全量覆盖）"
  sh "$SRC/install.sh" "--$TIER" "$DIR" | tail -2
fi

# 之前被移走、现在又装回来的技能：从 .removed/ 清掉旧副本，避免两份
if [ -d "$DIR/.removed" ]; then
  for n in $(cat "$NEWLIST"); do
    [ -d "$DIR/.removed/$n" ] && rm -rf "$DIR/.removed/$n"
  done
  rmdir "$DIR/.removed" 2>/dev/null || true
fi

# 新版里已经删掉的技能：移进 .removed/，不直接删
if [ -n "$GONE" ]; then
  mkdir -p "$DIR/.removed"
  for n in $GONE; do
    if [ -d "$DIR/$n" ]; then
      rm -rf "$DIR/.removed/$n"
      mv "$DIR/$n" "$DIR/.removed/$n"
    fi
  done
  say "已把 $(echo "$GONE" | wc -w | tr -d ' ') 个不再存在的技能移到 $DIR/.removed/"
fi

# ---- 4. 索引 + 成本 + 审计 ----
if command -v python3 >/dev/null 2>&1 && [ -f "$DIR/skill-router/scripts/router.py" ]; then
  python3 "$DIR/skill-router/scripts/router.py" --skills "$DIR" --refresh | tail -1
  python3 "$DIR/skill-router/scripts/router.py" --skills "$DIR" --audit | tail -1
  python3 "$DIR/skill-router/scripts/cost.py" --skills "$DIR" | tail -3 | head -1
fi

# ---- 4.5 cccodroid breach 误拦修正 ----
# 升级时的增量同步已经按 .frontend-discipline.patch 开关决定打不打，这里只处理
# 没有走增量（全量覆盖）的那条路，避免重复打。
if [ -f "$DIR/.frontend-discipline.patch" ] && [ "$(cat "$DIR/.frontend-discipline.patch")" = "0" ]; then
  echo "▸ 这个安装选择了不打 breach 补丁（.frontend-discipline.patch=0），跳过"
elif [ -f "$SRC/patches/apply-breach-patch.py" ] && command -v python3 >/dev/null 2>&1; then
  python3 "$SRC/patches/apply-breach-patch.py" --skills "$DIR" | tail -1
fi

# ---- 5. 提示词块（如果之前写过）----
# 找当前项目里带标记的指令文件，替换中间那段
for f in ./AGENTS.md ./CLAUDE.md "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md"; do
  if [ -f "$f" ] && grep -q "frontend-discipline:begin" "$f" 2>/dev/null; then
    if command -v python3 >/dev/null 2>&1; then
      python3 "$DIR/skill-router/scripts/router.py" --skills "$DIR" --prompt > /tmp/fd-prompt.$$ 2>/dev/null || true
      python3 - "$f" /tmp/fd-prompt.$$ <<'PY'
import sys
f, p = sys.argv[1], sys.argv[2]
text = open(f, encoding="utf-8").read()
block = open(p, encoding="utf-8").read().strip()
a = text.index("<!-- frontend-discipline:begin -->")
b = text.index("<!-- frontend-discipline:end -->")
new = text[:a] + "<!-- frontend-discipline:begin -->\n" + block + "\n<!-- frontend-discipline:end -->" + text[b + len("<!-- frontend-discipline:end -->"):]
if new != text:
    open(f, "w", encoding="utf-8").write(new)
    print("  refreshed prompt block in %s" % f)
else:
    print("  prompt block in %s already current" % f)
PY
      rm -f /tmp/fd-prompt.$$
    fi
  fi
done

echo "▸ 完成：$DIR（$TIER 档）"
echo "  要回滚：把 .removed/ 里的目录移回去，或重新 sh install.sh --$TIER \"$DIR\""
