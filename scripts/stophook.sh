#!/usr/bin/env bash
# ============================================================
# StopHook — Session 完成前自检脚本
#
# 每个 Session 结束前必须运行此脚本。
# 任何一项检查失败，脚本返回非零退出码，阻止标记完成。
#
# 用法:
#   ./scripts/stophook.sh [--backend | --frontend | --full]
#
# 选项:
#   --backend  仅检查后端
#   --frontend 仅检查前端
#   --full     前后端都检查（默认）
# ============================================================
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EXIT_CODE=0
PYTHON_BIN="$PROJECT_ROOT/backend/.venv/bin/python"
if [[ ! -x "$PYTHON_BIN" ]]; then
    PYTHON_BIN="python3"
fi

echo "=========================================="
echo "  StopHook — Session 完成前自检"
echo "  时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

MODE="${1:---full}"

# ---------- 1. 编译门禁 ----------
check_compile() {
    echo ""
    echo "--- [Step 1/4] 编译门禁 ---"

    if [[ "$MODE" == "--full" || "$MODE" == "--backend" ]]; then
        echo "  → 检查 Backend 导入..."
        cd "$PROJECT_ROOT"
        if PYTHONPATH=backend "$PYTHON_BIN" -c "from src.main import app; import logging; logging.getLogger(__name__).info('Backend import OK')" 2>&1; then
            echo "  ✅ Backend 编译通过"
        else
            echo "  ❌ Backend 编译失败"
            EXIT_CODE=1
        fi
    fi

    if [[ "$MODE" == "--full" || "$MODE" == "--frontend" ]]; then
        if [[ -f "$PROJECT_ROOT/frontend/package.json" ]]; then
            echo "  → 检查 Frontend 构建..."
            cd "$PROJECT_ROOT/frontend"
            if npm run build -- --logLevel error 2>&1 | tail -3; then
                echo "  ✅ Frontend 构建通过"
            else
                echo "  ❌ Frontend 构建失败"
                EXIT_CODE=1
            fi
        else
            echo "  ⚠️  Frontend 项目不存在，跳过"
        fi
    fi
}

# ---------- 2. 质量门禁 ----------
check_quality() {
    echo ""
    echo "--- [Step 2/4] 质量门禁 ---"
    local has_issues=0

    # 检查 TODO/FIXME
    if [[ "$MODE" == "--full" || "$MODE" == "--backend" ]]; then
        if grep -r "TODO\|FIXME" "$PROJECT_ROOT/backend/src" --include="*.py" 2>/dev/null; then
            echo "  ❌ Backend 存在 TODO/FIXME 残留"
            has_issues=1
        fi
    fi
    if [[ "$MODE" == "--full" || "$MODE" == "--frontend" ]]; then
        if [[ -d "$PROJECT_ROOT/frontend/src" ]]; then
            if grep -r "TODO\|FIXME" "$PROJECT_ROOT/frontend/src" --include="*.ts" --include="*.tsx" 2>/dev/null; then
                echo "  ❌ Frontend 存在 TODO/FIXME 残留"
                has_issues=1
            fi
        fi
    fi

    # 检查 print() 残留（仅 backend Python）
    if [[ "$MODE" == "--full" || "$MODE" == "--backend" ]]; then
        local print_found=0
        while IFS= read -r -d '' file; do
            while IFS= read -r line; do
                # 跳过注释行和空行
                stripped="${line%%#*}"
                if echo "$stripped" | grep -q 'print('; then
                    echo "  ⚠️  print() 残留: $file"
                    print_found=1
                fi
            done < <(grep -n 'print(' "$file" 2>/dev/null || true)
        done < <(find "$PROJECT_ROOT/backend/src" -name '*.py' -print0 2>/dev/null)
        if [[ "$print_found" -eq 1 ]]; then
            has_issues=1
        fi
    fi

    if [[ "$has_issues" -eq 1 ]]; then
        echo "  ❌ 质量门禁未通过"
        EXIT_CODE=1
    else
        echo "  ✅ 质量门禁通过（无 TODO/FIXME/print()）"
    fi
}

# ---------- 3. 测试门禁 ----------
check_tests() {
    echo ""
    echo "--- [Step 3/4] 测试门禁 ---"

    if [[ "$MODE" == "--full" || "$MODE" == "--backend" ]]; then
        if [[ -d "$PROJECT_ROOT/backend/tests" ]]; then
            echo "  → 运行 Backend 测试..."
            cd "$PROJECT_ROOT/backend"
            cd "$PROJECT_ROOT"
            if PYTHONPATH=backend "$PYTHON_BIN" -m pytest backend/tests/ -x -q 2>&1 | tail -5; then
                echo "  ✅ Backend 测试全部通过"
            else
                echo "  ❌ Backend 测试失败"
                EXIT_CODE=1
            fi
        else
            echo "  ⚠️  Backend 测试目录不存在，跳过"
        fi
    fi

    if [[ "$MODE" == "--full" || "$MODE" == "--frontend" ]]; then
        if [[ -f "$PROJECT_ROOT/frontend/vitest.config.ts" || -f "$PROJECT_ROOT/frontend/vitest.config.js" ]]; then
            echo "  → 运行 Frontend 测试..."
            cd "$PROJECT_ROOT/frontend"
            if npx vitest run --reporter=verbose 2>&1 | tail -10; then
                echo "  ✅ Frontend 测试全部通过"
            else
                echo "  ❌ Frontend 测试失败"
                EXIT_CODE=1
            fi
        else
            echo "  ⚠️  Frontend 测试配置不存在，跳过"
        fi
    fi
}

# ---------- 4. 合同检查 ----------
check_contract() {
    echo ""
    echo "--- [Step 4/4] 合同检查 ---"

    local contract_dir="$PROJECT_ROOT/spec-driven-dev/contracts"
    if [[ -d "$contract_dir" ]]; then
        local latest_contract
        latest_contract=$(ls -t "$contract_dir"/*_CONTRACT.md 2>/dev/null | head -1)
        if [[ -n "$latest_contract" ]]; then
            echo "  → 最新合同: $(basename "$latest_contract")"
            echo ""
            echo "  ⚠️  请对照合同逐项确认所有完成条件已标记为 ✅"
            echo "     合同路径: $latest_contract"
            echo ""
            # 检查合同中未完成的 checkbox
            local unchecked
            unchecked=$(grep -c '\- \[ \]' "$latest_contract" 2>/dev/null || true)
            unchecked="${unchecked:-0}"
            if [[ "$unchecked" -gt 0 ]]; then
                echo "  ❌ 合同尚有 $unchecked 项未完成（[ ]）"
                EXIT_CODE=1
            else
                echo "  ✅ 合同所有项目已标记完成"
            fi
        else
            echo "  ⚠️  未找到合同文件，跳过"
        fi
    else
        echo "  ⚠️  合同目录不存在，跳过"
    fi
}

# ---------- 执行 ----------
check_compile
check_quality
check_tests
check_contract

echo ""
echo "=========================================="
if [[ "$EXIT_CODE" -eq 0 ]]; then
    echo "  ✅ StopHook 全部通过！可以结束 Session。"
else
    echo "  ❌ StopHook 存在失败项，禁止结束 Session。"
    echo "     修复后重新运行: ./scripts/stophook.sh"
fi
echo "=========================================="
exit "$EXIT_CODE"
