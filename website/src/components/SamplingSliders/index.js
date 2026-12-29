import React, {useState} from 'react';
import data from '../../data/sampling.json';
import styles from './styles.module.css';

// Shows how the temperature, top-k and top-p change the probabilities of the next word. The reader
// picks one of the pairs in src/data/sampling.json, which scripts/sampling_data.py builds
// with the model of the page, and moves three sliders. The last position of the top-k slider keeps all words.
const SHOWN = 8;
const ALL = 50;

// The same steps as apply_temperature(), top_k() and top_p() on the page, in the same order, so that
// rounding cannot lead to other numbers. The words are sorted from the most to the least
// frequent one, and the temperature does not change this order.
function reshape(model, temperature, k, p) {
  const weights = model.map((prob) => prob ** (1 / temperature));
  const sum = weights.reduce((a, b) => a + b, 0);
  let probs = temperature === 1 ? model : weights.map((weight) => weight / sum);
  const limit = k === ALL ? probs.length : Math.min(k, probs.length);
  if (limit < probs.length) {
    const top = probs.slice(0, limit).reduce((a, b) => a + b, 0);
    probs = probs.map((prob, i) => (i < limit ? prob / top : 0));
  }
  if (p === 1) return {kept: limit, probs};
  let total = 0, kept = 0;
  while (kept < limit && total < p) total += probs[kept++];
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

function Slider({label, value, shown, min, max, step, onChange}) {
  return (
    <label className={styles.slider}>
      <span>{label} = <b>{shown}</b></span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </label>
  );
}

export default function SamplingSliders() {
  const [index, setIndex] = useState(0);
  const [temperature, setTemperature] = useState(1);
  const [k, setK] = useState(ALL);
  const [p, setP] = useState(1);
  const {words} = data[index];
  const all = words.reduce((sum, [, count]) => sum + count, 0);
  const model = words.map(([, count]) => count / all);
  const {kept, probs} = reshape(model, temperature, k, p);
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
        <Slider label="temperature" value={temperature} shown={temperature.toFixed(1)} min={0.1} max={2} step={0.1} onChange={setTemperature} />
        <Slider label="top-k" value={k} shown={k === ALL ? 'all' : k} min={1} max={ALL} step={1} onChange={setK} />
        <Slider label="top-p" value={p} shown={p.toFixed(2)} min={0.05} max={1} step={0.05} onChange={setP} />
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
