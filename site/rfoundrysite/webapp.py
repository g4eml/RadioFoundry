# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The Codeplug Editor as an installable web app (docs/dev/codeplug-editor.md, Installed app): a manifest and a
service worker next to each language's editor page, and the app icons.

The service worker's scope is the editor's directory, so installing it gives a window with the editor alone; the
rest of the site still opens in the browser. It keeps the editor's files for offline use:

  - static files (scripts, styles, icons): from the cache first. Their URLs carry the build's ?v= stamp, so a
    new build fetches new copies
  - the page and data/*.json: from the network first, the cached copy when offline

A new build changes the worker's text (its version and file list), so the browser installs it beside the old one;
it takes over once every window of the old one is closed, and then drops the old cache.
"""
import json
import os

from . import repo, social

ICON_SIZES = (192, 512)
# what the editor reads besides its page and site/static: the radio list and the release list
DATA = ("data/radios.json", "data/releases.json")
# the parts of static/ the editor uses (static/img/radios and the screenshots it doesn't)
STATIC_DIRS = ("static/js", "static/css", "static/vendor")
STATIC_FILES = ("static/img/icon.svg", "static/img/icon-32.png", "static/img/apple-touch-icon.png")
WORKER = "sw.js"
MANIFEST = "manifest.json"


def icon_name(size):
	return "static/img/app-%d.png" % size


def write_icons(out):
	"""The PNG icons a browser needs to offer the install (192 and 512 pixels), drawn from static/img/icon.svg."""
	with open(repo.path("site", "static", "img", "icon.svg"), encoding="utf-8") as f:
		svg = f.read()
	for size in ICON_SIZES:
		with open(os.path.join(out, icon_name(size)), "wb") as f:
			f.write(social.rasterize(svg, width=size, height=size))


def precache(out, version):
	"""The site-relative URLs the worker stores at install, as the pages ask for them (static files with ?v=)."""
	urls = []
	for d in STATIC_DIRS:
		for dirpath, dirs, files in sorted(os.walk(os.path.join(out, d))):
			dirs.sort()
			for f in sorted(files):
				if f.endswith((".js", ".css")):
					urls.append(os.path.relpath(os.path.join(dirpath, f), out).replace(os.sep, "/") + "?v=" + version)
	urls += [u + "?v=" + version for u in STATIC_FILES + tuple(icon_name(s) for s in ICON_SIZES)]
	urls += [u for u in DATA if os.path.exists(os.path.join(out, u))]
	return urls


def manifest(lang, dir_, name, short_name, description, root, version):
	"""The web app manifest of one language's editor; its URLs are relative to the manifest (codeplug/)."""
	return json.dumps({
		"id": "./",
		"name": name,
		"short_name": short_name,
		"description": description,
		"lang": lang,
		"dir": dir_,
		"start_url": "index.html",
		"scope": "./",
		"display": "standalone",
		"background_color": "#121417",
		"theme_color": "#121417",
		"icons": [{"src": "%s%s?v=%s" % (root, icon_name(s), version), "sizes": "%dx%d" % (s, s), "type": "image/png",
			   "purpose": "any"} for s in ICON_SIZES]
			 + [{"src": "%sstatic/img/icon.svg?v=%s" % (root, version), "sizes": "any", "type": "image/svg+xml",
			     "purpose": "any"}],
	}, indent=1, ensure_ascii=False) + "\n"


def worker(root, urls, version):
	"""The service worker of one language's editor: root leads from codeplug/ to the site's root."""
	with open(repo.path("site", "templates", "codeplug-sw.js"), encoding="utf-8") as f:
		src = f.read()
	return (src.replace('"__VERSION__"', json.dumps(version))
		.replace('"__ROOT__"', json.dumps(root))
		.replace('["__PRECACHE__"]', json.dumps(urls, indent=1)))
