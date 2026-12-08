interface DeskEntry {
  title: string;
  href?: string;
  kind?: 'Book' | 'Paper' | 'Technical article' | 'Documentation';
  byline?: string;
  status?: string;
  note?: string;
  archived?: boolean;
}

interface DeskNotebook {
  lastUpdated?: string;
  sections: { id: string; heading: string; entries: DeskEntry[] }[];
}

export const desk: DeskNotebook = {
  lastUpdated: '2026-12-08',
  sections: [
    {
      id: 'currently-reading',
      heading: 'Currently reading',
      entries: [
        {
          title: 'Inference Engineering',
          byline: 'Philip Kiely',
          kind: 'Book',
          href: 'https://www.baseten.co/inference-engineering/book/',
        },
      ],
    },
    {
      id: 'reading-queue',
      heading: 'Reading queue',
      entries: [
        {
          title: 'Kernel Design Agents',
          byline: 'NVIDIA Research',
          href: 'https://github.com/NVlabs/kda',
        },
        {
          title: 'Muse Spark Open Kernel Challenge postmortem',
          kind: 'Technical article',
          href: 'https://www.paradigm.xyz/writing/muse-spark-open-kernel-challenge-conclusion',
          note: 'Paradigm’s recap of the kernel and serving tracks.',
        },
        { title: 'Humanize', href: 'https://github.com/humanfia/humanize' },
        {
          title: 'SGLang’s KV-cache transfer optimization contributions',
          href: 'https://github.com/sgl-project/sglang/pull/52465',
          note: 'Coalescing contiguous KV-cache pages during HiCache write-back.',
        },
      ],
    },
    {
      id: 'open-questions',
      heading: 'Open questions',
      entries: [
        { title: 'When does making a GPU kernel faster stop making an LLM faster?' },
        { title: 'Why does keeping a webpage accessible require keeping so much of its computational state alive?' },
        { title: 'What happens when the classical computer becomes the bottleneck of a quantum computer?' },
        { title: 'When is restoring computational state cheaper than reconstructing it?' },
      ],
    },
    {
      id: 'currently-building',
      heading: 'Currently building',
      entries: [
        {
          title: 'Inside a transformer',
          byline: 'From Tokens to Silicon, Chapter 02',
          status: 'Forthcoming',
          href: '/artifacts/from-tokens-to-silicon/#part-i',
        },
        {
          title: 'Inference Engineering Lab',
          href: '/lab/inference-engineering-lab/',
        },
      ],
    },
    {
      id: 'watching',
      heading: 'Watching',
      entries: [
        {
          title: 'GPU MODE',
          href: 'https://github.com/gpu-mode',
          status: 'Ongoing community',
          note: 'Public GPU programming lectures and kernel challenges.',
        },
        {
          title: 'MLSys competitions',
          href: 'https://mlsys26.flashinfer.ai/',
          status: 'Past contest',
          note: 'The 2026 FlashInfer kernel contest has ended. Watching for competition announcements for MLSys 2027.',
        },
        {
          title: 'FlashInfer',
          href: 'https://flashinfer.ai/',
          status: 'Open-source project',
          note: 'GPU kernels and benchmarking for LLM serving.',
        },
        {
          title: 'SGLang',
          href: 'https://docs.sglang.io/',
          status: 'Open-source project',
          note: 'Inference scheduling, cache reuse, and serving across accelerators.',
        },
        {
          title: 'FrontierOR',
          href: 'https://frontieror-challenge.com/',
          status: 'Upcoming challenge',
          note: 'Registration closes 27 December 2026 at 11:59 p.m. EST. Qualification starts 4 January 2027.',
        },
        {
          title: 'Topological Deep Learning Challenge',
          href: 'https://geometric-intelligence.github.io/topobench/tdl-challenge-2026/index.html',
          status: 'Past challenge',
          note: 'The 2026 edition has published its results. Watching for the next edition.',
        },
      ],
    },
  ],
};
