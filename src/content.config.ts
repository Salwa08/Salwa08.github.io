import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { tokensToSilicon } from './lib/series-plan';

const optionalDate = z.union([z.date(), z.string().min(1).pipe(z.coerce.date())])
  .nullish().transform(value => value ?? undefined);

function notebookCollection(folder: string) {
  return defineCollection({
    loader: glob({ base: './src/content/' + folder, pattern: '**/*.{md,mdx}' }),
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
      draft: z.boolean().default(false),
      writing: z.boolean().default(false),
      series: folder === 'artifacts' ? z.object({
        id: z.literal(tokensToSilicon.id),
        chapter: z.number().int().positive(),
        prerequisites: z.array(z.string().trim().min(1)).default([]),
        relatedNotes: z.array(z.string().trim().min(1)).default([]),
      }).optional() : z.never().optional(),
    }).transform(({ date, published = date, ...entry }) => ({ ...entry, published })),
  });
}

export const collections = {
  notes: notebookCollection('notes'),
  experiments: notebookCollection('experiments'),
  artifacts: notebookCollection('artifacts'),
};
