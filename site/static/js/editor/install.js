// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The Codeplug Editor as an installed app (site/rfoundrysite/webapp.py): registers the page's service worker, which
// keeps the editor for offline use, and shows the Install button when the browser offers to install the app.

const button = document.getElementById("install-app");
let offer = null;

if ("serviceWorker" in navigator) {
	// sw.js sits beside this page: its scope is the editor alone
	navigator.serviceWorker.register("sw.js").catch((e) => console.warn("codeplug editor: no offline copy:", e));
}

// Chromium fires this when the app can be installed and isn't yet; other browsers never do, and the button stays hidden
window.addEventListener("beforeinstallprompt", (e) => {
	e.preventDefault();
	offer = e;
	if (button) button.hidden = false;
});

window.addEventListener("appinstalled", () => {
	offer = null;
	if (button) button.hidden = true;
});

button?.addEventListener("click", async () => {
	if (!offer) return;
	const ask = offer;
	offer = null;
	button.hidden = true;
	await ask.prompt();
});
