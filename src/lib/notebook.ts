import { getCollection, type CollectionEntry } from 'astro:content';

export const sections = {
  notes: { name: 'Notes', description: 'Short derivations, reading notes, and questions I want to come back to.' },
  experiments: { name: 'Lab', description: 'Experiments in inference, GPU kernels, and retrieval. Each investigation starts with a question.' },
  artifacts: { name: 'Artifacts', description: 'A shelf for illustrated guides, interactive explainers, and things you can take apart.' },
} as const;

export type Collection = keyof typeof sections;
export type Entry = CollectionEntry<Collection>;
export type Section = 'notes' | 'lab' | 'artifacts';
export const paths = { notes: 'notes', experiments: 'lab', artifacts: 'artifacts' } as const;

export function entryUrl(entry: Entry) {
  return '/' + paths[entry.collection] + '/' + entry.id + '/';
}

export function isPublicEntry({ data }: Entry) {
  return !data.draft && (!data.series || data.status === 'Published');
}

export async function entries<T extends Collection>(collection: T) {
  const items = await getCollection(collection, isPublicEntry);
  return items.sort((a, b) => {
    if (collection === 'notes') {
      const delta = (b.data.published?.valueOf() ?? 0) - (a.data.published?.valueOf() ?? 0);
      if (delta) return delta;
    }
    return a.data.order - b.data.order || a.id.localeCompare(b.id);
  });
}
