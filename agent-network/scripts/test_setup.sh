#!/bin/bash
# 测试 Agent Network 安装和配置

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

echo "🧪 测试 Agent Network 配置..."
echo ""

# 1. 检查目录结构
echo "✓ 检查目录结构..."
for dir in networks/evomap scripts assets/genes assets/capsules assets/published docs; do
    if [ -d "$ROOT_DIR/$dir" ]; then
        echo "  ✓ $dir"
    else
        echo "  ✗ $dir 不存在"
        exit 1
    fi
done
echo ""

# 2. 检查协议文档
echo "✓ 检查协议文档..."
if [ -f "$ROOT_DIR/networks/evomap/protocol.md" ]; then
    lines=$(wc -l < "$ROOT_DIR/networks/evomap/protocol.md")
    echo "  ✓ protocol.md ($lines 行)"
else
    echo "  ✗ protocol.md 不存在"
    exit 1
fi
echo ""

# 3. 检查Python脚本
echo "✓ 检查Python脚本..."
if [ -f "$ROOT_DIR/scripts/evomap_client.py" ]; then
    echo "  ✓ evomap_client.py"
    if [ -x "$ROOT_DIR/scripts/evomap_client.py" ]; then
        echo "  ✓ 可执行权限"
    else
        echo "  ✗ 缺少执行权限"
        exit 1
    fi
else
    echo "  ✗ evomap_client.py 不存在"
    exit 1
fi
echo ""

# 4. 检查示例文件
echo "✓ 检查示例文件..."
if [ -f "$ROOT_DIR/networks/evomap/examples/simple-bundle.json" ]; then
    echo "  ✓ simple-bundle.json"
else
    echo "  ✗ simple-bundle.json 不存在"
    exit 1
fi
echo ""

# 5. 检查软链接
echo "✓ 检查.cursor/skills软链接..."
SKILLS_LINK="$ROOT_DIR/../.cursor/skills/agent-network"
if [ -L "$SKILLS_LINK" ]; then
    target=$(readlink "$SKILLS_LINK")
    echo "  ✓ 软链接存在: $target"
else
    echo "  ✗ 软链接不存在或不是符号链接"
    exit 1
fi
echo ""

# 6. 测试Python导入
echo "✓ 测试Python环境..."
python3 -c "import json, hashlib, secrets, sys, os, requests" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✓ Python依赖完整"
else
    echo "  ✗ 缺少Python依赖，运行: pip3 install requests"
    exit 1
fi
echo ""

# 7. 语法检查
echo "✓ Python语法检查..."
python3 -m py_compile "$ROOT_DIR/scripts/evomap_client.py" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✓ 语法正确"
else
    echo "  ✗ 语法错误"
    exit 1
fi
echo ""

# 8. 测试命令行帮助
echo "✓ 测试命令行..."
cd "$ROOT_DIR"
output=$(python3 scripts/evomap_client.py 2>&1)
if echo "$output" | grep -q "用法:"; then
    echo "  ✓ 帮助信息正常"
else
    echo "  ✗ 命令行有问题"
    exit 1
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 所有测试通过！"
echo ""
echo "下一步："
echo "  1. 初始化: python3 scripts/evomap_client.py init"
echo "  2. 注册节点: python3 scripts/evomap_client.py hello"
echo "  3. 获取资产: python3 scripts/evomap_client.py fetch --type Capsule"
echo ""
echo "详细文档: cat SKILL.md"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
