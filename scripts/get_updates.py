"""
Adds the latest course files to your copy, without overwriting your work: python scripts/get_updates.py
If an update changes the same lines as you did, nothing is changed. Add --keep-mine to keep your version of those lines.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COURSE = 'https://github.com/emory-courses/nlp-essentials.git'
BRANCH = 'main'


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(['git', '-c', 'core.quotepath=off', *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')


def lines(*args: str) -> list[str]:
    return git(*args).stdout.splitlines()


def merging() -> bool:
    return git('rev-parse', '--quiet', '--verify', 'MERGE_HEAD').returncode == 0


def stop(message: str, files: list[str] = (), advice: str = '') -> None:
    sys.exit('\n'.join([message, *(f'  {file}' for file in files), '', f'Nothing was changed. {advice}'.strip()]))


def update(keep_mine: bool) -> None:
    if 'emory-courses/' in git('remote', 'get-url', 'origin').stdout:
        stop('This folder is the course repository, not your own copy. Run python scripts/check_setup.py to fix it.')
    if not git('config', 'pull.rebase').stdout.strip():
        git('config', 'pull.rebase', 'false')  # lets "Sync Changes" combine new commits here and on GitHub
    if merging():
        stop('An earlier merge is not finished. Ask an instructor for help.')
    if changed := lines('diff', '--name-only', 'HEAD'):
        stop('Commit your changes to these files first, then get the updates again:', changed)

    print('Checking for course updates ...', flush=True)
    fetched = git('fetch', '--quiet', COURSE, BRANCH)
    if fetched.returncode:
        stop(f'Could not download the updates: {fetched.stderr.strip()}')
    if git('merge-base', '--is-ancestor', 'FETCH_HEAD', 'HEAD').returncode == 0:
        print('You already have the latest course files.')
        return

    added = lines('diff', '--name-only', '--no-renames', '--diff-filter=A', 'HEAD', 'FETCH_HEAD')
    if clash := [file for file in added if (ROOT / file).exists()]:
        stop('The course added files with the same names as these files of yours:', clash, 'Rename your files, then get the updates again.')

    before = git('rev-parse', 'HEAD').stdout.strip()
    merged = git('merge', '--ff', '--no-edit', *(['-X', 'ours'] if keep_mine else []), 'FETCH_HEAD')
    if merged.returncode:
        conflicts = lines('diff', '--name-only', '--diff-filter=U')
        if merging() and git('merge', '--abort').returncode:
            sys.exit('The update failed and could not be undone. Ask an instructor for help before you continue.')
        if conflicts:
            stop('You and the course both changed the same part of these files:', conflicts, 'See "Conflicts" on the Course Updates page for what to do next.')
        stop(f'Could not add the updates: {merged.stderr.strip() or merged.stdout.strip()}')

    print('These course files were updated:')
    for file in lines('diff', '--name-only', before, 'HEAD'): print(f'  {file}')
    print('\nClick "Sync Changes" in VS Code to save the updates to your GitHub repository.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Add the latest course files to your copy of the course repository.')
    parser.add_argument('--keep-mine', action='store_true', help='where you and the course changed the same lines, keep yours')
    try:
        update(parser.parse_args().keep_mine)
    except OSError as e:
        sys.exit(f'Could not run Git: {e}')
