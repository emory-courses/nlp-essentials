"""
Reports whether your computer is set up for this course: python scripts/check_setup.py
"""
import subprocess
import sys


def git(*args: str) -> str:
    try:
        return subprocess.run(['git', *args], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ''


version = f'{sys.version_info.major}.{sys.version_info.minor}'
origin = git('remote', 'get-url', 'origin')
has_git = bool(git('--version'))
own = 'https://github.com/USERNAME/nlp-essentials.git'

# (what is checked, whether it passed, what is wrong, what to do)
checks = [
    ('Git', has_git, 'Git was not found.', [
        'Install it from https://git-scm.com/downloads, then restart VS Code.',
    ]),
    ('Python 3.15', sys.version_info[:2] == (3, 15), f'This terminal is using Python {version}.', [
        '1. Install Python 3.15 from https://www.python.org/downloads/ and restart VS Code.',
        '2. Open the Command Palette and run "Python: Create Environment". Select "Venv",',
        '   choose to delete and recreate it if asked, and select Python 3.15.',
        '3. Open a new terminal.',
    ]),
    ('Git name', git('config', 'user.name'), 'Git does not know your name.', [
        'Run this, with your own name:',
        '    git config --global user.name "Your Name"',
    ]),
    ('Git email', git('config', 'user.email'), 'Git does not know your email.', [
        'Run this, with your own email:',
        '    git config --global user.email "you@emory.edu"',
    ]),
    ('Your repository', origin and 'emory-courses/' not in origin,
     'This folder is a copy of the course repository, so you cannot submit from it.' if origin
     else 'This folder is not connected to a repository on GitHub.', [
        '1. If you have not made your own copy, follow the "Git" section of Course Setup.',
        '2. Run this, replacing USERNAME with your GitHub username:',
        f'    git remote {"set-url" if origin else "add"} origin {own}',
    ]),
]

if not has_git:
    checks = checks[:2]  # the other checks need Git

for name, ok, problem, steps in checks:
    if ok:
        print(f'[OK]   {name}')
    else:
        print(f'[FIX]  {name}: {problem}')
        for step in steps:
            print(f'         {step}')

if origin and 'emory-courses/' not in origin and not git('config', 'pull.rebase'):
    git('config', 'pull.rebase', 'false')  # lets "Sync Changes" combine new commits here and on GitHub

passed = all(ok for _, ok, _, _ in checks)
print('\nYou are all set.' if passed else '\nAfter fixing the lines marked [FIX], run this check again.')
sys.exit(0 if passed else 1)
