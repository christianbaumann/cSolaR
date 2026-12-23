// Makes the portal installable. It stores nothing: without a connection the browser shows its error page.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));
