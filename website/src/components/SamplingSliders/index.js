import React, {useState} from 'react';
import data from '../../data/sampling.json';
import styles from './styles.module.css';

// Shows how the temperature and top-p change the probabilities of the next word. The reader
// picks one of the pairs in src/data/sampling.json, which scripts/sampling_data.py builds
// with the model of the page, and moves two sliders.
const SHOWN = 8;

// The same steps as apply_temperature() and top_p() on the page, in the same order, so that
// rounding cannot lead to other numbers. The words are sorted from the most to the least
// frequent one, and the temperature does not change this order.
function reshape(model, temperature, p) {
  const weights = model.map((prob) => (prob / model[0]) ** (1 / temperature));
  const sum = weights.reduce((a, b) => a + b, 0);
  const probs = temperature === 1 ? model : weights.map((weight) => weight / sum);
  if (p === 1) return {kept: probs.length, probs};
  let total = 0, kept = 0;
  while (kept < probs.length && total < p) total += probs[kept++];
  return {kept, probs: probs.map((prob, i) => (i < kept ? prob / total : 0))};
}

function Row({label, model, prob, dropped, other}) {
  return (
    <div className={`${styles.row} ${dropped ? styles.dropped : ''}`}>
      <span className={other ? styles.other : styles.word}>{label}</span>
      <span className={styles.track}>
        <span className={styles.bar} style={{width: `${prob * 100}%`}} />
        <span className={styles.model} style={{width: `${model * 100}%`}} />
      </span>
      <span className={styles.value}>{dropped ? 'dropped' : prob.toFixed(3)}</span>
    </div>
  );
}

function Slider({label, value, min, max, step, onChange}) {
  return (
    <label className={styles.slider}>
      <span>{label} = <b>{value.toFixed(step < 0.1 ? 2 : 1)}</b></span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </label>
  );
}

export default function SamplingSliders() {
  const [index, setIndex] = useState(0);
  const [temperature, setTemperature] = useState(1);
  const [p, setP] = useState(1);
  const {words} = data[index];
  const all = words.reduce((sum, [, count]) => sum + count, 0);
  const model = words.map(([, count]) => count / all);
  const {kept, probs} = reshape(model, temperature, p);
  const rest = words.length - SHOWN;
  const sum = (values) => values.reduce((a, b) => a + b, 0);

  return (
    <figure className={styles.sampling}>
      <div className={styles.controls}>
        {data.map(({start}, i) => (
          <button key={start} type="button" aria-pressed={i === index} className={`button button--sm ${i === index ? 'button--primary' : 'button--secondary'}`} onClick={() => setIndex(i)}>
            {start} …
          </button>
        ))}
      </div>
      <div className={styles.controls}>
        <Slider label="temperature" value={temperature} min={0.1} max={2} step={0.1} onChange={setTemperature} />
        <Slider label="top-p" value={p} min={0.05} max={1} step={0.05} onChange={setP} />
      </div>
      <div className={styles.kept} aria-live="polite">{kept} of {words.length} words left</div>
      <div className={styles.rows}>
        {words.slice(0, SHOWN).map(([word], i) => (
          <Row key={word} label={word} model={model[i]} prob={probs[i]} dropped={i >= kept} />
        ))}
        {rest > 0 && (
          <Row other label={`${rest} others`} model={sum(model.slice(SHOWN))} prob={sum(probs.slice(SHOWN))} dropped={kept <= SHOWN} />
        )}
      </div>
      <figcaption className={styles.legend}>
        <span className={styles.key}><span className={styles.barSwatch} /> with these settings</span>
        <span className={styles.key}><span className={styles.modelSwatch} /> probability of the model</span>
      </figcaption>
    </figure>
  );
}
