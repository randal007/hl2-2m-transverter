(function(){
var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))},st={},col=null,KEY="tvguide";
var say=function(t){document.getElementById("savestate").textContent=t};
try{st=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
function paint(){
  $("[data-c]").forEach(function(b){var v=st[b.dataset.c]||{};b.checked=!!v.done;b.closest(".ck").classList.toggle("on",!!v.done)});
  $("[data-r]").forEach(function(b){if(b!==document.activeElement)b.value=(st[b.dataset.r]||{}).reading||""});
  var n=0,d=0;
  $("details.stage").forEach(function(s){var c=$("[data-c]",s),k=c.filter(function(b){return b.checked}).length,p=s.querySelector(".pg");n+=c.length;d+=k;p.textContent=k===c.length?"Done":k+" of "+c.length;p.classList.toggle("ok",k===c.length)});
  document.getElementById("tot").textContent=d+" of "+n+" checks";
}
function keep(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
var q={};
function save(id,patch){
  st[id]=Object.assign({done:false,reading:""},st[id],patch,{at:new Date().toISOString()});keep();paint();
  if(!col)return;
  q[id]=(q[id]||Promise.resolve()).then(function(){return col.doc(id).set(Object.assign({},st[id]))}).then(function(){say("Saved to this guide, so they follow you to your other devices.")},function(){say("That one couldn't be saved to the guide. It's kept in this browser.")});
}
document.addEventListener("change",function(e){var t=e.target;if(t.dataset.c)save(t.dataset.c,{done:t.checked});else if(t.dataset.r)save(t.dataset.r,{reading:t.value.trim()})});
function go(){var h=location.hash.slice(1),e=h&&document.getElementById(h);if(!e)return;var d=e.closest("details");if(d&&!d.open){d.open=true;e.scrollIntoView()}}
addEventListener("hashchange",go);
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(a){var x=document.getElementById(a.getAttribute("href").slice(1)),d=x&&x.closest("details");if(d)d.open=true}});
var menu=document.getElementById("menu");
document.addEventListener("click",function(e){if(menu.open&&(!menu.contains(e.target)||e.target.closest(".mp a")))menu.open=false});
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&menu.open){menu.open=false;menu.querySelector("summary").focus()}});
paint();go();say("Saved in this browser.");
if(window.claude&&claude.use)claude.use("db").then(function(db){
  if(!db)return;col=db.collection("log");
  col.onSnapshot(function(s){s.docs.forEach(function(d){var v=d.data();if(v&&(!st[d.id]||!st[d.id].at||(v.at||"")>=st[d.id].at))st[d.id]={done:!!v.done,reading:String(v.reading||""),at:String(v.at||"")}});keep();paint();say("Saved to this guide, so they follow you to your other devices.")},function(){col=null;say("Saved in this browser only for now.")});
}).catch(function(){});
var tip=document.getElementById("tip"),NS="http://www.w3.org/2000/svg";
$("svg[data-h]").forEach(function(s){
  var h=JSON.parse(s.dataset.h),vb=s.viewBox.baseVal,l=document.createElementNS(NS,"path");l.setAttribute("class","cur");s.appendChild(l);
  function mv(e){var r=s.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*vb.width;if(x<h.l-8||x>h.r+8)return off();
    var v=h.x0+(x-h.l)/(h.r-h.l)*(h.x1-h.x0),k=0;h.x.forEach(function(a,i){if(Math.abs(a-v)<Math.abs(h.x[k]-v))k=i});
    var X=h.l+(h.x[k]-h.x0)/(h.x1-h.x0)*(h.r-h.l);l.setAttribute("d","M"+X+" "+h.t+"V"+h.b);
    tip.textContent="";var b=document.createElement("b");b.textContent=h.x[k]+h.u;tip.appendChild(b);
    h.s.forEach(function(q){var d=document.createElement("div"),i=document.createElement("i");i.className=q[1];d.appendChild(i);d.appendChild(document.createTextNode(q[0]+": "+String(q[2][k]).replace("-","−")+h.v));tip.appendChild(d)});
    tip.hidden=false;var w=tip.offsetWidth,g=tip.offsetHeight;tip.style.left=Math.max(6,Math.min(innerWidth-w-6,e.clientX+14))+"px";tip.style.top=Math.max(6,e.clientY-g-12)+"px"}
  function off(){tip.hidden=true;l.removeAttribute("d")}
  s.addEventListener("pointermove",mv);s.addEventListener("pointerdown",mv);s.addEventListener("pointerleave",off);
});
addEventListener("scroll",function(){tip.hidden=true},{passive:true});
})();
