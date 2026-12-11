#!/bin/sh
# 把 full/vendors 装进技能目录。
#
#   sh install.sh [目标目录]        # 默认 /skills
#
# 每个上游仓库的目录布局都不一样（有的 SKILL.md 在根，有的在 skills/ 下，
# 有的带 .agent/skills/ 前缀），所以这里逐个列出来，不靠猜。
set -e

DEST=${1:-/skills}
HERE=$(cd "$(dirname "$0")" && pwd)
V=$HERE/vendors

mkdir -p "$DEST"
say() { printf '  %s\n' "$1"; }

echo "▸ 单技能（SKILL.md 在仓库根）"
for name in scroll-world diagram-design video-shotcraft; do
  cp -r "$V/$name" "$DEST/$name"
  say "$name"
done

echo "▸ skills/ 下平铺的多技能仓库"
for d in "$V"/jakub-skills/*/; do cp -r "$d" "$DEST/"; done
say "jakub-skills → 17 个"
cp -r "$V"/emil-skills/skills/* "$DEST/"
say "emil-skills → 21 个"
cp -r "$V"/uizze/skills/* "$DEST/"
say "uizze → 5 个"
cp -r "$V"/taste-skill/skills/taste-skill "$DEST/taste-skill"
say "taste-skill"
cp -r "$V"/make-interfaces-feel-better/skills/make-interfaces-feel-better "$DEST/make-interfaces-feel-better"
say "make-interfaces-feel-better"
cp -r "$V"/impeccable/.agent/skills/impeccable "$DEST/impeccable"
say "impeccable"

echo "▸ 只有规则文本、没有 SKILL.md 的"
printf '  vercel-web-interface-guidelines（不是技能，是给指令用的清单，按需手动引入：%s）\n' "$V/vercel-web-interface-guidelines"

echo "▸ 完成。核对：ls $DEST"