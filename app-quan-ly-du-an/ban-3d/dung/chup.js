// node chup.js t1,t2,.. cot rong ra.jpg  | chụp thử khung
// node chup.js R a b  | xuất khung a..b ra f/
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),{execSync}=require('child_process');
const MT={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
(async()=>{const sv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':MT[path.extname(f)]||'application/octet-stream','cache-control':'max-age=999'});r.end(b)})}).listen(0);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const pg=await br.newPage({viewport:{width:1080,height:1920}});const er=[];pg.on('pageerror',e=>er.push(e.message));pg.on('console',m=>m.type()==='error'&&!/GL Driver/.test(m.text())&&er.push(m.text()));
await pg.goto(`http://localhost:${sv.address().port}/index.html`);await pg.waitForFunction('window.ready',{timeout:40000}).catch(()=>{console.log('LOI',er.join('\n'));process.exit(1)});const dur=await pg.evaluate(()=>window.ready).catch(e=>{console.log('LOI',e.message);process.exit(1)});
const A=process.argv.slice(2);
if(A[0]==='R'){fs.mkdirSync('f',{recursive:true});for(let i=+A[1];i<Math.min(+A[2],Math.round(dur*24));i+=+(A[3]||1)){if(fs.existsSync(`f/${String(i).padStart(5,'0')}.jpg`))continue;await pg.evaluate(t=>seek(t),i/24+.0005);await pg.screenshot({path:`f/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}}
else{const T=A[0].split(',').map(Number);fs.mkdirSync('tt',{recursive:true});const F=[];for(const t of T){await pg.evaluate(t=>seek(t),t).catch(e=>er.push(t+': '+e.message));const f=`tt/_${process.pid}_${F.length}.jpg`;await pg.screenshot({path:f,type:'jpeg',quality:88});F.push(f)}
execSync(`montage ${F.map((f,i)=>`-label ${T[i]} ${f}`).join(' ')} -tile ${A[1]}x -geometry ${A[2]}x+4+4 -background black -fill white ${A[3]}`);F.forEach(f=>fs.unlinkSync(f))}
if(er.length)console.log('LOI',[...new Set(er)].slice(0,8).join('\n'));await br.close();sv.close()})();
