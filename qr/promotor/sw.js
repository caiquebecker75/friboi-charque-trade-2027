/* Friboi+ · registro de execução: guarda a página para funcionar sem internet depois do primeiro acesso */
var CACHE='friboimais-v1';
var BASE=['./','../../assets/kv/friboi-br.webp','../../assets/logos/logo-branco.svg','../../assets/kv/selo100.webp'];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){return Promise.all(BASE.map(function(u){return c.add(u).catch(function(){});}));}).then(function(){return self.skipWaiting();}));
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==CACHE;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));
});
self.addEventListener('fetch',function(e){
  var req=e.request;
  if(req.method!=='GET') return;
  e.respondWith(fetch(req).then(function(res){
    if(res&&(res.ok||res.type==='opaque')){var cp=res.clone();caches.open(CACHE).then(function(c){c.put(req,cp);});}
    return res;
  }).catch(function(){
    return caches.match(req,{ignoreSearch:true}).then(function(r){return r||(req.mode==='navigate'?caches.match('./'):Response.error());});
  }));
});
