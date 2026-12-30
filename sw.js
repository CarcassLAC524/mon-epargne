// Garde l'appli dans le téléphone. Aucune donnée personnelle ne passe ici.
const C='mon-epargne-764d2f22cb',F=['./','app.css','app.js','catalogue.txt','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
// Dès que tout est téléchargé, la nouvelle version prend la place de l'ancienne : l'iPhone n'attend pas la fermeture.
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('mon-epargne-')&&x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
 // Les cours : toujours les plus récents, sinon les derniers reçus.
 if(new URL(e.request.url).pathname.endsWith('/cours.json')){e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open('cours-epargne').then(c=>c.put('cours.json',k)))}return r}).catch(()=>caches.open('cours-epargne').then(c=>c.match('cours.json')).then(r=>r||Response.error())));return}
 e.respondWith(caches.open(C).then(c=>c.match(e.request.mode==='navigate'?'./':e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))});
