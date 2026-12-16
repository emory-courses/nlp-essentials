import React from 'react';
import data from '../../data/benchmarks.json';
import {GROUP_COLORS} from '../BarChart';
import styles from './styles.module.css';

// A scatter chart of release date (x) against score (y) with one dot per model,
// colored by organization. `name` picks a data set from src/data/benchmarks.json,
// which scripts/benchmark_data.py builds from Epoch AI's data.
const COLORS = GROUP_COLORS;
const LABELED = ['OpenAI', 'Anthropic', 'Google']; // the three organizations shown; the best model of each is listed under the chart
const W = 720, H = 400, LEFT = 52, RIGHT = 16, TOP = 12, BOTTOM = 40;
const DAY = 86400000;

const time = (date) => new Date(date).getTime();
const monthName = (t) => new Date(t).toLocaleDateString('en-US', {month: 'short', year: '2-digit', timeZone: 'UTC'});

function niceTicks(lo, hi, count = 5) {
  const raw = (hi - lo) / count;
  const step = [1, 2, 5, 10, 20, 25, 50].find((s) => s >= raw) || 100;
  const ticks = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) ticks.push(v);
  return ticks;
}

function monthTicks(lo, hi) {
  const ticks = [];
  const d = new Date(lo);
  let t = Date.UTC(d.getUTCFullYear(), Math.ceil(d.getUTCMonth() / 3) * 3, 1);
  for (; t <= hi; ) {
    ticks.push(t);
    const n = new Date(t);
    t = Date.UTC(n.getUTCFullYear(), n.getUTCMonth() + 3, 1);
  }
  return ticks;
}

export default function ScatterChart({name, start, scale = 1, unit = '', yLabel}) {
  const points = data[name]
    .filter((p) => !start || p.date >= start)
    .map((p) => ({...p, t: time(p.date), v: p.value * scale}));
  const t0 = Math.min(...points.map((p) => p.t)) - 10 * DAY;
  const t1 = Math.max(...points.map((p) => p.t)) + 20 * DAY;
  const lo = Math.min(...points.map((p) => p.v));
  const hi = Math.max(...points.map((p) => p.v));
  const pad = (hi - lo) * 0.06;
  const y0 = scale === 100 ? Math.max(0, Math.floor((lo - pad) / 10) * 10) : lo - pad;
  const y1 = scale === 100 ? Math.min(100, hi + pad) : hi + pad;
  const x = (t) => LEFT + ((t - t0) / (t1 - t0)) * (W - LEFT - RIGHT);
  const y = (v) => TOP + (1 - (v - y0) / (y1 - y0)) * (H - TOP - BOTTOM);
  const best = LABELED.map((org) => points.filter((p) => p.org === org).sort((a, b) => b.v - a.v)[0]).filter(Boolean);
  const orgs = LABELED.filter((org) => points.some((p) => p.org === org));

  return (
    <figure className={styles.chart}>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${yLabel} by release date`}>
        {niceTicks(y0, y1).filter((v) => !(unit === '%' && v >= 100)).map((v) => (
          <g key={v}>
            <line x1={LEFT} x2={W - RIGHT} y1={y(v)} y2={y(v)} className={styles.grid} />
            <text x={LEFT - 8} y={y(v)} className={styles.tick} textAnchor="end" dominantBaseline="middle">
              {v}{unit}
            </text>
          </g>
        ))}
        {monthTicks(t0, t1).map((t) => (
          <text key={t} x={x(t)} y={H - BOTTOM + 18} className={styles.tick} textAnchor="middle">
            {monthName(t)}
          </text>
        ))}
        <text x={(LEFT + W - RIGHT) / 2} y={H - 6} className={styles.axis} textAnchor="middle">Release date</text>
        <text transform={`translate(14 ${(TOP + H - BOTTOM) / 2}) rotate(-90)`} className={styles.axis} textAnchor="middle">
          {yLabel}
        </text>
        <line x1={LEFT} x2={W - RIGHT} y1={y(hi)} y2={y(hi)} className={styles.max} />
        <text x={LEFT + 6} y={y(hi) - 5} className={styles.maxLabel}>
          Highest: {Math.round(hi * 10) / 10}{unit}
        </text>
        {points.map((p) => (
          <circle key={p.model} cx={x(p.t)} cy={y(p.v)} r={4.5} fill={COLORS[p.org]} fillOpacity={0.75} className={styles.dot}>
            <title>{`${p.model}: ${Math.round(p.v * 10) / 10}${unit} (${p.date})`}</title>
          </circle>
        ))}
      </svg>
      <figcaption className={styles.legend}>
        {orgs.map((g) => (
          <span key={g} className={styles.key}>
            <span className={styles.swatch} style={{background: COLORS[g]}} />
            {g}
          </span>
        ))}
        <span>{points.length} models</span>
      </figcaption>
      <figcaption className={styles.best}>
        Highest score:{' '}
        {best
          .sort((a, b) => b.v - a.v)
          .map((p) => (
            <span key={p.model} className={styles.top} style={{color: COLORS[p.org]}}>
              {p.model} ({Math.round(p.v * 10) / 10}{unit})
            </span>
          ))}
      </figcaption>
    </figure>
  );
}
