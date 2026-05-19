#!/bin/bash
# 一键克隆所有技能到 OpenClaw 工作区
# 用法: bash clone-all-skills.sh

set -e

REPO_URL="https://github.com/1013261429/my-skills"
WORKSPACE_DIR="${OPENCLAW_WORKSPACE:-$HOME/.openclaw/workspace}"
SKILLS_DIR="$WORKSPACE_DIR/skills"
TEMP_DIR=$(mktemp -d)

echo "🎯 目标目录: $SKILLS_DIR"
echo "📦 仓库: $REPO_URL"
echo ""

# 克隆仓库
echo "⬇️  正在克隆仓库..."
git clone --depth 1 "$REPO_URL" "$TEMP_DIR/my-skills"

# 统计技能数量
SKILL_COUNT=$(find "$TEMP_DIR/my-skills" -maxdepth 1 -type d ! -path "$TEMP_DIR/my-skills" | wc -l)
echo "📊 发现 $SKILL_COUNT 个技能"

# 创建工作区技能目录
mkdir -p "$SKILLS_DIR"

# 复制所有技能（排除 README.md）
echo "📂 正在复制技能到工作区..."
for skill_dir in "$TEMP_DIR/my-skills"/*/; do
    skill_name=$(basename "$skill_dir")
    
    # 如果本地已存在，询问是否覆盖
    if [ -d "$SKILLS_DIR/$skill_name" ]; then
        echo "  ⚠️  $skill_name 已存在，跳过 (使用 --force 覆盖)"
        continue
    fi
    
    cp -r "$skill_dir" "$SKILLS_DIR/"
    echo "  ✅ $skill_name"
done

# 清理临时目录
rm -rf "$TEMP_DIR"

echo ""
echo "🎉 完成！技能已安装到: $SKILLS_DIR"
echo ""
echo "📋 已安装技能列表:"
ls -1 "$SKILLS_DIR"
