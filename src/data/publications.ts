import challengePaper from './citations/pmlr-v334-bernardez26a.json';

export const notebookAuthor = 'Salwa Khattami';

export interface Publication {
  id: string;
  title: string;
  authors: readonly string[];
  type: string;
  venue: string;
  details: string;
  year: number;
  links: readonly { label: string; href: string }[];
  contribution: string;
  originalResearch?: { label: string; href: string };
  bibtex: string;
}

export const publications: readonly Publication[] = [
  {
    id: 'tdl-challenge-2026',
    title: challengePaper.title,
    authors: challengePaper.authors,
    type: 'Conference paper',
    venue: '2nd Conference on Topology, Algebra, and Geometry in Data Science (TAG-DS)',
    details: `${challengePaper.series}, ${challengePaper.volume}(${challengePaper.issue}), pp. ${challengePaper.pages.replace('--', '–')}`,
    year: challengePaper.year,
    links: [
      { label: 'Official paper', href: challengePaper.url },
      { label: 'arXiv', href: 'https://arxiv.org/abs/2611.10046' },
      { label: 'Code contribution', href: 'https://github.com/geometric-intelligence/topobench/pull/397' },
    ],
    contribution: 'For Track 2, I adapted Scalable Multi-Cellular Networks (SMCN) to TopoBench’s combinatorial-domain pipeline. I implemented subcomplex construction, relation-specific message passing, structural caching, and validation. The submission reports 72 completed benchmark runs.',
    originalResearch: { label: 'Topological Blindspots by Eitan et al.', href: 'https://arxiv.org/abs/2408.05486' },
    bibtex: challengePaper.bibtex,
  },
];
