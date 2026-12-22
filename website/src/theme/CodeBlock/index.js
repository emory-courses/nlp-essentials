import React from 'react';
import CodeBlock from '@theme-original/CodeBlock';

// A code block titled "Output" shows program output, so it gets a dark style (see .output-block in custom.css)
export default function CodeBlockWrapper(props) {
  const isOutput = props.title === 'Output' || /title=["']Output["']/.test(props.metastring ?? '');
  if (isOutput) {
    return (
      <div className="output-block">
        <CodeBlock {...props} />
      </div>
    );
  }
  return <CodeBlock {...props} />;
}
