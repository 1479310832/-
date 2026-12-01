#!/usr/bin/env python3
"""
日轻文库本排版与对白规范检测工具 (ln_layout_checker.py)

专为中世纪日式西幻轻小说设计，零第三方依赖硬性检查：
1. 引号纯粹性：正文禁用中文弯引号 “” ‘’，统一使用直角引号「」（对白）与『』（引用/铭牌/强调）
2. 引号配对闭合：逐段检查「」与『』严格闭合、不漏写不反写
3. 台词独立成段（零夹心混排）：凡含对白「……」的段落必须以「开头、以」结尾，禁止“动作：「台词」”或“「前半句，」动作，「后半句」”或同段拼贴多句独立「A」「B」
4. 文库本段落呼吸感（防文字砖块）：非对话叙述段单段有效字数不超过阈值（默认 95 字）
5. 转场符号统一：拦截 *** / === 等杂乱分隔符，统一使用 ◇　◇　◇ 或 ◆　◆　◆

退出码：
    0 — 全部通过
    1 — 存在排版违规
    2 — 文件错误
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALID_SCENE_BREAKS = {
    '◇　◇　◇',
    '◆　◆　◆',
    '◇ ◇ ◇',
    '◆ ◆ ◆',
    '---',
}

BAD_SCENE_BREAK_RE = re.compile(r'^(?:\*\s*\*\s*\*+|={3,}|~{3,}|—{3,}|-{4,}|◇{3,}|◆{3,})$')
CURVED_QUOTE_RE = re.compile(r'[“”‘’]')


def _strip_frontmatter_and_header(lines: list[str]) -> list[tuple[int, str]]:
    """跳过顶部 YAML frontmatter 及章节元信息头，返回 (行号1-based, 文本) 列表。"""
    idx = 0
    n = len(lines)

    # 跳过 YAML frontmatter
    if idx < n and lines[idx].strip() == '---':
        idx += 1
        while idx < n and lines[idx].strip() != '---':
            idx += 1
        if idx < n:
            idx += 1

    # 跳过开头空行、标题行与元信息列表（如 - **POV**：... 直到 --- 分隔线）
    scan = idx
    saw_meta = False
    while scan < n:
        s = lines[scan].strip()
        if not s or s.startswith('#'):
            scan += 1
            continue
        if s.startswith('- **') or s.startswith('* **'):
            saw_meta = True
            scan += 1
            continue
        if saw_meta and s == '---':
            idx = scan + 1
        break

    result: list[tuple[int, str]] = []
    for line_no in range(idx + 1, n + 1):
        result.append((line_no, lines[line_no - 1]))
    return result


def _check_quote_balance(line: str, open_q: str, close_q: str) -> str | None:
    depth = 0
    for ch in line:
        if ch == open_q:
            depth += 1
            if depth > 1:
                return f'嵌套或重复左引号 {open_q}'
        elif ch == close_q:
            depth -= 1
            if depth < 0:
                return f'多余或反写的右引号 {close_q}'
    if depth != 0:
        return f'未闭合的左引号 {open_q}'
    return None


def _count_effective_chars(line: str) -> int:
    return sum(1 for ch in line if not ch.isspace())


def check(text: str, max_para_chars: int = 95) -> list[dict]:
    lines = text.splitlines()
    body_lines = _strip_frontmatter_and_header(lines)

    curved_items = []
    balance_items = []
    mixed_dialogue_items = []
    brick_para_items = []
    scene_break_items = []

    for line_no, raw in body_lines:
        s = raw.strip()
        if not s or s.startswith('#'):
            continue

        # 5. 转场符检查
        if BAD_SCENE_BREAK_RE.match(s):
            scene_break_items.append({
                'line': line_no,
                'context': s,
                'detail': '请统一使用日轻转场符「◇　◇　◇」（切场）或「◆　◆　◆」（切视角）',
            })
            continue

        if s in VALID_SCENE_BREAKS:
            continue

        # 1. 弯引号检查
        m_curve = CURVED_QUOTE_RE.search(s)
        if m_curve:
            curved_items.append({
                'line': line_no,
                'context': s[:50] + ('...' if len(s) > 50 else ''),
                'detail': f'发现弯引号 {m_curve.group(0)}，请改为「」或『』',
            })

        # 2. 直角引号配对检查
        err_single = _check_quote_balance(s, '「', '」')
        if err_single:
            balance_items.append({'line': line_no, 'context': s[:50], 'detail': err_single})
        err_double = _check_quote_balance(s, '『', '』')
        if err_double:
            balance_items.append({'line': line_no, 'context': s[:50], 'detail': err_double})

        # 3. 台词独立成段检查（零夹心混排）
        if '「' in s or '」' in s:
            open_cnt = s.count('「')
            close_cnt = s.count('」')
            if not (s.startswith('「') and s.endswith('」') and open_cnt == 1 and close_cnt == 1):
                mixed_dialogue_items.append({
                    'line': line_no,
                    'context': s[:60] + ('...' if len(s) > 60 else ''),
                    'detail': '含「……」的对白必须独占一段（以「开头、以」结尾，动作提示语请拆到上下独立叙述段）',
                })
            continue

        # 4. 非对话叙述段砖块字数检查（整段『……』文书告示放宽上限）
        if s.startswith('『') and s.endswith('』') and s.count('『') == 1:
            continue

        char_len = _count_effective_chars(s)
        if char_len > max_para_chars:
            brick_para_items.append({
                'line': line_no,
                'chars': char_len,
                'context': s[:55] + '...',
                'detail': f'叙述段长达 {char_len} 字（上限 {max_para_chars} 字），请按动作/环境落点自然换行留白',
            })

    violations = []
    if curved_items:
        violations.append({'rule': '弯引号混用', 'count': len(curved_items), 'items': curved_items})
    if balance_items:
        violations.append({'rule': '直角引号未闭合', 'count': len(balance_items), 'items': balance_items})
    if mixed_dialogue_items:
        violations.append({'rule': '台词夹心混排', 'count': len(mixed_dialogue_items), 'items': mixed_dialogue_items})
    if brick_para_items:
        violations.append({'rule': f'叙述段超长砖块(>{max_para_chars}字)', 'count': len(brick_para_items), 'items': brick_para_items})
    if scene_break_items:
        violations.append({'rule': '非标转场分隔符', 'count': len(scene_break_items), 'items': scene_break_items})

    return violations


def main():
    parser = argparse.ArgumentParser(description='日轻文库本排版与对白规范检测工具')
    parser.add_argument('file', help='正文文件路径')
    parser.add_argument('--max-para-chars', type=int, default=95,
                        help='非对话叙述段单段最大字数（默认 95）')
    parser.add_argument('--json', action='store_true', dest='json_output',
                        help='以 JSON 格式输出结果')
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f'文件不存在: {path}', file=sys.stderr)
        sys.exit(2)

    try:
        text = path.read_text(encoding='utf-8')
    except OSError as e:
        print(f'读取文件失败: {e}', file=sys.stderr)
        sys.exit(2)

    violations = check(text, max_para_chars=args.max_para_chars)

    if args.json_output:
        print(json.dumps({'passed': len(violations) == 0, 'violations': violations}, ensure_ascii=False, indent=2))
    else:
        if not violations:
            print(f'✓ 日轻文库本排版检测通过（叙述段上限: {args.max_para_chars}字）')
            sys.exit(0)

        total = sum(v['count'] for v in violations)
        print(f'✗ 发现 {total} 处日轻排版违规（{len(violations)} 类问题）:')
        for v in violations:
            print(f'\n  【{v["rule"]}】 ×{v["count"]}')
            for item in v['items']:
                print(f'      第 {item["line"]} 行: {item["context"]}  -> {item["detail"]}')

    sys.exit(0 if not violations else 1)


if __name__ == '__main__':
    main()
