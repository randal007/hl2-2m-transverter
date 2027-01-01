// node shoot.mjs view w h out.png ['{"at":[],"dist":..,"js":"..."}']  accumulates many jittered-light frames for soft shadows
import {spawn} from 'node:child_process'; import {writeFileSync,rmSync} from 'node:fs'; import {tmpdir} from 'node:os'; import {fileURLToPath} from 'node:url';
const DOCS=fileURLToPath(new URL('../../docs',import.meta.url));
const [view,w,h,out,opt='{}']=process.argv.slice(2),o=JSON.parse(opt),port=9300+Math.floor(Math.random()*500);
const srv=spawn('python3',['-m','http.server',String(port+600),'--bind','127.0.0.1','-d',DOCS],{stdio:'ignore'});
const ch=spawn('chromium',['--headless=new','--no-sandbox','--enable-gpu','--use-angle=vulkan','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--hide-scrollbars',`--remote-debugging-port=${port}`,`--user-data-dir=${tmpdir()}/shoot-${port}`,`--window-size=${w},${h}`,'about:blank'],{stdio:'ignore'});
const done=c=>{srv.kill();ch.once('exit',()=>{rmSync(`${tmpdir()}/shoot-${port}`,{recursive:true,force:true,maxRetries:5});process.exit(c)});ch.kill()}; const zz=ms=>new Promise(r=>setTimeout(r,ms));
try{
 let t; for(let i=0;i<60;i++){try{t=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');if(t)break}catch{}await zz(200)}
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0;const wait={};
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)wait[d.id]?.(d.result||d);else if(d.method==='Runtime.exceptionThrown')console.log('EXC',d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);else if(d.method==='Runtime.consoleAPICalled')console.log('LOG',d.params.args.map(a=>a.value||a.description).join(' ').slice(0,400))};
 const cmd=(method,params={})=>new Promise(r=>{wait[++id]=r;ws.send(JSON.stringify({id,method,params}))});
 const ev=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)console.log('ERR',r.exceptionDetails.exception?.description);return r.result?.value};
 await cmd('Runtime.enable'); await cmd('Page.enable'); await cmd('Emulation.setDeviceMetricsOverride',{width:+w,height:+h,deviceScaleFactor:o.dpr||1,mobile:!!o.mobile});
 if(o.dark)await cmd('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:'dark'}]});
 await cmd('Page.navigate',{url:o.url||`http://127.0.0.1:${port+600}/model.html${o.live?'#'+view:'?shot='+view}`});
 if(o.live||o.url){await zz(o.wait||4000);if(o.js)console.log(await ev(o.js));await zz(o.after||600);const r=await cmd('Page.captureScreenshot',{format:'png'});writeFileSync(out,Buffer.from(r.data,'base64'));done(0)}
 for(let i=0;i<100&&!(await ev('!!window.studio'));i++)await zz(200);
 const data=await ev(`(async()=>{const s=studio,{THREE,scene,cam,ctl,gl,sun,fill,floor}=s,o=${JSON.stringify(o)},W=${w},H=${h};
  await new Promise(r=>setTimeout(r,400));
  if(o.at){cam.position.fromArray(o.at).normalize().multiplyScalar(o.dist).add(ctl.target)} if(o.pan){const p=new THREE.Vector3().fromArray(o.pan);cam.position.add(p);ctl.target.add(p)} if(o.fov){cam.fov=o.fov;cam.updateProjectionMatrix()}
  cam.lookAt(ctl.target);cam.updateMatrixWorld(); if(o.js)eval(o.js);
  const ang=o.dbg?1:0; console.log(gl.getContext().getParameter(gl.getContext().getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL));
  const N=o.n||96,acc=new Float32Array(W*H*4),base=sun.position.clone(),i0=sun.intensity,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d',{willReadFrequently:true});
  // about 55 % of the frames come from a soft key light, the rest from all over the sky, which makes contact shadows
  for(let k=0;k<N;k++){const key=k%9<5,a=k*2.399963,r=Math.sqrt((k+.5)/N);
   if(key){sun.position.copy(base).add(new THREE.Vector3(Math.cos(a)*r*70,Math.sin(a*1.7)*r*40,Math.sin(a)*r*70));sun.intensity=i0*1.25}
   else{const y=1-((k*.61803)%1)*.88;const q=Math.sqrt(1-y*y);sun.position.set(Math.cos(a)*q*420,y*420,Math.sin(a)*q*420);sun.intensity=i0*.75}
   cam.setViewOffset(W,H,((k*.7548)%1)-.5,((k*.5698)%1)-.5,W,H);
   gl.render(scene,cam);x.clearRect(0,0,W,H);x.drawImage(gl.domElement,0,0);const d=x.getImageData(0,0,W,H).data;for(let i=0;i<d.length;i+=4){const al=d[i+3];acc[i]+=d[i]*al;acc[i+1]+=d[i+1]*al;acc[i+2]+=d[i+2]*al;acc[i+3]+=al}}
  const im=x.createImageData(W,H);for(let i=0;i<acc.length;i+=4){const al=acc[i+3]||1;im.data[i]=acc[i]/al;im.data[i+1]=acc[i+1]/al;im.data[i+2]=acc[i+2]/al;im.data[i+3]=acc[i+3]/N}
  x.putImageData(im,0,0);return c.toDataURL('image/png').split(',')[1]})()`);
 if(data)writeFileSync(out,Buffer.from(data,'base64')); done(data?0:1)
}catch(e){console.log(e);done(1)}
