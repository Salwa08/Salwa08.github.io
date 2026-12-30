import type { APIRoute } from 'astro';
import { entries, entryUrl, paths, type Collection } from '../lib/notebook';

export const GET: APIRoute = async ({ site }) => {
  const groups = await Promise.all((Object.keys(paths) as Collection[]).map(key => entries(key)));
  const routes = ['/', '/about/', '/writing/', '/desk/', '/publications/', '/tu-delft-4169/', ...Object.values(paths).map(path => '/' + path + '/'),
    ...groups.flat().map(entryUrl)];
  const urls = routes.map(route => new URL(route, site).href.replaceAll('&', '&amp;'));
  const list = urls.map(url => '  <url><loc>' + url + '</loc></url>').join('\n');

  return new Response('<?xml version="1.0" encoding="UTF-8"?>\n'
    + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + list + '\n</urlset>\n', { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
