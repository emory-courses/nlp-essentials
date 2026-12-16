"""Build the data behind the benchmark charts in the Model Comparisons page.

The scores come from Epoch AI (https://epoch.ai/data), licensed CC BY 4.0. Each model
keeps its best score on a benchmark. Run from the repository root to refresh the data:

    python scripts/benchmark_data.py
"""
import csv
import io
import json
import subprocess
from pathlib import Path

URL = 'https://epoch.ai/data/'
OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'benchmarks.json'
ORGS = {'OpenAI': 'OpenAI', 'Anthropic': 'Anthropic', 'Google DeepMind': 'Google'}  # other organizations are left out
BENCHMARKS = {'coding': 'FrontierCode', 'knowledge': 'GPQA diamond', 'puzzle': 'ARC-AGI-2'}


def table(name: str) -> list[dict]:
    # curl uses the system certificates, which Python on macOS may not have.
    text = subprocess.run(['curl', '-sSfL', URL + name], check=True, capture_output=True, text=True).stdout
    return list(csv.DictReader(io.StringIO(text)))


def point(model: str, date: str, value: float, org: str) -> dict:
    return {'model': model, 'date': date, 'value': round(value, 4), 'org': ORGS[org]}


def main():
    scores = table('eci_scores.csv')
    org = {r['Model']: r['Organization'] for r in scores}
    data = {'eci': [point(r['Display name'], r['date'], float(r['eci']), r['Organization']) for r in scores if r['Organization'] in ORGS]}

    rows = table('processed_data_for_eci.csv')
    for key, benchmark in BENCHMARKS.items():
        best = {}
        for r in rows:
            if r['benchmark'] != benchmark:
                continue
            value = float(r['performance'])
            if r['Model'] not in best or value > best[r['Model']][0]:
                best[r['Model']] = (value, r['date'])
        data[key] = [point(m, d, v, org[m]) for m, (v, d) in best.items() if org.get(m) in ORGS]

    for points in data.values():
        points.sort(key=lambda p: p['date'])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8')
    print({k: len(v) for k, v in data.items()}, '->', OUT.relative_to(OUT.parents[3]))


if __name__ == '__main__':
    main()
