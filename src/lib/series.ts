import { getCollection, type CollectionEntry } from 'astro:content';
import { isPublicEntry } from './notebook';
import { tokensToSilicon } from './series-plan';

type Artifact = CollectionEntry<'artifacts'>;
export interface ChapterContext {
  number: number;
  previous?: Artifact;
  next?: Artifact;
}

export async function loadSeries() {
  const sources = await getCollection('artifacts', ({ data }) => Boolean(data.series));
  const byNumber = new Map<number, Artifact>();
  const companions = new Map<number, Artifact[]>();
  const plannedNumbers = new Set<number>(tokensToSilicon.parts.flatMap(part => part.chapters.map(chapter => chapter.number)));
  for (const source of sources.filter(entry => !entry.data.series!.investigation)) {
    const number = source.data.series!.chapter;
    if (!plannedNumbers.has(number) || byNumber.has(number)) {
      throw new Error('Invalid or duplicate chapter number ' + number + ' in ' + source.id);
    }
    if (!source.id.startsWith(tokensToSilicon.id + '/')) {
      throw new Error('Place series chapters under artifacts/' + tokensToSilicon.id + '/ (' + source.id + ')');
    }
    byNumber.set(number, source);
  }
  for (const source of sources.filter(entry => entry.data.series!.investigation && isPublicEntry(entry))) {
    const number = source.data.series!.chapter;
    const parent = byNumber.get(number);
    if (!parent || !isPublicEntry(parent)) continue;
    const entries = companions.get(number) ?? [];
    entries.push(source);
    companions.set(number, entries);
  }

  const parts = tokensToSilicon.parts.map(part => ({
    label: part.label,
    title: part.title,
    chapters: part.chapters.map(chapter => {
      const source = byNumber.get(chapter.number);
      const entry = source && isPublicEntry(source) ? source : undefined;
      const status = entry ? 'Published' : source ? 'In progress' : 'Planned';
      const investigations = (companions.get(chapter.number) ?? []).sort((a, b) =>
        a.data.series!.investigation!.number - b.data.series!.investigation!.number);
      return { ...chapter, status, entry, investigations };
    }),
  }));

  const published = parts.flatMap(part => part.chapters.flatMap(chapter => chapter.entry ? [chapter.entry] : []));
  const contexts = new Map<string, ChapterContext>(published.map((entry, index) => [
    entry.id, { number: entry.data.series!.chapter, previous: published[index - 1], next: published[index + 1] },
  ]));
  return { parts, contexts, chapters: byNumber };
}

export type SeriesParts = Awaited<ReturnType<typeof loadSeries>>['parts'];
