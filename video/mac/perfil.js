// Foto de perfil de la serie: node video/mac/perfil.js salida.png
const {chromium}=require("playwright"),http=require("http"),fs=require("fs"),path=require("path");
const D=__dirname,M={".html":"text/html",".js":"text/javascript",".png":"image/png",".jpg":"image/jpeg"};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(D,decodeURIComponent(q.url.split("?")[0]));if(!f.startsWith(D)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{"content-type":M[path.extname(f)]||"application/octet-stream"});fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});const p=await b.newPage({viewport:{width:1080,height:1080}});
await p.goto(`http://127.0.0.1:${s.address().port}/trozos.html`);await p.waitForFunction("window.listo",null,{timeout:60000});await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>window.cargar([{w:"a",s:0,e:1}]));const u=await p.evaluate(()=>window.perfil());
await p.setContent(`<style>*{margin:0}body{width:1080px;height:1080px;overflow:hidden;background:radial-gradient(circle at 50% 42%,#3d8bff,#0a6cff 60%,#0052d6)}img{position:absolute;width:840px;left:122px;top:-202px;filter:drop-shadow(0 34px 34px rgba(0,20,70,.45))}</style><img src="${u}">`);
await p.waitForFunction(()=>document.querySelector("img").complete);await p.screenshot({path:process.argv[2]});await b.close();s.close()})()
