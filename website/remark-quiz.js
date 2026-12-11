// Makes <Quiz> available on every page without an import: adds the import to any page that uses it.
const SOURCE = '@site/website/components/Quiz';

function usesQuiz(node) {
  if ((node.type === 'mdxJsxFlowElement' || node.type === 'mdxJsxTextElement') && node.name === 'Quiz') return true;
  return (node.children || []).some(usesQuiz);
}

module.exports = function remarkQuiz() {
  return (tree) => {
    if (!usesQuiz(tree)) return;
    tree.children.unshift({
      type: 'mdxjsEsm',
      value: `import Quiz from '${SOURCE}';`,
      data: {
        estree: {
          type: 'Program',
          sourceType: 'module',
          body: [{
            type: 'ImportDeclaration',
            specifiers: [{type: 'ImportDefaultSpecifier', local: {type: 'Identifier', name: 'Quiz'}}],
            source: {type: 'Literal', value: SOURCE, raw: `'${SOURCE}'`},
          }],
        },
      },
    });
  };
};
