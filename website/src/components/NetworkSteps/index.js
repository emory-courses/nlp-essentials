import React from 'react';
import data from '../../data/network.json';
import Steps from '../Steps';
import styles from './styles.module.css';

// Shows one training step of a network with a hidden layer: the numbers go forward from the
// words to the classes, and the error goes back. The numbers come from src/data/network.json,
// which scripts/network_data.py builds with the code of the page.
const W = 760, H = 400, R = 21;
const X = {word: 130, unit: 380, output: 600};
const word = (i) => ({x: X.word, y: 62 + i * 60});
const unit = (i) => ({x: X.unit, y: 102 + i * 110});
const output = (i) => ({x: X.output, y: 152 + i * 120});
const CLASSES = ['positive', 'negative'];
const [START, ONE, END] = data.states;
const show = (v, sign = false) => {
  const digits = Math.abs(v).toFixed(2);
  return `${Number(digits) === 0 ? '' : v < 0 ? '−' : sign ? '+' : ''}${digits}`;
};

// `level` is how far the numbers have come (1: words, 2: hidden units, 3: classes), and `back`
// how far the error has come back (1: classes, 2: hidden units, 3: words).
const VIEWS = [
  {title: 'Input layer', state: START, level: 1, text: `Each word of “${data.sentence}” gets a 1. The word “hate” is not in the sentence, so it gets a 0.`},
  {title: 'Hidden layer', state: START, level: 2, text: `Each unit adds up its weights from the words with a 1. The sum of unit 2 is negative (${show(START.sums[1])}), so relu replaces it with 0.`},
  {title: 'Output layer', state: START, level: 3, text: `Each class adds up the hidden units, multiplied by their weights. Softmax turns both scores into probabilities. The network says positive (${show(START.probs[0])}), but the sentence is negative.`},
  {title: 'Error', state: START, level: 3, back: 1, text: 'The error is the probability minus the right answer, which is 0 for positive and 1 for negative. Positive is too high, and negative is too low.'},
  {title: 'Back to the hidden layer', state: START, level: 3, back: 2, text: 'The error goes back through the same weights. Units 1 and 3 get a positive error, so they should become smaller. Unit 2 was 0, so it gets no error.'},
  {title: 'Back to the words', state: START, level: 3, back: 3, text: 'Units 1 and 3 pass their errors on to their weights from the words with a 1. This sentence does not change the weights of “hate” or of unit 2.'},
  {title: 'After one step', state: ONE, level: 3, text: `The other three sentences send back their errors too, and every weight moves a little against the average of these errors. For our sentence, positive drops from ${show(START.probs[0])} to ${show(ONE.probs[0])}.`},
  {title: 'After 1,000 steps', state: END, level: 3, text: `All four sentences are right now. The probability of positive is ${data.sentences.map((s, i) => `${i === data.sentences.length - 1 ? 'and ' : ''}${show(END.positive[i])} for “${s}”`).join(', ')}.`},
];

function Line({from, to, weight, active, error}) {
  const dx = to.x - from.x, dy = to.y - from.y, length = Math.hypot(dx, dy);
  const [ux, uy] = [(dx / length) * (R + 3), (dy / length) * (R + 3)];
  const ends = [from.x + ux, from.y + uy, to.x - ux, to.y - uy];
  const [x1, y1, x2, y2] = error ? [ends[2], ends[3], ends[0], ends[1]] : ends;
  const kind = error ? styles.errorLine : weight < 0 ? styles.negativeLine : styles.positiveLine;
  return <line x1={x1} y1={y1} x2={x2} y2={y2} className={`${kind} ${active || error ? '' : styles.faint}`} strokeWidth={error ? 2.5 : 0.7 + 1.5 * Math.abs(weight)} markerEnd={error ? 'url(#network-error)' : undefined} />;
}

function Node({at, value, on, error}) {
  return (
    <g>
      <circle cx={at.x} cy={at.y} r={R} className={error ? styles.errorNode : on ? styles.onNode : styles.offNode} />
      <text x={at.x} y={at.y + 5} className={styles.value}>{value}</text>
    </g>
  );
}

function Drawing({index}) {
  const {title, state, level, back = 0, text} = VIEWS[index];
  const {A, B, sums, hidden, scores, probs, error, shares} = state;
  const lines = [];
  data.words.forEach((_, i) => hidden.forEach((h, j) => {
    const carries = data.input[i] > 0;
    lines.push({key: `a${i}${j}`, from: word(i), to: unit(j), weight: A[i][j], active: !back && level >= 2 && carries, error: back === 3 && carries && shares[j] !== 0});
  }));
  hidden.forEach((h, j) => CLASSES.forEach((_, k) => {
    lines.push({key: `b${j}${k}`, from: unit(j), to: output(k), weight: B[j][k], active: !back && level >= 3 && h > 0, error: back === 2 && h > 0});
  }));
  lines.sort((a, b) => Number(a.active || a.error) - Number(b.active || b.error));

  return (
    <div className={styles.frame}>
      <svg className={styles.drawing} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${title}: ${text}`}>
        <defs>
          <marker id="network-error" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" className={styles.arrow} /></marker>
        </defs>
        <text x={X.word} y="20" className={styles.head}>input layer</text>
        <text x={(X.word + X.unit) / 2} y="20" className={styles.matrix}>weights A</text>
        <text x={X.unit} y="20" className={styles.head}>hidden layer</text>
        <text x={(X.unit + X.output) / 2} y="20" className={styles.matrix}>weights B</text>
        <text x={X.output} y="20" className={styles.head}>output layer</text>
        {lines.map(({key, ...line}) => <Line key={key} {...line} />)}
        {data.words.map((name, i) => (
          <g key={name}>
            <text x={X.word - R - 12} y={word(i).y + 5} className={styles.name}>{name}</text>
            <Node at={word(i)} value={data.input[i]} on={data.input[i] > 0} />
          </g>
        ))}
        {hidden.map((h, j) => (
          <g key={j}>
            <text x={X.unit} y={unit(j).y - R - 8} className={styles.note}>unit {j + 1}</text>
            <Node at={unit(j)} value={level >= 2 ? (h > 0 ? show(h) : '0') : ''} on={level >= 2 && h > 0} error={back >= 2 && h > 0} />
            {back >= 2
              ? <text x={X.unit} y={unit(j).y + R + 17} className={styles.error}>{h > 0 ? `error ${show(shares[j], true)}` : 'no error'}</text>
              : level >= 2 && <text x={X.unit} y={unit(j).y + R + 17} className={styles.note}>sum {show(sums[j])}</text>}
          </g>
        ))}
        {CLASSES.map((name, k) => (
          <g key={name}>
            <text x={X.output + R + 12} y={output(k).y + (level >= 3 ? -4 : 5)} className={styles.label}>{name}</text>
            <Node at={output(k)} value={level >= 3 ? show(probs[k]) : ''} on={level >= 3} error={back >= 1} />
            {level >= 3 && <text x={X.output + R + 12} y={output(k).y + 15} className={back ? styles.errorLabel : styles.detail}>{back ? `error ${show(error[k], true)}` : `score ${show(scores[k])}`}</text>}
          </g>
        ))}
      </svg>
      <p className={styles.text}><strong>{title}:</strong> {text}</p>
    </div>
  );
}

const LEGEND = (
  <>
    <span><span className={`${styles.key} ${styles.positiveKey}`} /> positive weight</span>
    <span><span className={`${styles.key} ${styles.negativeKey}`} /> negative weight</span>
    <span><span className={`${styles.key} ${styles.errorKey}`} /> error going back</span>
    <span>thicker lines: larger weights</span>
  </>
);

export default function NetworkSteps() {
  return <Steps count={VIEWS.length} name="View" legend={LEGEND}>{(index) => <Drawing index={index} />}</Steps>;
}
