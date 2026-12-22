import React from 'react';

// <Run> shows a program and its output in one pane. Its children are two fenced code blocks:
// the first is the code and the second is the output. With a single child, the pane shows only that output.
// The styling is in custom.css (.run-pane).
export default function Run({children}) {
  const items = React.Children.toArray(children);
  const [code, output] = items.length === 1 ? [null, items] : [items[0], items.slice(1)];
  return (
    <div className="run-pane">
      {code && <div className="run-pane__code">{code}</div>}
      <div className={code ? 'run-pane__output' : 'run-pane__output run-pane__output--alone'}>{output}</div>
    </div>
  );
}
