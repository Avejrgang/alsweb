// Static export of the local WordPress site for GitHub Pages (preview only).
//
//   node tools/export_static.mjs            -> writes _site/
//
// Crawls every internal page from the front page, downloads the CSS/JS/images/fonts/videos
// they use, and rewrites URLs for a project page served under BASE. Every page gets
// <meta name="robots" content="noindex"> and a small "preview" bar, so the copy does not
// compete with alsby.dk. Forms, search and other PHP features do not work in the copy.
import fs from 'node:fs/promises';
import path from 'node:path';

const ORIGIN = 'http://alsbylocal.local';
const BASE = '/alsweb';
const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '_site');
const SKIP = /^\/(wp-admin|wp-json|wp-login\.php|xmlrpc\.php|feed|comments\/feed|wp-cron\.php)|\/feed\/$|\/embed\/$/;
const ASSET = /\.(css|js|mjs|png|jpe?g|gif|webp|avif|svg|ico|woff2?|ttf|otf|eot|mp4|webm|pdf|json|map)$/i;

const pages = new Set(['/']), assets = new Set(), done = new Set(), tooBig = [];
const MAX = 95 * 1024 * 1024; // GitHub refuses files over 100 MB – those are linked from alsby.dk instead.
const queue = ['/'];

const strip = (s) => s.replace(/https?:(\\?\/){2}alsbylocal\.local/g, '');
const clean = (u) => u.replace(/&amp;/g, '&').split('#')[0];

function collect(text, from = '/') {
	const found = [];
	const re = /(?:href|src|poster|data-src|action)=["']([^"']+)["']|srcset=["']([^"']+)["']|url\(\s*["']?([^"')]+)["']?\s*\)/g;
	for (const m of text.matchAll(re)) {
		if (m[2]) m[2].split(',').forEach((p) => found.push(p.trim().split(/\s+/)[0]));
		else found.push(m[1] || m[3]);
	}
	// Plain paths inside JSON (import maps, emoji settings).
	for (const m of text.matchAll(/"(\/(?:wp-content|wp-includes)\/[^"]+)"/g)) found.push(m[1]);
	for (let u of found) {
		if (!u || u.startsWith('data:') || u.startsWith('//') || /^[a-z]+:/i.test(u) || u.startsWith('#')) continue;
		u = clean(new URL(u, ORIGIN + from).pathname + (new URL(u, ORIGIN + from).search || ''));
		const p = u.split('?')[0];
		if (ASSET.test(p)) assets.add(p);
		else if (!u.includes('?') && !SKIP.test(p) && !/^\/wp-(content|includes)\//.test(p) && p.startsWith('/') && !pages.has(p)) { pages.add(p); queue.push(p); }
	}
}

function prefix(text) {
	return text
		.replace(/((?:href|src|poster|data-src|action|content)=["'])\/(?!\/)/g, `$1${BASE}/`)
		.replace(/(srcset=["'])([^"']+)/g, (_, a, set) => a + set.replace(/(^|,\s*)\/(?!\/)/g, `$1${BASE}/`))
		.replace(/url\(\s*(["']?)\/(?!\/)/g, `url($1${BASE}/`)
		.replace(/(["'])\\\/(wp-content|wp-includes)\\\//g, `$1\\/${BASE.slice(1)}\\/$2\\/`)
		.replace(/(:\s*")\/(wp-content|wp-includes)\//g, `$1${BASE}/$2/`);
}

const BAR = `<div style="position:relative;z-index:9999;background:#2d371e;color:#fff;font:600 14px/1.4 system-ui,sans-serif;text-align:center;padding:.5rem 1rem">Forhåndsvisning af det nye alsby.dk – formularer og søgning virker ikke her. Det rigtige site er <a href="https://alsby.dk/" style="color:#d3db76">alsby.dk</a></div>`;

async function save(p, data) {
	const file = path.join(OUT, decodeURIComponent(p));
	await fs.mkdir(path.dirname(file), { recursive: true });
	await fs.writeFile(file, data);
}

async function page(p) {
	const res = await fetch(ORIGIN + p, { redirect: 'follow' });
	if (!res.ok || !(res.headers.get('content-type') || '').includes('text/html')) return console.warn('skip page', p, res.status);
	let html = strip(await res.text());
	collect(html, p);
	html = prefix(html)
		.replace(/<meta name=['"]robots['"][^>]*>/g, '')
		.replace('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">')
		.replace(/(<body[^>]*>)/, `$1${BAR}`);
	await save(p.endsWith('/') ? p + 'index.html' : p + '/index.html', html);
}

async function asset(p) {
	const res = await fetch(ORIGIN + p);
	if (!res.ok) return console.warn('missing asset', p, res.status);
	if (/\.(css|js)$/i.test(p)) {
		let text = strip(await res.text());
		if (p.endsWith('.css')) collect(text, p);
		text = text.replace(/url\(\s*(["']?)\/(?!\/)/g, `url($1${BASE}/`).replace(/(href=["'])\/(?!\/)/g, `$1${BASE}/`);
		await save(p, text);
	} else {
		const buf = Buffer.from(await res.arrayBuffer());
		if (buf.length > MAX) return tooBig.push(p);
		await save(p, buf);
	}
}

await fs.rm(OUT, { recursive: true, force: true });
while (queue.length) {
	const p = queue.shift();
	if (done.has(p)) continue;
	done.add(p);
	await page(p);
}
// CSS can reference more assets (fonts, icons) – loop until no new ones appear.
const fetched = new Set();
for (let again = true; again;) {
	again = false;
	for (const a of [...assets]) {
		if (fetched.has(a)) continue;
		fetched.add(a); again = true;
		await asset(a);
	}
}
for (const p of done) {
	const file = path.join(OUT, decodeURIComponent(p), 'index.html');
	let html = await fs.readFile(file, 'utf8').catch(() => null);
	if (!html || !tooBig.some((b) => html.includes(BASE + b))) continue;
	for (const b of tooBig) html = html.split(BASE + b).join('https://alsby.dk' + b);
	await fs.writeFile(file, html);
}
if (tooBig.length) console.log('linked from alsby.dk (too big for GitHub):', tooBig.join(', '));
await save('/.nojekyll', '');
await save('/404.html', `<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Siden findes ikke</title><p style="font-family:system-ui;padding:2rem">Siden findes ikke i forhåndsvisningen. <a href="${BASE}/">Til forsiden</a></p>`);
console.log(`pages: ${done.size}, assets: ${fetched.size} -> ${OUT}`);
