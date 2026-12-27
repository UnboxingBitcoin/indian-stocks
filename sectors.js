/* Sectors page (Markets › Sectors), Dec 27. User: a circle of the Indian market split by sector ("if IT is 20% of the market, so it
   takes the 20% of the circle"), and a bar of the last 30 years to scroll through "how the weightage of the sector changed".
   User chose NSE's own figures (option 1). Weights are Nifty 50's, from NSE Indices papers:
   - Nifty 50 white paper 2026, Exhibit 05: Dec 1995, 2005, 2009, 2014, 2019, 2025 (1995 and 2005 full market cap, later free-float)
   - Nifty 50 white paper 2024: 28 Mar 2024 (free-float)
   - 25 Years Journey of Nifty 50 (Jan 2022): 31 Dec 2015 and 15 Dec 2021, in NSE's older sector names, put into today's names:
     Consumer goods → FMCG, Pharma → Healthcare, Cement → Construction materials, Industrial manufacturing → Capital goods,
     Fertilisers & pesticides → Chemicals. */
(function(){
const SEC=[// key, name, colour
  ["fin","Financial Services","#1565c0"],["it","Information Technology","#8e24aa"],["oil","Oil, Gas & Fuels","#ef6c00"],
  ["fmcg","FMCG","#2e7d32"],["auto","Automobile","#00897b"],["met","Metals & Mining","#6d4c41"],["hc","Healthcare","#d81b60"],
  ["con","Construction","#f9a825"],["tel","Telecom","#00acc1"],["cd","Consumer Durables","#7cb342"],["pow","Power","#ff7043"],
  ["cs","Consumer Services","#5c6bc0"],["svc","Services","#90a4ae"],["cap","Capital Goods","#546e7a"],["cm","Construction Materials","#a1887f"],
  ["chem","Chemicals","#c0ca33"],["med","Media","#ec407a"],["tex","Textiles","#ab47bc"]];
const K=SEC.map(s=>s[0]);
const row=a=>Object.fromEntries(K.map((k,i)=>[k,a[i]||0]));
//                fin   it    oil   fmcg  auto  met   hc   con  tel  cd   pow  cs   svc  cap  cm   chem med  tex
const Y=[
 {y:1995,d:"Dec 1995",full:1,w:row([19.95,0,  10.41,18.99,12.23,10.92,2.70,4.46,0,  0,  2.00,1.85,2.35,0.60,5.53,0,  0.94,7.07])},
 {y:2005,d:"Dec 2005",full:1,w:row([12.79,20.00,25.03,8.01,6.83,5.49,4.19,1.84,6.32,0,  1.54,0,  1.07,3.12,2.47,0.48,0,  0.81])},
 {y:2009,d:"Dec 2009",w:row([22.65,12.57,17.89,6.09,5.24,8.81,2.37,8.24,4.05,0,  4.69,0,  0,  4.04,3.36,0,  0,  0])},
 {y:2014,d:"Dec 2014",w:row([31.74,15.72,9.25,10.48,9.29,4.03,6.05,4.58,1.74,0,  2.68,0,  0,  0.86,2.84,0.74,0,  0])},
 {y:2015,d:"Dec 2015",old:1,w:row([31.0,16.3,9.1, 10.1,9.9, 2.8, 7.3, 3.7, 2.2, 0,  2.6, 0,  0.8, 0.5, 2.8, 0,  0.8, 0])},
 {y:2019,d:"Dec 2019",w:row([41.98,12.77,12.51,11.24,5.72,3.25,2.11,3.19,2.15,0,  1.95,0,  0.56,0,  1.49,0.44,0,  0.64])},
 {y:2021,d:"15 Dec 2021",old:1,w:row([37.0,17.9,11.9,10.8,5.1, 3.4, 3.3, 3.0, 2.2, 0,  1.8, 0,  0.7, 0,  2.5, 0.5, 0,  0])},
 {y:2024,d:"28 Mar 2024",w:row([33.53,13.04,12.87,8.15,7.58,3.79,4.44,4.52,3.25,2.92,2.90,0,  1.00,0,  2.00,0,  0,  0])},
 {y:2025,d:"Dec 2025",w:row([36.56,10.41,10.44,6.44,6.98,3.73,4.15,4.02,4.92,2.45,2.32,2.47,1.81,1.22,2.08,0,  0,  0])}];
const Y0=1995,Y1=2025,SRC="https://niftyindices.com/docs/default-source/indices/nifty-50/nifty-50-whitepaper_2026.pdf";
const st={i:Y.length-1,hi:null,built:false};
const col=k=>SEC.find(s=>s[0]===k)[2],nm=k=>SEC.find(s=>s[0]===k)[1];
const f1=v=>(Math.round(v*10)/10).toFixed(1);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function arc(cx,cy,r0,r1,a0,a1){// a donut slice from angle a0 to a1 (radians, 0 = top, clockwise)
  if(a1-a0>=Math.PI*2-1e-6)a1=a0+Math.PI*2-1e-4;
  const p=(r,a)=>[cx+r*Math.sin(a),cy-r*Math.cos(a)],L=a1-a0>Math.PI?1:0;
  const [x0,y0]=p(r1,a0),[x1,y1]=p(r1,a1),[x2,y2]=p(r0,a1),[x3,y3]=p(r0,a0);
  return`M${x0.toFixed(2)} ${y0.toFixed(2)}A${r1} ${r1} 0 ${L} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}L${x2.toFixed(2)} ${y2.toFixed(2)}A${r0} ${r0} 0 ${L} 0 ${x3.toFixed(2)} ${y3.toFixed(2)}Z`}
function order(w){return K.filter(k=>w[k]>0).sort((a,b)=>w[b]-w[a])}
function pie(){const S=Y[st.i],w=S.w,tot=K.reduce((s,k)=>s+w[k],0);let a=0,h="";
  for(const k of order(w)){const a1=a+w[k]/tot*Math.PI*2,on=st.hi===k,mid=(a+a1)/2,dx=on?6*Math.sin(mid):0,dy=on?-6*Math.cos(mid):0;
    h+=`<path d="${arc(120+dx,120+dy,62,on?112:106,a,a1)}" fill="${col(k)}" data-k="${k}" opacity="${st.hi&&!on?.45:1}" stroke="var(--card)" stroke-width="1.2"><title>${esc(nm(k))} ${f1(w[k])}%</title></path>`;a=a1}
  const k=st.hi&&w[st.hi]>0?st.hi:order(w)[0];
  h+=`<text x="120" y="104" text-anchor="middle" class="sw-y">${S.y}</text><text x="120" y="128" text-anchor="middle" class="sw-p" fill="${col(k)}">${f1(w[k])}%</text><text x="120" y="148" text-anchor="middle" class="sw-n">${esc({it:"IT",cm:"Constr. Materials"}[k]||nm(k))}</text>`;
  return`<svg class="sw-pie" viewBox="0 0 240 240" role="img" aria-label="Nifty 50 sector weights, ${S.d}">${h}</svg>`}
function bar(){// one column per year from 1995 to 2025; the years with NSE figures are stacked by sector, the rest stay empty
  const W=10,H=96,n=Y1-Y0+1;let h="";
  for(let y=Y0;y<=Y1;y++){const x=(y-Y0)*W;h+=`<rect x="${x+1}" y="0" width="${W-2}" height="${H}" rx="1.5" class="sw-gap"/>`}
  Y.forEach((S,i)=>{const x=(S.y-Y0)*W,tot=K.reduce((s,k)=>s+S.w[k],0);let t=0;
    for(const k of K){if(!(S.w[k]>0))continue;const hh=S.w[k]/tot*H;h+=`<rect x="${x+1}" y="${(t).toFixed(2)}" width="${W-2}" height="${hh.toFixed(2)}" fill="${col(k)}" opacity="${i===st.i?(st.hi&&st.hi!==k?.4:1):(st.hi===k?.85:.38)}"/>`;t+=hh}
    if(i===st.i)h+=`<rect x="${x+.3}" y="-1.5" width="${W-.6}" height="${H+3}" rx="2" fill="none" class="sw-sel"/>`});
  for(const y of[1995,2005,2015,2025])h+=`<text x="${y===Y0?0:y===Y1?n*W:(y-Y0)*W+W/2}" y="${H+14}" text-anchor="${y===Y0?"start":y===Y1?"end":"middle"}" class="sw-ax">${y}</text>`;
  return`<svg class="sw-bar" id="sw-bar" viewBox="-2 -4 ${n*W+4} ${H+20}" preserveAspectRatio="none" role="slider" aria-label="Year" aria-valuemin="${Y0}" aria-valuemax="${Y1}" aria-valuenow="${Y[st.i].y}" tabindex="0">${h}</svg>`}
function list(){const S=Y[st.i],P=st.i>0?Y[st.i-1]:null;
  return order(S.w).map(k=>{const v=S.w[k],d=P?v-P.w[k]:null;
    return`<button class="sw-r${st.hi===k?" on":""}" data-k="${k}"><i style="background:${col(k)}"></i><span class="sw-nm">${esc(nm(k))}</span><b>${f1(v)}%</b>${d==null?"":`<span class="sw-d ${d>=0?"up":"dn"}">${d>=0?"+":""}${f1(d)}</span>`}</button>`}).join("")}
function note(){const S=Y[st.i];const a=[`Nifty 50, ${S.d}. ${S.full?"Full market cap.":"Free-float market cap."}`];
  if(S.old)a.push("NSE's older sector names, put into today's: consumer goods counted as FMCG (consumer durables inside it), pharma as healthcare.");
  return a.join(" ")}
function draw(){const el=document.getElementById("sw");if(!el)return;const S=Y[st.i],P=st.i>0?Y[st.i-1]:null;
  el.innerHTML=`<div class="row between"><h2>Sector weights</h2><span class="sub">Nifty 50 · NSE</span></div>
<div class="sw-top">${pie()}</div>
<div class="sw-yr"><button class="chip sw-st" data-s="-1" aria-label="Earlier year" ${st.i?"":"disabled"}>‹</button><b>${S.d}</b><button class="chip sw-st" data-s="1" aria-label="Later year" ${st.i<Y.length-1?"":"disabled"}>›</button></div>
${bar()}
<div class="sub sw-tip">Swipe along the bar to move through the years. NSE has figures for ${Y.map(x=>x.y).join(", ")}.</div>
<div class="sw-list">${P?`<div class="sub sw-vs">Change since ${P.y}</div>`:""}${list()}</div>
<div class="sub sw-note">${esc(note())} Source: <a href="${SRC}" target="_blank" rel="noopener">NSE Indices, Nifty 50 white papers</a>.</div>`}
function pick(i){i=Math.max(0,Math.min(Y.length-1,i));if(i!==st.i){st.i=i;draw();try{navigator.vibrate&&navigator.vibrate(5)}catch(e){}}}
function yearAt(b,cx){const r=b.getBoundingClientRect(),vb=b.viewBox.baseVal,x=vb.x+(cx-r.left)/r.width*vb.width,y=Y0+x/10-.5;
  let best=0;Y.forEach((S,i)=>{if(Math.abs(S.y-y)<Math.abs(Y[best].y-y))best=i});return best}
function bind(){const el=document.getElementById("sw");if(!el||el._b)return;el._b=1;
  el.addEventListener("click",e=>{const s=e.target.closest(".sw-st");if(s){pick(st.i+ +s.dataset.s);return}
    const r=e.target.closest("[data-k]");if(r){st.hi=st.hi===r.dataset.k?null:r.dataset.k;draw()}});
  let drag=false;
  el.addEventListener("pointerdown",e=>{const b=e.target.closest("#sw-bar");if(!b)return;drag=true;try{b.setPointerCapture(e.pointerId)}catch(x){}pick(yearAt(b,e.clientX))});
  el.addEventListener("pointermove",e=>{if(!drag)return;const b=document.getElementById("sw-bar");if(b)pick(yearAt(b,e.clientX))});
  ["pointerup","pointercancel"].forEach(ev=>el.addEventListener(ev,()=>{drag=false}));
  el.addEventListener("keydown",e=>{if(!e.target.closest("#sw-bar"))return;if(e.key==="ArrowLeft"){pick(st.i-1);e.preventDefault()}if(e.key==="ArrowRight"){pick(st.i+1);e.preventDefault()}})}
window.secRender=function(){bind();draw()};
window.SECTORS={Y,SEC};
})();
