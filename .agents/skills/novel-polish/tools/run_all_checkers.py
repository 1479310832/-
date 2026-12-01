#!/usr/bin/env python3
"""
一键五联硬检总入口 (run_all_checkers.py)

依次对目标章节正文执行全部 5 道零依赖硬检闸门：
1. ai_pattern_checker.py       — AI套话 + 中式古装/武侠/修真串味词 + 企划词穿帮
2. ln_layout_checker.py        — 日轻文库本引号、台词独立成段、防文字砖块
3. translationese_checker.py   — 欧化长定语链、被动句密度、连词堆叠
4. emotion_checker.py          — 情绪标签直白度密度
5. fragment_checker.py         — 非对话连续碎句检测（--threshold 3）

全部通过退出码为 0，任一未过退出码为 1。
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description='日轻西幻章节五项硬检一键运行器')
    parser.add_argument('file', help='目标章节正文文件路径')
    parser.add_argument('--max-para-chars', type=int, default=95,
                        help='日轻叙述段字数上限（默认 95）')
    parser.add_argument('--fragment-threshold', type=int, default=3,
                        help='连续短句碎片阈值（默认 3）')
    parser.add_argument('--allow-brackets', action='store_true',
                        help='若本书显式启用系统面板，放行【...】括号')
    args = parser.parse_args()

    target = Path(args.file)
    if not target.exists():
        print(f'文件不存在: {target}', file=sys.stderr)
        sys.exit(2)

    ai_cmd = [sys.executable, str(TOOLS_DIR / 'ai_pattern_checker.py'), str(target)]
    if args.allow_brackets:
        ai_cmd.append('--allow-brackets')

    checks = [
        ('1/5 AI文风与防古装修真串味', ai_cmd),
        ('2/5 日轻文库本排版与零混排', [
            sys.executable, str(TOOLS_DIR / 'ln_layout_checker.py'),
            str(target), '--max-para-chars', str(args.max_para_chars),
        ]),
        ('3/5 欧化与翻译腔密度检测', [
            sys.executable, str(TOOLS_DIR / 'translationese_checker.py'), str(target),
        ]),
        ('4/5 抽象情绪直白度检测', [
            sys.executable, str(TOOLS_DIR / 'emotion_checker.py'), str(target),
        ]),
        ('5/5 连续短句碎片化检测', [
            sys.executable, str(TOOLS_DIR / 'fragment_checker.py'),
            str(target), '--threshold', str(args.fragment_threshold),
        ]),
    ]

    failed = 0
    print(f'═══ 开始章节五项硬检：{target} ═══')
    for label, cmd in checks:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        output = (proc.stdout + proc.stderr).strip()
        if proc.returncode == 0:
            first_line = output.splitlines()[0] if output else '✓ 通过'
            print(f'  [PASS] {label} — {first_line}')
        else:
            failed += 1
            print(f'\n  [FAIL] {label}')
            for line in output.splitlines():
                print(f'    {line}')

    print('═══════════════════════════════════════════')
    if failed == 0:
        print('✅ 五项硬检全部通过 (exit 0)！可进入独立 research 子代理盲审。')
        sys.exit(0)
    else:
        print(f'❌ 共 {failed}/5 项未通过，请整句重构修复后复跑！')
        sys.exit(1)


if __name__ == '__main__':
    main()
