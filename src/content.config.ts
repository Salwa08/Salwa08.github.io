import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { tokensToSilicon } from './lib/series-plan';

const optionalDate = z.union([z.date(), z.string().min(1).pipe(z.coerce.date())])
  .nullish().transform(value => value ?? undefined);

function notebookCollection(folder: string) {
  return defineCollection({
    loader: glob({
      base: './src/content/' + folder,
      pattern: import.meta.env.DEV ? '**/*.{md,mdx}' : ['**/*.{md,mdx}', '!drafts/**'],
    }),
    schema: z.object({
      title: z.string(),
      description: z.string(),
      kind: z.string(),
      status: z.enum(['In progress', 'Open question', 'Public notebook', 'Published', 'Example']),
      order: z.number().int().default(100),
      date: optionalDate,
      published: optionalDate,
      updated: optionalDate,
      investigationStatus: z.string().trim().min(1).optional(),
      socialImage: z.object({
        path: z.string().regex(/^\/social\/[a-z0-9-]+\.png$/),
        alt: z.string().trim().min(1),
      }).optional(),
      draft: z.boolean().default(false),
      writing: z.boolean().default(false),
      series: folder === 'artifacts' ? z.object({
        id: z.literal(tokensToSilicon.id),
        chapter: z.number().int().positive(),
        prerequisites: z.array(z.string().trim().min(1)).default([]),
        relatedNotes: z.array(z.string().trim().min(1)).default([]),
        tocLabels: z.record(z.string(), z.string().trim().min(1)).default({}),
        investigation: z.object({
          number: z.number().int().positive(),
          subject: z.enum(['spiral', 'permutation', 'rotation']),
          experiments: z.array(z.string().regex(/^\d{3}$/)).min(1),
          sweepMeasurements: z.number().int().positive().optional(),
          archivedRecords: z.number().int().positive().optional(),
        }).optional(),
        researchArchive: z.url().refine(
          url => url.startsWith('https://github.com/Salwa08/Salwa08.github.io/tree/'),
          'Use the verified directory URL in the notebook repository.',
        ).optional(),
      }).optional() : z.never().optional(),
    }).transform(({ date, published = date, ...entry }) => ({ ...entry, published })),
  });
}

export const collections = {
  notes: notebookCollection('notes'),
  experiments: notebookCollection('experiments'),
  artifacts: notebookCollection('artifacts'),
};
