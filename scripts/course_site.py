"""
Runs the course site on your computer and saves your quiz answers: python scripts/course_site.py
Uses only the standard library. Press Ctrl+C to stop.
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / '.site'  # downloaded copy of the course site
ASSIGNMENTS = ROOT / 'assignments'  # the answers to a quiz are saved in the folder of its homework
BASE = '/nlp-essentials/'
COURSE = 'https://github.com/emory-courses/nlp-essentials.git'
BRANCH = 'gh-pages'  # branch where the built site is published
HOMEWORK = re.compile(r'hw\d+')
QUESTION = re.compile(r'Q\d+')
LOCK = Lock()


def git(*args: str) -> bytes:
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True).stdout


def update_site() -> None:
    """Downloads the latest published site, or keeps the current copy if that fails."""
    version_file = SITE / '.version'
    try:
        print('Checking for the latest course pages ...', flush=True)
        git('fetch', '--quiet', COURSE, BRANCH)
        version = git('rev-parse', 'FETCH_HEAD').decode().strip()
        if version_file.exists() and version_file.read_text() == version:
            return

        new = ROOT / '.site.new'
        shutil.rmtree(new, ignore_errors=True)
        with tarfile.open(fileobj=io.BytesIO(git('archive', '--format=tar', version))) as tar:
            tar.extractall(new, filter='data')
        (new / '.version').write_text(version)
        shutil.rmtree(SITE, ignore_errors=True)
        new.rename(SITE)
    except (OSError, subprocess.CalledProcessError) as e:
        reason = e.stderr.decode().strip() if isinstance(e, subprocess.CalledProcessError) else e
        if not SITE.exists():
            sys.exit(f'Could not download the course site: {reason}')
        print(f'Could not update, so the previous copy is shown: {reason}')


def read_answers(file: Path, hw: str) -> dict:
    if not file.exists():
        return {'homework': hw, 'answers': {}}
    data = json.loads(file.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or 'homework' not in data or not isinstance(data.get('answers'), dict):
        raise ValueError('no "homework" or "answers" field')
    return data


def write_answers(file: Path, data: dict) -> None:
    order = lambda item: [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', item[0])]
    answers = dict(sorted(data['answers'].items(), key=order))
    text = json.dumps({'homework': data['homework'], 'answers': answers}, indent=2, ensure_ascii=False)
    file.parent.mkdir(parents=True, exist_ok=True)
    temp = file.with_suffix('.tmp')
    temp.write_text(f'{text}\n', encoding='utf-8', newline='\n')
    temp.replace(file)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass  # keeps the terminal quiet

    def translate_path(self, path: str) -> str:
        path = urlsplit(path).path
        return super().translate_path('/' + path.removeprefix(BASE))

    def send_head(self):
        path = urlsplit(self.path).path
        if not path.startswith(BASE):
            self.send_response(302)
            self.send_header('Location', BASE)
            self.end_headers()
            return None
        return super().send_head()

    def do_GET(self) -> None:
        if urlsplit(self.path).path == f'{BASE}__quiz':
            self.quiz()
        else:
            super().do_GET()

    def do_POST(self) -> None:
        if urlsplit(self.path).path == f'{BASE}__quiz':
            self.quiz()
        else:
            self.send_error(404)

    def reply(self, status: int, body: dict) -> None:
        content = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)

    def from_this_site(self) -> bool:
        """Blocks other websites open in the same browser from reading or changing answers."""
        host = self.headers.get('Host', '')
        origin = self.headers.get('Origin')
        return (host.split(':')[0] in ('localhost', '127.0.0.1')
                and self.headers.get('Sec-Fetch-Site') != 'cross-site'
                and (origin is None or urlsplit(origin).netloc == host))

    def quiz(self) -> None:
        if not self.from_this_site():
            return self.reply(403, {'error': 'Request from another site'})
        hw = parse_qs(urlsplit(self.path).query).get('hw', [''])[0]
        if not HOMEWORK.fullmatch(hw):
            return self.reply(400, {'error': 'Invalid homework'})

        update = None
        if self.command == 'POST':
            try:
                update = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
                if not (QUESTION.fullmatch(update['id']) and isinstance(update['answer'], str)):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.reply(400, {'error': 'Invalid answer'})

        file = ASSIGNMENTS / hw / 'quiz.json'
        with LOCK:
            try:
                data = read_answers(file, hw)
            except ValueError as e:  # never overwrites a file that cannot be read
                return self.reply(500, {'error': f'assignments/{hw}/quiz.json is not valid ({e}). Fix it, then reload.'})
            if update:
                data['answers'][update['id']] = update['answer']
                write_answers(file, data)
        self.reply(200, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the course site on your computer.')
    parser.add_argument('--port', type=int, default=3000)
    parser.add_argument('--site', type=Path, help='serve this built site instead of downloading it')
    parser.add_argument('--no-open', action='store_true', help='do not open the browser')
    args = parser.parse_args()

    if args.site is None:
        update_site()
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(Handler, directory=str(args.site or SITE)))
    except OSError:
        sys.exit(f'Port {args.port} is in use. Is the course site already running?')

    url = f'http://localhost:{args.port}{BASE}'
    print(f'The course site is running at {url}\nPress Ctrl+C to stop.', flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
