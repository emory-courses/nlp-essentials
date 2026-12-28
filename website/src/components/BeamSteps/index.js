import React from 'react';
import data from '../../data/beam.json';
import Steps from '../Steps';
import styles from './styles.module.css';

// Shows a beam search one step at a time: the beam on the left, its best candidates on the
// right, and a line from each sequence to the candidates that extend it. The steps come from
// src/data/beam.json, which scripts/beam_data.py builds with the model of the page.
const W = 900, LEFT = 340, RIGHT = 430, ROW = 46, GAP = 12, TOP = 34;
const top = (i) => TOP + i * (ROW + GAP);
const number = (v) => (v === 1 ? '1' : String(Number(v.toPrecision(3))).includes('e') ? v.toFixed(7) : v.toPrecision(3));
const score = (v) => v.toFixed(2).replace('-', '−');

function Box({x, y, width, words, isNew, detail, kept}) {
  const last = words.length - 1;
  return (
    <g className={kept ? styles.kept : styles.dropped}>
      <rect x={x + 1} y={y} width={width - 2} height={ROW} rx="8" />
      <text x={x + 14} y={y + 19} className={styles.words}>
        {words.slice(0, isNew ? last : undefined).join(' ')}
        {isNew && <tspan className={styles.newWord}> {words[last]}</tspan>}
      </text>
      <text x={x + 14} y={y + 37} className={styles.detail}>{detail}</text>
    </g>
  );
}

function Drawing({index}) {
  const {k, steps} = data;
  const {beam, count, candidates} = steps[index];
  const height = top(candidates.length) + 14;
  const right = W - RIGHT;
  const more = count - candidates.length;
  const kept = candidates.slice(0, k).map((c) => c.words.join(' ')).join('; ');

  return (
    <svg className={styles.drawing} viewBox={`0 0 ${W} ${height}`} role="img" aria-label={`Step ${index + 1}: of ${count} candidates, the beam keeps: ${kept}`}>
      <text x={LEFT / 2} y="20" className={styles.head}>beam before the step</text>
      <text x={right + RIGHT / 2} y="20" className={styles.head}>{count} candidates</text>
      {candidates.map((c, i) => {
        const y1 = top(c.parent) + ROW / 2, y2 = top(i) + ROW / 2, mid = (LEFT + right) / 2;
        return <path key={i} d={`M${LEFT} ${y1}C${mid} ${y1} ${mid} ${y2} ${right} ${y2}`} className={i < k ? styles.keptLine : styles.droppedLine} />;
      })}
      {beam.map((b, i) => (
        <Box key={i} x={0} y={top(i)} width={LEFT} words={b.words} kept detail={`probability ${number(Math.exp(b.score))}, score ${score(b.score)}`} />
      ))}
      {candidates.map((c, i) => (
        <Box key={i} x={right} y={top(i)} width={RIGHT} words={c.words} isNew={c.next !== null} kept={i < k}
          detail={c.next === null
            ? `complete: ${number(Math.exp(c.score))}, score ${score(c.score)}`
            : `${number(Math.exp(beam[c.parent].score))} × ${number(c.next)} = ${number(Math.exp(c.score))}, score ${score(c.score)}`} />
      ))}
      <text x={right + RIGHT / 2} y={height - 4} className={styles.head}>… and {more} more, all dropped</text>
    </svg>
  );
}

const LEGEND = (
  <>
    <span className={styles.key}><span className={styles.keptSwatch} /> kept in the beam</span>
    <span className={styles.key}><span className={styles.droppedSwatch} /> dropped</span>
  </>
);

export default function BeamSteps() {
  return <Steps count={data.steps.length} legend={LEGEND}>{(index) => <Drawing index={index} />}</Steps>;
}
