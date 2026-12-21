const cacheName='krikbuzz-shell-v1'
const files=['/','/manifest.webmanifest','/cricket.svg']
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll(files)).then(()=>self.skipWaiting())))
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()))
self.addEventListener('fetch',e=>{
 const url=new URL(e.request.url)
 if(e.request.method!=='GET'||url.origin!==location.origin||!files.includes(url.pathname))return
 e.respondWith((async()=>{
   const cache=await caches.open(cacheName)
   try{
    const response=await fetch(e.request)
    if(response.ok)await cache.put(url.pathname,response.clone())
    return response
   }catch{return (await cache.match(url.pathname))||Response.error()}
 })())
})
