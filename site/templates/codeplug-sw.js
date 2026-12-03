// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The Codeplug Editor's service worker, written next to each language's editor page by site/rfoundrysite/webapp.py,
// which fills in the version, the way to the site's root and the files to keep. It lets the installed editor start
// with no network. It never touches another site's requests (RadioID.net and its proxies go straight through).

const VERSION = "__VERSION__";
const ROOT = new URL("__ROOT__", self.registration.scope).href;
const CACHE = "rfoundry-cps-" + VERSION;
const PRECACHE = ["__PRECACHE__"];

self.addEventListener("install", (e) => {
	e.waitUntil(caches.open(CACHE).then((c) => c.addAll(["index.html", ...PRECACHE.map((u) => ROOT + u)])));
});

// the old build's cache goes once this one takes over (every window of the old one closed)
self.addEventListener("activate", (e) => {
	e.waitUntil(caches.keys().then((keys) => Promise.all(
		keys.filter((k) => k.startsWith("rfoundry-cps-") && k !== CACHE).map((k) => caches.delete(k)))));
});

async function fromNetwork(req) {
	try {
		const res = await fetch(req);
		if (res.ok) (await caches.open(CACHE)).put(req, res.clone());
		return res;
	} catch (err) {
		const c = await caches.open(CACHE);
		// the editor opened as codeplug/ rather than codeplug/index.html: the same page
		const hit = (await c.match(req)) || (req.mode === "navigate" && (await c.match("index.html")));
		if (hit) return hit;
		throw err;
	}
}

async function fromCache(req) {
	const c = await caches.open(CACHE);
	// a module loaded with import("./x.js") has no ?v= stamp: this build's copy is the one
	const hit = (await c.match(req)) || (await c.match(req, { ignoreSearch: true }));
	if (hit) return hit;
	const res = await fetch(req);
	if (res.ok) c.put(req, res.clone());
	return res;
}

self.addEventListener("fetch", (e) => {
	const req = e.request;
	if (req.method !== "GET" || !req.url.startsWith(ROOT)) return;
	const path = req.url.slice(ROOT.length);
	if (path.startsWith("static/")) e.respondWith(fromCache(req));
	else if (req.mode === "navigate" || path.startsWith("data/") || req.url.startsWith(self.registration.scope)) e.respondWith(fromNetwork(req));
});
