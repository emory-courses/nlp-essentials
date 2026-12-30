import React from 'react';
import data from '../../data/training.json';
import Steps from '../Steps';
import styles from './styles.module.css';

// Shows how gradient descent changes the weights of softmax regression: the weight of each word
// for the positive class on the left, and the probability of each sentence and the curve of the
// loss on the right. The numbers come from src/data/training.json, which scripts/training_data.py builds
// with the code of the page.
const LARGEST = 2.5;
const CURVE = {width: 285, height: 190, left: 34, right: 10, top: 10, bottom: 40};
const curveX = (weight) => CURVE.left + (weight / LARGEST) * (CURVE.width - CURVE.left - CURVE.right);
const curveY = (loss) => CURVE.top + (1 - loss / 0.75) * (CURVE.height - CURVE.top - CURVE.bottom);

function Weight({word, value}) {
  const width = `${(Math.abs(value) / LARGEST) * 50}%`;
  return (
    <div className={styles.row}>
      <span className={styles.name}>{word}</span>
      <span className={styles.track}>
        <span className={styles.zero} />
        <span className={value < 0 ? styles.negative : styles.positive} style={value < 0 ? {right: '50%', width} : {left: '50%', width}} />
      </span>
      <span className={styles.number}>{value.toFixed(2)}</span>
    </div>
  );
}

// The loss for every weight of "love", with the current weight as a point. The arrow follows the
// slope of the curve downhill, and is longer where the curve is steeper.
function Curve({weight, loss}) {
  const slope = -2 / (1 + Math.exp(2 * weight));
  const step = 0.55 * -slope;
  const [x, y] = [curveX(weight), curveY(loss)];
  const bottom = curveY(0);
  return (
    <svg className={styles.curve} viewBox={`0 0 ${CURVE.width} ${CURVE.height}`} role="img" aria-label={`Weight of love ${weight.toFixed(2)}, loss ${loss.toFixed(3)}`}>
      <defs>
        <marker id="training-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" className={styles.arrow} /></marker>
      </defs>
      <path d={`M${CURVE.left} ${CURVE.top}V${bottom}H${CURVE.width - CURVE.right}`} className={styles.axis} />
      {[0, 0.5].map((v) => <text key={v} x={CURVE.left - 6} y={curveY(v) + 4} className={styles.tickY}>{v}</text>)}
      {[0, 1, 2].map((v) => <text key={v} x={curveX(v)} y={bottom + 16} className={styles.tick}>{v}</text>)}
      <text x={(CURVE.left + CURVE.width) / 2} y={bottom + 34} className={styles.tick}>weight of “love”</text>
      <path d={`M${data.curve.map(([w, l]) => `${curveX(w)} ${curveY(l)}`).join('L')}`} className={styles.line} />
      {step > 0.1 && <line x1={x} y1={y} x2={curveX(weight + step)} y2={curveY(loss + slope * step)} className={styles.slope} markerEnd="url(#training-arrow)" />}
      <circle cx={x} cy={y} r="6" className={styles.point} />
    </svg>
  );
}

function Share({label, value, digits, className}) {
  return (
    <div className={styles.row}>
      <span className={styles.name}>{label}</span>
      <span className={styles.track}><span className={className} style={{left: 0, width: `${value * 100}%`}} /></span>
      <span className={styles.number}>{value.toFixed(digits)}</span>
    </div>
  );
}

function Drawing({index}) {
  const {steps, loss, weights, positive} = data.views[index];
  return (
    <div className={styles.drawing}>
      <div>
        <div className={styles.head}>weights for positive, after {steps} {steps === 1 ? 'step' : 'steps'}</div>
        {Object.entries(weights).map(([word, value]) => <Weight key={word} word={word} value={value} />)}
      </div>
      <div>
        <div className={styles.head}>probability of the positive class</div>
        {data.sentences.map((sentence, i) => <Share key={sentence} label={sentence} value={positive[i]} digits={2} className={styles.positive} />)}
        <div className={styles.head}>loss: {loss.toFixed(3)}</div>
        <Curve weight={weights.love} loss={loss} />
      </div>
    </div>
  );
}

const LEGEND = (
  <>
    <span><span className={`${styles.key} ${styles.positiveKey}`} /> speaks for positive</span>
    <span><span className={`${styles.key} ${styles.negativeKey}`} /> speaks for negative</span>
    <span>arrow: the slope of the loss, downhill</span>
  </>
);

export default function TrainingSteps() {
  return <Steps count={data.views.length} name="View" legend={LEGEND}>{(index) => <Drawing index={index} />}</Steps>;
}
