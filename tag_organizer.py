#!/usr/bin/env python3
"""
Obsidian 标签整理脚本
功能：
  1. audit  - 扫描并报告所有标签使用情况
  2. autotag - 根据文件夹路径自动为文件添加标签
  3. rename  - 将标签 A 重命名为标签 B
  4. clean   - 删除指定标签
  5. stats   - 标签覆盖率统计

用法：
  python tag_organizer.py audit              # 查看标签使用报告
  python tag_organizer.py autotag            # 根据文件夹结构自动补标签（默认 dry-run）
  python tag_organizer.py autotag --apply    # 真正执行自动标签
  python tag_organizer.py rename --from #旧标签 --to #新标签 --apply
  python tag_organizer.py clean --tag #无用标签 --apply
  python tag_organizer.py stats              # 标签覆盖率统计
"""

import os
import re
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

VAULT = Path(__file__).parent.resolve()
SKIP_DIRS = {'.git', '.obsidian', '__pycache__'}
SKIP_FILES = {os.path.basename(__file__)}  # 不处理脚本自身


# ──────────────────────────────────────────────
#  解析 frontmatter 中的 tags
# ──────────────────────────────────────────────

def parse_frontmatter(content):
    """解析并返回 (frontmatter_dict, body_start)"""
    fm = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not fm:
        return {}, 0
    return _parse_yaml_like(fm.group(1)), fm.end()


def _parse_yaml_like(text):
    """简单解析 YAML 风格的 frontmatter（只关心 tags）"""
    result = {}
    lines = text.split('\n')
    current_key = None
    current_list = []

    for line in lines:
        # 列表项:   - value
        list_match = re.match(r'^[ \t]+-\s+(.+)$', line)
        if list_match and current_key:
            val = list_match.group(1).strip().strip('"').strip("'")
            current_list.append(val)
            continue

        # 保存上一个列表
        if current_key and current_list:
            result[current_key] = current_list
            current_list = []

        # 普通键值:  key: value
        kv_match = re.match(r'^(\w[\w_]*)\s*:\s*(.*)$', line)
        if kv_match:
            current_key = kv_match.group(1)
            val = kv_match.group(2).strip()
            if val == '':
                current_list = []
                continue
            val = val.strip('"').strip("'")
            if val.startswith('[') and val.endswith(']'):
                # inline list: [tag1, tag2]
                inner = val[1:-1]
                parsed = []
                for item in re.findall(r"'([^']*)'|\"([^\"]*)\"|([^,]+)", inner):
                    item = item[0] or item[1] or item[2]
                    item = item.strip()
                    if item:
                        parsed.append(item)
                result[current_key] = parsed
                current_list = []
            else:
                result[current_key] = val
                current_list = []

    # 最后一次列表
    if current_key and current_list:
        result[current_key] = current_list

    return result


# ──────────────────────────────────────────────
#  提取文件中的所有标签（去重）
# ──────────────────────────────────────────────

def extract_tags(content):
    """返回 { 'frontmatter': [tag1,...], 'inline': [tag1,...] }"""
    fm_data, body_start = parse_frontmatter(content)
    result = {'frontmatter': [], 'inline': []}

    # frontmatter tags
    tags_val = fm_data.get('tags', [])
    if isinstance(tags_val, str):
        result['frontmatter'] = [t.strip().strip('#') for t in tags_val.split(',') if t.strip()]
    elif isinstance(tags_val, list):
        result['frontmatter'] = [t.strip().strip('#') for t in tags_val if t.strip()]

    # inline tags (#tag) 但排除 frontmatter 区域和 hex 颜色
    body = content[body_start:] if body_start else content
    for m in re.finditer(r'(?<!\w)#([\u4e00-\u9fff\w\-/]+)', body):
        t = m.group(1)
        # 排除 hex 颜色码
        if re.match(r'^[0-9a-fA-F]{3,6}$', t):
            continue
        # 排除纯数字
        if re.match(r'^\d+$', t):
            continue
        if t in ('', '/'):
            continue
        result['inline'].append(t)

    return result


def read_file(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f'  [WARN] 读取失败 {path}: {e}')
        return None


def write_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


# ──────────────────────────────────────────────
#  遍历 markdown 文件
# ──────────────────────────────────────────────

def iter_md_files():
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        root_path = Path(root)
        for f in files:
            if not f.endswith('.md'):
                continue
            if f in SKIP_FILES:
                continue
            yield root_path / f


# ══════════════════════════════════════════════
#  1. audit — 标签审计报告
# ══════════════════════════════════════════════

def cmd_audit(args):
    tag_counter = Counter()
    tag_files = defaultdict(list)      # tag -> [filepaths]
    file_tag_count = Counter()         # how many tags per file
    files_with_tags = 0
    total_files = 0

    for fp in iter_md_files():
        total_files += 1
        content = read_file(fp)
        if content is None:
            continue
        tags_info = extract_tags(content)
        all_tags = set(tags_info['frontmatter'] + tags_info['inline'])
        if not all_tags:
            continue
        files_with_tags += 1
        file_tag_count[fp] = len(all_tags)
        for t in all_tags:
            tag_counter[t] += 1
            tag_files[t].append(fp)

    print(f'=' * 60)
    print(f'  Obsidian 标签审计报告')
    print(f'  仓库: {VAULT}')
    print(f'=' * 60)
    print(f'\n总文件数:          {total_files}')
    print(f'有标签的文件数:    {files_with_tags}')
    print(f'标签覆盖率:        {files_with_tags/max(total_files,1)*100:.1f}%')
    print(f'唯一标签数:        {len(tag_counter)}')
    print(f'标签总出现次数:    {sum(tag_counter.values())}')
    print()

    # 按频率输出
    print(f'{"次数":>5}  {"标签"}')
    print('-' * 40)
    for tag, count in tag_counter.most_common():
        nested_level = tag.count('/')
        marker = '  ' * nested_level + '#'
        print(f'{count:>5}  {marker}{tag}')

    # 列出无标签文件（举例）
    no_tag_count = total_files - files_with_tags
    print(f'\n无标签文件: {no_tag_count} 个')
    if no_tag_count > 0:
        shown = 0
        for fp in iter_md_files():
            content = read_file(fp)
            if content is None:
                continue
            tags_info = extract_tags(content)
            all_tags = set(tags_info['frontmatter'] + tags_info['inline'])
            if not all_tags:
                rel = fp.relative_to(VAULT)
                print(f'  - {rel}')
                shown += 1
                if shown >= 10:
                    print(f'  ... (仅显示前 10 个)')
                    break

    return tag_counter


# ══════════════════════════════════════════════
#  2. autotag — 基于文件夹自动补标签
# ══════════════════════════════════════════════

def _folder_to_tags(rel_path):
    """根据相对路径推断标签列表

    规则：
    - 跳过以 数字+下划线 开头的文件夹（如 00_模板, 01_草稿），只用清理后的名称
    - 跳过仅含数字的文件夹名
    - 按文件夹层级生成标签（从浅到深）
    - 去重
    """
    parts = rel_path.parts
    if len(parts) <= 1:
        return []
    tags = []
    for i in range(len(parts) - 1):
        folder_name = parts[i]
        # 跳过 数字+下划线 前缀
        folder_clean = re.sub(r'^\d{2}_', '', folder_name)
        # 跳过纯数字文件夹名
        if re.match(r'^\d+$', folder_clean):
            continue
        tags.append(folder_clean)
    # 顺序去重
    seen = set()
    deduped = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            deduped.append(t)
    return deduped


def cmd_autotag(args):
    apply_changes = args.apply
    stats = {'scanned': 0, 'already_tagged': 0, 'newly_tagged': 0, 'skipped': 0}

    for fp in iter_md_files():
        stats['scanned'] += 1
        rel = fp.relative_to(VAULT)
        content = read_file(fp)
        if content is None:
            stats['skipped'] += 1
            continue

        tags_info = extract_tags(content)
        existing = set(tags_info['frontmatter'] + tags_info['inline'])
        suggested = _folder_to_tags(rel)

        if existing:
            stats['already_tagged'] += 1
            continue

        if not suggested:
            stats['skipped'] += 1
            continue

        # 构造 YAML frontmatter tags
        stats['newly_tagged'] += 1
        new_tags_yaml_lines = '\n'.join(f'  - "{t}"' for t in suggested)

        # 检查是否已有 frontmatter
        fm_match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if fm_match:
            # 已有 frontmatter -> 在原 frontmatter 中插入 tags
            fm_text = fm_match.group(1)
            fm_data = _parse_yaml_like(fm_text)
            if 'tags' in fm_data:
                # tags 已存在（但上面已检查 existing 为空，理论上不会走到这里）
                continue
            # 在 frontmatter 末尾插入 tags
            new_fm = fm_text.rstrip() + '\ntags:\n' + new_tags_yaml_lines + '\n'
            new_content = content[:fm_match.start(1)] + new_fm + content[fm_match.end(1):]
        else:
            # 无 frontmatter -> 创建完整的 frontmatter
            new_fm = '---\ntags:\n' + new_tags_yaml_lines + '\n---\n\n'
            new_content = new_fm + content

        if apply_changes:
            write_file(fp, new_content)
            print(f'  [ADD]  {rel}  ->  {suggested}')
        else:
            print(f'  [DRY]  {rel}  ->  {suggested}')

    print(f'\n--- 自动标签摘要 ---')
    print(f'扫描文件:   {stats["scanned"]}')
    print(f'已有标签:   {stats["already_tagged"]}')
    print(f'新增标签:   {stats["newly_tagged"]}')
    print(f'跳过文件:   {stats["skipped"]}')
    if not apply_changes:
        print(f'\n[DRY-RUN] 使用 --apply 参数来真正执行')


# ══════════════════════════════════════════════
#  3. rename — 标签重命名
# ══════════════════════════════════════════════

def cmd_rename(args):
    old_tag = args.from_tag.strip('#')
    new_tag = args.to_tag.strip('#')
    apply_changes = args.apply

    if not old_tag or not new_tag:
        print('[ERROR] --from 和 --to 不能为空')
        sys.exit(1)

    changed_files = []

    for fp in iter_md_files():
        content = read_file(fp)
        if content is None:
            continue

        new_content = content
        modified = False

        # 1. frontmatter tags (list 格式)
        new_content = re.sub(
            rf'^(\s*-\s*["\']?){re.escape(old_tag)}(["\']?\s*)$',
            rf'\1{new_tag}\2',
            new_content,
            flags=re.MULTILINE
        )

        # 2. frontmatter tags (inline 格式: tags: [old, ...])
        new_content = re.sub(
            rf'(?<![-\w]){re.escape(old_tag)}(?![-\w/#])',
            new_tag,
            new_content,
        )

        # 3. inline tags: #old_tag -> #new_tag
        new_content = re.sub(
            rf'(?<!\w)#{re.escape(old_tag)}(?![-\w\u4e00-\u9fff/#])',
            f'#{new_tag}',
            new_content,
        )

        if new_content != content:
            modified = True
            if apply_changes:
                write_file(fp, new_content)
            changed_files.append(fp)

        if modified:
            rel = fp.relative_to(VAULT)
            action = '[REN]' if apply_changes else '[DRY]'
            print(f'  {action}  {rel}')

    print(f'\n--- 标签重命名摘要 ---')
    print(f'旧标签: #{old_tag}')
    print(f'新标签: #{new_tag}')
    print(f'影响文件: {len(changed_files)} 个')
    if not apply_changes:
        print(f'\n[DRY-RUN] 使用 --apply 参数来真正执行')


# ══════════════════════════════════════════════
#  4. clean — 删除指定标签
# ══════════════════════════════════════════════

def cmd_clean(args):
    target_tag = args.tag.strip('#')
    apply_changes = args.apply

    if not target_tag:
        print('[ERROR] --tag 不能为空')
        sys.exit(1)

    changed_files = []

    for fp in iter_md_files():
        content = read_file(fp)
        if content is None:
            continue

        new_content = content
        modified = False

        # 1. frontmatter 列表中的标签
        new_content = re.sub(
            rf'^(\s*-\s*["\']?){re.escape(target_tag)}(["\']?\s*)$',
            '',
            new_content,
            flags=re.MULTILINE
        )

        # 2. frontmatter inline list: tags: [tag1, tag2]
        new_content = re.sub(
            rf',\s*{re.escape(target_tag)}|{re.escape(target_tag)},\s*',
            '',
            new_content,
        )

        # 3. inline tags
        new_content = re.sub(
            rf'(?<!\w)#{re.escape(target_tag)}(?![-\w\u4e00-\u9fff/#])',
            '',
            new_content,
        )

        # 清理空行：删除空的 tags: [] 和完全空的行
        new_content = re.sub(r'^tags:\s*\[\s*\]\s*\n', '', new_content, flags=re.MULTILINE)
        new_content = re.sub(r'\n{3,}', '\n\n', new_content)

        if new_content != content:
            modified = True
            if apply_changes:
                write_file(fp, new_content)
            changed_files.append(fp)

        if modified:
            rel = fp.relative_to(VAULT)
            action = '[DEL]' if apply_changes else '[DRY]'
            print(f'  {action}  {rel}')

    print(f'\n--- 标签删除摘要 ---')
    print(f'删除标签: #{target_tag}')
    print(f'影响文件: {len(changed_files)} 个')
    if not apply_changes:
        print(f'\n[DRY-RUN] 使用 --apply 参数来真正执行')


# ══════════════════════════════════════════════
#  5. stats — 标签覆盖率统计
# ══════════════════════════════════════════════

def cmd_stats(args):
    # 文件夹维度统计
    folder_stats = defaultdict(lambda: {'total': 0, 'tagged': 0})

    for fp in iter_md_files():
        rel = fp.relative_to(VAULT)
        # 取顶层文件夹
        top_folder = rel.parts[0] if len(rel.parts) > 1 else '(root)'
        folder_stats[top_folder]['total'] += 1

        content = read_file(fp)
        if content is None:
            continue
        tags_info = extract_tags(content)
        if tags_info['frontmatter'] or tags_info['inline']:
            folder_stats[top_folder]['tagged'] += 1

    print(f'{"文件夹":<20} {"总文件":>6} {"已标注":>6} {"覆盖率":>8}')
    print('-' * 45)
    for folder in sorted(folder_stats.keys()):
        st = folder_stats[folder]
        pct = st['tagged'] / max(st['total'], 1) * 100
        bar = '#' * int(st['tagged'] / max(st['total'], 1) * 20) + '.' * (20 - int(st['tagged'] / max(st['total'], 1) * 20))
        print(f'{folder:<20} {st["total"]:>6} {st["tagged"]:>6} {pct:>7.1f}%  {bar}')

    total_files = sum(s['total'] for s in folder_stats.values())
    total_tagged = sum(s['tagged'] for s in folder_stats.values())
    print('-' * 45)
    print(f'{"总计":<20} {total_files:>6} {total_tagged:>6} {total_tagged/max(total_files,1)*100:>7.1f}%')

    # 标签类型分布
    fm_count = 0
    in_count = 0
    for fp in iter_md_files():
        content = read_file(fp)
        if content is None:
            continue
        tags_info = extract_tags(content)
        if tags_info['frontmatter']:
            fm_count += 1
        if tags_info['inline']:
            in_count += 1
    print(f'\n标签类型分布:')
    print(f'  frontmatter 标签: {fm_count} 个文件')
    print(f'  inline 标签:      {in_count} 个文件')


# ══════════════════════════════════════════════
#  CLI 入口
# ══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Obsidian 标签整理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest='command', help='子命令')

    # audit
    p_audit = sub.add_parser('audit', help='审计所有标签')

    # autotag
    p_auto = sub.add_parser('autotag', help='给无标签文件按文件夹补标签')
    p_auto.add_argument('--apply', action='store_true', help='真正写入文件（默认 dry-run）')

    # rename
    p_ren = sub.add_parser('rename', help='重命名标签')
    p_ren.add_argument('--from', dest='from_tag', required=True, help='旧标签名（可带 #）')
    p_ren.add_argument('--to', dest='to_tag', required=True, help='新标签名（可带 #）')
    p_ren.add_argument('--apply', action='store_true', help='真正写入文件（默认 dry-run）')

    # clean
    p_cln = sub.add_parser('clean', help='删除指定标签')
    p_cln.add_argument('--tag', required=True, help='要删除的标签名（可带 #）')
    p_cln.add_argument('--apply', action='store_true', help='真正写入文件（默认 dry-run）')

    # stats
    p_stats = sub.add_parser('stats', help='标签覆盖率统计')

    args = parser.parse_args()

    if args.command == 'audit':
        cmd_audit(args)
    elif args.command == 'autotag':
        cmd_autotag(args)
    elif args.command == 'rename':
        cmd_rename(args)
    elif args.command == 'clean':
        cmd_clean(args)
    elif args.command == 'stats':
        cmd_stats(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
