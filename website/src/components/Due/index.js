import React from 'react';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import styles from './styles.module.css';

const FORMAT = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})$/;

// Writes the due date in the front matter of a page, such as "March 29, 2027 (Monday) at 2:30 PM":
//   due: "2027-03-29 14:30"  (Atlanta time)
export function DueDate() {
  const {due} = useDoc().frontMatter;
  const match = FORMAT.exec(due);
  if (!match) throw new Error(`"due" must look like "2027-03-29 14:30", but it is ${JSON.stringify(due)}.`);
  const [year, month, day, hour, minute] = match.slice(1).map(Number);
  // UTC on both sides, so that the time zone of the reader cannot change the day
  const date = new Date(Date.UTC(year, month - 1, day));
  const format = (options) => date.toLocaleDateString('en-US', {...options, timeZone: 'UTC'});
  return `${format({month: 'long', day: 'numeric', year: 'numeric'})} (${format({weekday: 'long'})}) at ${hour % 12 || 12}:${String(minute).padStart(2, '0')} ${hour < 12 ? 'AM' : 'PM'}`;
}

// Shows the due date on a homework page in a small box. With "late: false" in the front matter,
// it adds that late submissions are not accepted. The grader reads both values too.
export default function Due() {
  const {late} = useDoc().frontMatter;
  return (
    <p className={styles.due}>
      <span className={styles.label}>Due</span>{' '}
      <span className={styles.date}><DueDate /></span>{' '}
      {late === false && <span className={styles.note}>Late submissions are not accepted.</span>}
    </p>
  );
}
