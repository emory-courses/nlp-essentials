import React, {useState} from 'react';
import styles from './styles.module.css';

// The frame of an animation that the reader steps through with two buttons.
// `children` is a function that draws the step with the given index, and `legend`
// explains the colors. `name` is what a step is called (for example, "Merge 2 of 10").
// With `end`, one more view follows the last step, and `end` is its title.
export default function Steps({count, name = 'Step', end, legend, children}) {
  const [index, setIndex] = useState(0);
  const last = end ? count : count - 1;
  return (
    <figure className={styles.steps}>
      <div className={styles.controls}>
        <button type="button" className="button button--secondary button--sm" disabled={index === 0} onClick={() => setIndex(index - 1)}>← Back</button>
        <span className={styles.label} aria-live="polite">{index === count ? end : `${name} ${index + 1} of ${count}`}</span>
        <button type="button" className="button button--primary button--sm" disabled={index === last} onClick={() => setIndex(index + 1)}>Next →</button>
      </div>
      <div className={styles.scroll}>{children(index)}</div>
      <figcaption className={styles.legend}>{legend}</figcaption>
    </figure>
  );
}
