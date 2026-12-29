import MDXComponents from '@theme-original/MDXComponents';
import Due, {DueDate} from '@site/src/components/Due';
import Run from '@site/src/components/Run';

// Makes <Due>, <DueDate> and <Run> available on every page without an import
export default {
  ...MDXComponents,
  Due,
  DueDate,
  Run,
};
