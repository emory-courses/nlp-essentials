import React from 'react';
import data from '../../data/bpe.json';
import Steps from '../Steps';
import styles from './styles.module.css';

// Shows the first merges of byte pair encoding: the most frequent pairs on the left, and
// example words on the right, with the pair that is joined next. The last view shows the
// result. The steps come from src/data/bpe.json, which scripts/bpe_data.py builds with the
// code of the page.
const MERGES = data.steps.length - 1;
const show = (token) => token.replaceAll(' ', '␣');

function Token({text, state}) {
  return <span className={`${styles.token} ${state ? styles[state] : ''}`}>{show(text)}</span>;
}

// The positions of the tokens that the merge joins, found as in merge(): from left to right.
function joined(tokens, pair) {
  const marked = new Set();
  for (let i = 1; pair && i < tokens.length; i++) {
    if (!marked.has(i - 1) && tokens[i - 1] === pair[0] && tokens[i] === pair[1]) marked.add(i - 1).add(i);
  }
  return marked;
}

function Drawing({index}) {
  const {pairs, words} = data.steps[index];
  const best = index < MERGES ? pairs[0].pair : null;
  const largest = data.steps[0].pairs[0].count;
  return (
    <div className={styles.drawing}>
      <div>
        <div className={styles.head}>most frequent pairs</div>
        {pairs.map(({pair, count}, i) => {
          const state = best && i === 0 ? 'joined' : null;
          return (
            <div key={pair.join('|')} className={styles.pair}>
              <span className={styles.names}><Token text={pair[0]} state={state} /><Token text={pair[1]} state={state} /></span>
              <span className={styles.track}><span className={state ? styles.bestBar : styles.bar} style={{width: `${(count / largest) * 100}%`}} /></span>
              <span className={styles.count}>{count}</span>
            </div>
          );
        })}
      </div>
      <div>
        <div className={styles.head}>words of the article</div>
        {words.map((tokens) => {
          const marked = joined(tokens, best);
          return (
            <div key={tokens.join('')} className={`${styles.word} ${best && !marked.size ? styles.same : ''}`}>
              {tokens.map((t, i) => <Token key={i} text={t} state={marked.has(i) ? 'joined' : null} />)}
            </div>
          );
        })}
      </div>
    </div>
  );
}

const LEGEND = (
  <>
    <span><Token text="e" state="joined" /> joined in this merge</span>
    <span><Token text=" " /> space</span>
  </>
);

export default function BpeSteps() {
  return <Steps count={MERGES} name="Merge" end={`After ${MERGES} merges`} legend={LEGEND}>{(index) => <Drawing index={index} />}</Steps>;
}
