import React, {useState} from 'react';
import data from '../../data/clusters.json';
import Steps from '../Steps';
import styles from './styles.module.css';

// Shows k-means on 18 words, drawn as points: in each round, every word joins the group of the
// closest center, and then every center moves to the average of its group. Two buttons choose the
// first centers. The numbers come from src/data/clusters.json, which scripts/cluster_data.py builds.
const WIDTH = 580, HEIGHT = 470, SCALE = 440;
const px = ([x, y]) => [270 + x * SCALE, 265 - y * SCALE];
const GROUPS = [styles.first, styles.second, styles.third];
const LEFT = ['tiger', 'angry', 'sad', 'glad', 'purple', 'green', 'red', 'dog', 'cow']; // labels on the left, so that none overlap

// Every group has its own shape as well, so that the groups do not depend on the color alone
function Shape({group, x, y, size}) {
  if (group === 1) return <rect x={x - size * 0.9} y={y - size * 0.9} width={size * 1.8} height={size * 1.8} />;
  if (group === 2) return <path d={`M${x} ${y - size * 1.2}L${x + size * 1.2} ${y + size}H${x - size * 1.2}z`} />;
  return <circle cx={x} cy={y} r={size} />;
}

// The start, then two views for each round, and a last one in which nothing changes anymore
function views({start, rounds}) {
  let centers = start.map((word) => data.points[data.words.indexOf(word)]);
  let groups = data.words.map(() => null);
  const result = [{centers, groups, text: `Start: “${start[0]}”, “${start[1]}” and “${start[2]}” are the first centers.`}];
  rounds.forEach((round, i) => {
    const changed = round.groups.map((group, j) => i > 0 && group !== groups[j]);
    const count = changed.filter(Boolean).length;
    const text = i === 0 ? 'every word joins the group of the closest center.' : `${count} ${count === 1 ? 'word is' : 'words are'} closer to another center, and ${count === 1 ? 'changes its' : 'change their'} group.`;
    result.push({centers, groups: round.groups, changed, text: `Round ${i + 1}: ${text}`});
    result.push({centers: round.centers, before: centers, groups: round.groups, text: `Round ${i + 1}: every center moves to the average of its group.`});
    ({centers, groups} = round);
  });
  result.push({centers, groups, text: `Round ${rounds.length + 1}: no word changes its group, so the centers stay where they are.`});
  return result;
}

function Drawing({view}) {
  return (
    <div className={styles.drawing}>
      <div className={styles.text} aria-live="polite">{view.text}</div>
      <svg className={styles.plot} viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={view.text}>
        {view.before && view.before.map((center, i) => {
          const [[x1, y1], [x2, y2]] = [px(center), px(view.centers[i])];
          return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} className={`${styles.move} ${GROUPS[i]}`} />;
        })}
        {data.words.map((word, i) => {
          const [x, y] = px(data.points[i]);
          const left = LEFT.includes(word);
          return (
            <g key={word} className={GROUPS[view.groups[i]] ?? styles.none}>
              {view.changed?.[i] && <circle cx={x} cy={y} r="11" className={styles.changed} />}
              <Shape group={view.groups[i]} x={x} y={y} size={5} />
              <text x={x + (left ? -13 : 13)} y={y + 4} textAnchor={left ? 'end' : 'start'} className={styles.word}>{word}</text>
            </g>
          );
        })}
        {view.centers.map((center, i) => {
          const [x, y] = px(center);
          return <g key={i} className={`${styles.center} ${GROUPS[i]}`}><Shape group={i} x={x} y={y} size={11} /></g>;
        })}
      </svg>
    </div>
  );
}

const LEGEND = (
  <>
    <span>large shape: center of a group</span>
    <span>small shape: word</span>
    <span>dashed line: how a center has moved</span>
    <span>ring: the word has changed its group</span>
  </>
);

export default function ClusterSteps() {
  const [run, setRun] = useState(0);
  const steps = views(data.runs[run]);
  return (
    <>
      <div className={styles.starts}>
        {data.runs.map(({start}, i) => (
          <button key={i} type="button" aria-pressed={i === run} className={`button button--sm ${i === run ? 'button--primary' : 'button--secondary'}`} onClick={() => setRun(i)}>Start {i + 1}: {start.join(', ')}</button>
        ))}
      </div>
      <Steps key={run} count={steps.length} name="View" legend={LEGEND}>{(index) => <Drawing view={steps[index]} />}</Steps>
    </>
  );
}
