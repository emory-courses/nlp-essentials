import React, {useEffect, useRef, useState} from 'react';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Admonition from '@theme/Admonition';
import styles from './styles.module.css';

// Answers can be saved only when the site runs on the reader's computer,
// through scripts/course_site.py or `npm start`.
const LOCAL_HOSTS = ['localhost', '127.0.0.1'];
const SAVE_DELAY = 800;

async function request(url, options) {
  const res = await fetch(url, options);
  const body = await res.json();
  if (!res.ok) throw new Error(body.error);
  return body;
}

function AnswerBox({topic, id}) {
  const url = `${useBaseUrl('/__quiz')}?topic=${topic}`;
  const file = `quizzes/${topic}.json`;
  const [answer, setAnswer] = useState('');
  const [ready, setReady] = useState(false);
  const [status, setStatus] = useState('Loading…');
  const pending = useRef(null); // text not yet sent
  const timer = useRef(null);
  const queue = useRef(Promise.resolve()); // keeps saves in order

  function save() {
    clearTimeout(timer.current);
    if (pending.current === null) return;
    const text = pending.current;
    pending.current = null;
    queue.current = queue.current.then(() =>
      request(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id, answer: text}),
        keepalive: true, // finishes even if the page is closing
      }).then(
        () => setStatus(`Saved to ${file}`),
        (e) => {
          pending.current ??= text;
          setStatus(`Not saved: ${e.message}. Is the course site still running?`);
        },
      ),
    );
  }

  useEffect(() => {
    request(url).then(
      (data) => {
        const saved = data.answers[id] ?? '';
        setAnswer(saved);
        setReady(true);
        setStatus(saved ? `Saved to ${file}` : '');
      },
      (e) => setStatus(e.message),
    );
    window.addEventListener('pagehide', save);
    return () => {
      window.removeEventListener('pagehide', save);
      save();
    };
  }, []);

  function onChange(event) {
    setAnswer(event.target.value);
    pending.current = event.target.value;
    setStatus('Saving…');
    clearTimeout(timer.current);
    timer.current = setTimeout(save, SAVE_DELAY);
  }

  return (
    <>
      <textarea
        className={styles.answer}
        aria-label={`Answer to ${id}`}
        placeholder="Write your answer here."
        rows={4}
        value={answer}
        disabled={!ready}
        onChange={onChange}
        onBlur={save}
      />
      <div className={styles.status} role="status">{status}</div>
    </>
  );
}

export default function Quiz({topic, id, children}) {
  // Set after the page loads, so that the built HTML is the same everywhere.
  const [local, setLocal] = useState(false);
  useEffect(() => setLocal(LOCAL_HOSTS.includes(window.location.hostname)), []);

  return (
    <Admonition type="warning">
      {children}
      {local && <AnswerBox key={`${topic}/${id}`} topic={topic} id={id} />}
    </Admonition>
  );
}
