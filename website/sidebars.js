/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */

// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  chaptersSidebar: [
    {
      type: 'category',
      label: 'Getting Started',
      items: [
        'chapters/getting_started/overview',
        'chapters/getting_started/syllabus',
        'chapters/getting_started/schedule',
        'chapters/getting_started/course-setup',
        'chapters/getting_started/course-updates',
        'chapters/getting_started/python-concepts',
        'chapters/getting_started/homework',
      ],
    },
    {
      type: 'category',
      label: 'Large Language Models',
      items: [
        'chapters/large_language_models/overview',
        'chapters/large_language_models/llm-foundations',
        'chapters/large_language_models/llm-comparisons',
        'chapters/large_language_models/llm-api',
        'chapters/large_language_models/structured-output',
        'chapters/large_language_models/reasoning',
        'chapters/large_language_models/prompting',
        'chapters/large_language_models/prompt-caching',
        'chapters/large_language_models/multi-turn-interactions',
        'chapters/large_language_models/homework',
      ],
    },
    {
      type: 'category',
      label: 'Tokenization',
      items: [
        'chapters/tokenization/overview',
        'chapters/tokenization/word-based-tokenization',
        'chapters/tokenization/morpheme-based-tokenization',
        'chapters/tokenization/pattern-based-tokenization',
        'chapters/tokenization/subword-tokenization',
        'chapters/tokenization/tokenization-in-llms',
        'chapters/tokenization/homework',
      ],
    },
    {
      type: 'category',
      label: 'Language Models',
      items: [
        'chapters/language_models/overview',
        'chapters/language_models/n-gram-models',
        'chapters/language_models/smoothing',
        'chapters/language_models/maximum-likelihood-estimation',
        'chapters/language_models/entropy-and-perplexity',
        'chapters/language_models/homework',
      ],
    },
    {
      type: 'category',
      label: 'Decoding Strategies',
      items: [
        'chapters/decoding_strategies/overview',
        'chapters/decoding_strategies/search',
        'chapters/decoding_strategies/sampling',
        'chapters/decoding_strategies/homework',
      ],
    },
    {
      type: 'category',
      label: 'Vector Space Models',
      items: [
        'chapters/vector_space_models/overview',
        'chapters/vector_space_models/bag-of-words-model',
        'chapters/vector_space_models/term-weighting',
        'chapters/vector_space_models/document-similarity',
        'chapters/vector_space_models/document-classification',
      ],
    },
    {
      type: 'category',
      label: 'Distributional Semantics',
      items: [
        'chapters/distributional_semantics/overview',
        'chapters/distributional_semantics/distributional-hypothesis',
        'chapters/distributional_semantics/word-representations',
        'chapters/distributional_semantics/latent-semantic-analysis',
        'chapters/distributional_semantics/neural-networks',
        'chapters/distributional_semantics/neural-language-models',
        'chapters/distributional_semantics/homework',
      ],
    },
    {
      type: 'category',
      label: 'Sequence Modeling',
      items: [
        'chapters/contextual_encoding/overview',
        'chapters/contextual_encoding/subword-tokenization',
        'chapters/contextual_encoding/recurrent-neural-networks',
        'chapters/contextual_encoding/transformer',
        'chapters/contextual_encoding/encoder-decoder-framework',
        'chapters/contextual_encoding/homework',
      ],
    },
    {
      type: 'category',
      label: 'Towards Agentic AI',
      items: [
        'chapters/transformers_to_llms/overview',
        'chapters/transformers_to_llms/scaling',
        'chapters/transformers_to_llms/instructions',
        'chapters/transformers_to_llms/agents',
        'chapters/transformers_to_llms/homework',
      ],
    },
  ],
  projectsSidebar: [
    {
      type: 'category',
      label: 'Activities',
      items: [
        'projects/activities/overview',
        'projects/activities/project-ideas',
        'projects/activities/team-formation',
        'projects/activities/project-design',
        'projects/activities/project-pitch',
        'projects/activities/proposal-report',
        'projects/activities/live-demonstration',
        'projects/activities/final-report',
      ],
    },
    {
      type: 'category',
      label: 'Team Projects',
      items: [
        'projects/team_projects/current-projects',
        'projects/team_projects/projects-2026',
        'projects/team_projects/projects-2025',
        'projects/team_projects/projects-2024',
        'projects/team_projects/projects-2023',
        'projects/team_projects/projects-2022',
        'projects/team_projects/projects-2021',
        'projects/team_projects/projects-2020',
      ],
    },
    {
      type: 'category',
      label: 'Project Ideas',
      items: [
        'projects/project_ideas/current-ideas',
        'projects/project_ideas/ideas-2025',
        'projects/project_ideas/ideas-2024',
      ],
    },
  ],
};

export default sidebars;
