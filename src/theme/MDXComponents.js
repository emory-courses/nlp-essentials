// Makes <Quiz> available on every page without an import.
import MDXComponents from '@theme-original/MDXComponents';
import Quiz from '@site/src/components/Quiz';

export default {
  ...MDXComponents,
  Quiz,
};
