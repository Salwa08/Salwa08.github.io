export const tokensToSilicon = {
  id: 'from-tokens-to-silicon',
  parts: [
    {
      label: 'I',
      title: 'Inside the language model',
      chapters: [
        { number: 1, title: 'What happens after you hit Enter?' },
        { number: 2, title: 'Inside a transformer' },
        { number: 3, title: 'Choosing the next token' },
      ],
    },
    {
      label: 'II',
      title: 'The mechanics of inference',
      chapters: [
        { number: 4, title: 'Prefill, decode and the KV cache' },
        { number: 5, title: 'Where does GPU memory go?' },
      ],
    },
    {
      label: 'III',
      title: 'The cost of computation',
      chapters: [
        { number: 6, title: 'How expensive is one token?' },
        { number: 7, title: 'Why the GPU is waiting' },
        { number: 8, title: 'Beyond dense autoregressive models' },
        { number: 9, title: 'Measuring inference performance' },
      ],
    },
    {
      label: 'IV',
      title: 'Making inference faster',
      chapters: [
        { number: 10, title: 'Moving fewer bytes: quantization' },
        { number: 11, title: 'Attention without the memory overhead' },
        { number: 12, title: 'Kernels, fusion and compilation' },
        { number: 13, title: 'Predicting ahead: speculative decoding' },
      ],
    },
    {
      label: 'V',
      title: 'Beyond conventional transformers',
      chapters: [
        { number: 14, title: 'Architectures designed for inference' },
        { number: 15, title: 'From inference to serving' },
      ],
    },
  ],
} as const;
