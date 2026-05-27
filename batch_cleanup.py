#!/usr/bin/env python3
"""
Obsidian 批量装修脚本 v2
用法:
  python batch_cleanup.py --dry-run   # 预览改动
  python batch_cleanup.py --apply     # 真正执行
"""

import os, re, sys
from pathlib import Path

VAULT = Path(__file__).parent.resolve()
SKIP_DIRS = {'.git', '.obsidian', '__pycache__', 'copilot', 'flowus_toolbox', 'flowus_api_docs'}
SKIP_FILES = {os.path.basename(__file__), 'tag_organizer.py',
              '_debug_test.py', '_debug_test2.py', '_debug_test3.py', '_sample_check.py'}

CATEGORY_TAGS = {
    "AI与工具":        ["AI", "工具", "科技"],
    "编程与机器人":      ["编程", "机器人", "STEM"],
    "公众号运营":       ["公众号运营", "自媒体"],
    "教育理念与观点":   ["教育", "理念", "育儿观"],
    "科学与其他":       ["科学", "科普"],
    "社会与评论":       ["社会", "评论", "时事"],
    "生活日常":         ["生活", "日常"],
    "数学":             ["数学", "奥数", "思维"],
    "随笔杂文":         ["随笔", "杂文"],
    "英语学习":         ["英语", "英语学习"],
    "育儿与亲子":       ["育儿", "亲子"],
    "语文":             ["语文", "大语文"],
    "资源推荐":         ["资源推荐", "书单"],
    "01核心理论":       ["英语启蒙", "Susan", "理论"],
    "02 zoom in":      ["英语启蒙", "Susan", "ZoomIn"],
    "03随机组句":       ["英语启蒙", "Susan", "随机组句"],
    "04低阶绘本讨论":    ["英语启蒙", "Susan", "绘本讨论"],
    "05自然拼读":       ["英语启蒙", "Susan", "自然拼读"],
    "06 susan句型":     ["英语启蒙", "Susan", "句型"],
    "07游戏闯关":       ["英语启蒙", "Susan", "游戏闯关"],
    "08susan中文直播":  ["英语启蒙", "Susan", "中文直播"],
    "09复述":           ["英语启蒙", "Susan", "复述"],
    "10正反向猜词":     ["英语启蒙", "Susan", "猜词"],
}


def strip_wechat_html_headers(text):
    """去掉公众号文章首行的CSS块和末尾的SVG/留言垃圾"""
    lines = text.split('\n')
    if lines and ('{ margin:' in lines[0] or 'font-family' in lines[0] or 'max-width:' in lines[0] or 'text-size-adjust' in lines[0]):
        lines = lines[1:]
    text = '\n'.join(lines)
    lines = text.split('\n')
    cut_idx = len(lines)
    for i in range(len(lines)-1, -1, -1):
        s = lines[i].strip()
        if 'data:image/svg+xml' in s or ('阅读' in s and '留言' in s):
            cut_idx = i
        elif s == '' and cut_idx == i+1:
            cut_idx = i
        else:
            break
    lines = lines[:cut_idx]
    while lines and lines[-1].strip() == '':
        lines.pop()
    while lines and 'mmbiz.qpic.cn' in lines[-1] and lines[-1].strip().startswith('!['):
        lines.pop()
    while lines and lines[-1].strip() == '':
        lines.pop()
    return '\n'.join(lines).strip()


def extract_title(text):
    lines = text.strip().split('\n')
    for line in lines:
        s = line.strip()
        if s and s != '===========' and not s.startswith('!') and not s.startswith('>') and not s.startswith('---'):
            return s
    return None


def extract_date(text):
    m = re.search(r'(\d{4}-\d{2}-\d{2})\s+\d{2}:\d{2}', text)
    return m.group(1) if m else None


def add_frontmatter(text, tags=None, title=None, date=None):
    if text.startswith('---'):
        return text, False
    fm = ['---']
    if title:
        t = title.strip().strip('*').replace('"', "'")
        fm.append(f'title: "{t}"')
    if date:
        fm.append(f'date: {date}')
    if tags:
        fm.append(f'tags: [{", ".join(tags)}]')
    fm.append('---')
    return '\n'.join(fm) + '\n\n' + text, True


def clean_excess(text):
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    return text


def process_file(filepath, dry_run=True):
    fname = os.path.basename(filepath)
    if fname in SKIP_FILES:
        return False
    rel = filepath.relative_to(VAULT)
    parts = list(rel.parts)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    except Exception as e:
        print(f"  [ERR] 读失败 {rel}: {e}")
        return False
    if not text.strip():
        return False

    original = text
    is_yueda = '月大微信公众号' in parts
    is_susan = 'susan教英语' in parts
    # 排除月大下的语文
    is_yuwen = '语文' in parts and '月大微信公众号' not in str(rel)
    is_oxford = '牛津自然拼读2' in parts
    is_zhishi = '02-知识库' in parts

    if is_yueda:
        text = strip_wechat_html_headers(text)

    title = extract_title(text)
    date = extract_date(text)

    tags = []
    if is_yueda:
        tags = ['微信公众号']
    elif is_susan:
        tags = ['英语启蒙', 'Susan']
    elif is_yuwen:
        tags = ['语文', '课文笔记']
    elif is_oxford:
        tags = ['自然拼读', '英语']
    elif is_zhishi:
        tags = ['知识库']

    for p in parts:
        if p in CATEGORY_TAGS:
            for t in CATEGORY_TAGS[p]:
                if t not in tags:
                    tags.append(t)

    text, fm_added = add_frontmatter(text, tags=tags, title=title, date=date)
    text = clean_excess(text)
    text = text.strip() + '\n'

    if text == original:
        return False

    if dry_run:
        print(f"  [改] {rel}")
        return True
    else:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"  [写] {rel}")
        return True


def main():
    dry_run = '--dry-run' in sys.argv
    apply = '--apply' in sys.argv
    if not dry_run and not apply:
        print("用法: python batch_cleanup.py --dry-run  # 预览\n      python batch_cleanup.py --apply    # 执行")
        return
    mode = "执行写操作" if apply else "预览模式（不写文件）"
    print(f"{'='*50}\n  批量装修: {mode}\n{'='*50}")
    total = modified = 0
    for root, dirs, files in os.walk(VAULT):
        rel_root = os.path.relpath(root, VAULT)
        if any(skip in rel_root.replace('\\','/').split('/') for skip in SKIP_DIRS):
            continue
        for f in files:
            if not f.endswith('.md') or f in SKIP_FILES:
                continue
            fp = Path(os.path.join(root, f))
            total += 1
            if process_file(fp, dry_run=dry_run):
                modified += 1
    print(f"\n总计: {total} 文件 | 需修改: {modified} 文件")
    if dry_run and modified:
        print("运行 python batch_cleanup.py --apply 来应用")


if __name__ == '__main__':
    main()
