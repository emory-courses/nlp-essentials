import React from 'react';
import styles from './styles.module.css';

// A horizontal bar chart. `data` is a list of {label, value, group, note}; bars are
// sorted from highest to lowest and colored by `group` (for example, the provider).
// `format` turns a value into the text shown at the end of the bar.
export const GROUP_COLORS = {
  OpenAI: '#10a37f',
  Anthropic: '#d97757',
  Google: '#4285f4',
};

export default function BarChart({data, min = 0, max, unit = '', format}) {
  const rows = [...data].sort((a, b) => b.value - a.value);
  const top = max ?? Math.max(...rows.map((r) => r.value));
  const groups = [...new Set(rows.map((r) => r.group))];
  const show = format || ((v) => `${v}${unit}`);
  return (
    <figure className={styles.chart}>
      <ul className={styles.rows}>
        {rows.map((r) => (
          <li key={r.label} className={styles.row}>
            <span className={styles.label}>{r.label}</span>
            <span className={styles.track}>
              <span
                className={styles.bar}
                style={{width: `${((r.value - min) / (top - min)) * 100}%`, background: GROUP_COLORS[r.group] || '#888'}}
              />
            </span>
            <span className={styles.value}>
              {show(r.value)}
              {r.note ? <span className={styles.note}> {r.note}</span> : null}
            </span>
          </li>
        ))}
      </ul>
      <figcaption className={styles.legend}>
        {min > 0 ? <span>Bars start at {show(min)}.</span> : null}
        {groups.map((g) => (
          <span key={g} className={styles.key}>
            <span className={styles.swatch} style={{background: GROUP_COLORS[g] || '#888'}} />
            {g}
          </span>
        ))}
      </figcaption>
    </figure>
  );
}
