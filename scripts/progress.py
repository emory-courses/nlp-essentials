"""Show how far the revision of the book has come.

Each page can carry a `status` line in its front matter:

    status: in-progress    (you have started revising the page)
    status: done           (you have finished the page)

A page without it counts as to do. Run from the repository root:

    python scripts/progress.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
SYMBOL = {'done': '✓', 'in-progress': '…', 'todo': '○'}


def status(page: Path) -> str:
    text = page.read_text(encoding='utf-8')
    front = re.match(r'---\n(.*?)\n---', text, re.S)
    found = re.search(r'^status:\s*(\S+)', front.group(1), re.M) if front else None
    value = found.group(1) if found else 'todo'
    return value if value in SYMBOL else 'todo'


def chapters():
    """Chapters and their pages, in the order of the sidebar."""
    result = []
    for line in (ROOT / 'website' / 'sidebars.js').read_text(encoding='utf-8').splitlines():
        label = re.match(r"\s*label:\s*'(.+)',?$", line)
        page = re.match(r"\s*'([\w\-/]+)',?$", line)
        if label:
            result.append((label.group(1), []))
        elif page and result and (DOCS / f'{page.group(1)}.md').exists():
            result[-1][1].append(DOCS / f'{page.group(1)}.md')
    return result


def main():
    total = {'done': 0, 'in-progress': 0, 'todo': 0}
    for name, pages in chapters():
        states = [(p.stem, status(p)) for p in pages]
        count = {s: sum(1 for _, v in states if v == s) for s in total}
        for s in total:
            total[s] += count[s]
        print(f'{name}: {count["done"]}/{len(states)} done, {count["in-progress"]} in progress')
        print('  ' + '   '.join(f'{SYMBOL[v]} {n}' for n, v in states))
    pages = sum(total.values())
    print(f'\nTotal: {total["done"]}/{pages} done, {total["in-progress"]} in progress, {total["todo"]} to do')


if __name__ == '__main__':
    main()
