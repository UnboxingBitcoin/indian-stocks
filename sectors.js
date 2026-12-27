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
  ["chem","Chemicals","#c0ca33"],["med","Media","#ec407a"],["tex","Textiles","#ab47bc"],
  ["rlt","Realty","#e53935"],["div","Diversified","#9e9d24"],["for","Forest Materials","#558b2f"],["oth","Other","#bdbdbd"]];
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
 {y:2025,d:"Dec 2025",w:row([36.56,10.41,10.44,6.44,6.98,3.73,4.15,4.02,4.92,2.45,2.32,2.47,1.81,1.22,2.08,0,  0,  0])},
 {y:2026,d:"24 Dec 2026",calc:1,w:row([39.49, 7.66, 8.63, 5.51, 6.55, 3.88, 4.93, 4.23, 5.06, 2.65, 2.33, 3.44, 2.17, 1.27, 2.21, 0, 0, 0])}];
/* Dec 27 (user: "can't we build for the latest date? ... Why can't you access all the data and compare it yourself"): each Nifty 50
   company's weight at the 24 Dec 2026 close, worked out by Claude: the full list of weights published by an index fund for 19 Aug 2026
   (Taurus Mutual Fund), moved forward by each share's closing price on 30 Nov and 24 Dec 2026 (NSE bhavcopy; Tech Mahindra's prices
   doubled for its 1:1 change on 30 Nov). Wipro left and BSE joined on 30 Sep 2026; BSE's weight is the one that makes Financial Services
   39.18% on 30 Nov, as NSE's factsheet says. Checked against NSE's 30 Nov factsheet: each of the top 10 companies within 0.1 points,
   each sector within 0.15. The 2026 sector weights above are these companies added up. Update both together. */
const CO=[["HDFCBANK", "HDFC Bank", "fin", 11.3],
 ["ICICIBANK", "ICICI Bank", "fin", 10.01],
 ["RELIANCE", "Reliance Industries", "oil", 7.12],
 ["BHARTIARTL", "Bharti Airtel", "tel", 5.06],
 ["LT", "Larsen & Toubro", "con", 4.23],
 ["SBIN", "State Bank of India", "fin", 3.87],
 ["AXISBANK", "Axis Bank", "fin", 3.43],
 ["INFY", "Infosys", "it", 3.26],
 ["KOTAKBANK", "Kotak Mahindra Bank", "fin", 3.22],
 ["M&M", "Mahindra & Mahindra", "auto", 2.64],
 ["ETERNAL", "Eternal (Zomato)", "cs", 2.53],
 ["BAJFINANCE", "Bajaj Finance", "fin", 2.47],
 ["ITC", "ITC", "fmcg", 2.46],
 ["TCS", "TCS", "it", 2.17],
 ["SUNPHARMA", "Sun Pharma", "hc", 1.94],
 ["TITAN", "Titan", "cd", 1.69],
 ["HINDUNILVR", "Hindustan Unilever", "fmcg", 1.62],
 ["MARUTI", "Maruti Suzuki", "auto", 1.48],
 ["BSE", "BSE", "fin", 1.46],
 ["NTPC", "NTPC", "pow", 1.29],
 ["BEL", "Bharat Electronics", "cap", 1.27],
 ["HCLTECH", "HCL Technologies", "it", 1.26],
 ["ULTRACEMCO", "UltraTech Cement", "cm", 1.2],
 ["HINDALCO", "Hindalco", "met", 1.15],
 ["ADANIPORTS", "Adani Ports", "svc", 1.14],
 ["TATASTEEL", "Tata Steel", "met", 1.12],
 ["JSWSTEEL", "JSW Steel", "met", 1.05],
 ["SHRIRAMFIN", "Shriram Finance", "fin", 1.05],
 ["POWERGRID", "Power Grid", "pow", 1.04],
 ["INDIGO", "InterGlobe Aviation", "svc", 1.03],
 ["GRASIM", "Grasim", "cm", 1.01],
 ["BAJAJ-AUTO", "Bajaj Auto", "auto", 0.99],
 ["EICHERMOT", "Eicher Motors", "auto", 0.99],
 ["TECHM", "Tech Mahindra", "it", 0.97],
 ["ASIANPAINT", "Asian Paints", "cd", 0.96],
 ["BAJAJFINSV", "Bajaj Finserv", "fin", 0.91],
 ["TRENT", "Trent", "cs", 0.91],
 ["APOLLOHOSP", "Apollo Hospitals", "hc", 0.84],
 ["COALINDIA", "Coal India", "oil", 0.79],
 ["NESTLEIND", "Nestle India", "fmcg", 0.79],
 ["CIPLA", "Cipla", "hc", 0.75],
 ["ONGC", "ONGC", "oil", 0.72],
 ["DRREDDY", "Dr. Reddy's", "hc", 0.7],
 ["MAXHEALTH", "Max Healthcare", "hc", 0.7],
 ["SBILIFE", "SBI Life", "fin", 0.67],
 ["TATACONSUM", "Tata Consumer", "fmcg", 0.64],
 ["JIOFIN", "Jio Financial", "fin", 0.57],
 ["ADANIENT", "Adani Enterprises", "met", 0.56],
 ["HDFCLIFE", "HDFC Life", "fin", 0.53],
 ["TMPV", "Tata Motors PV", "auto", 0.45]];
const Y0=1995,Y1=2026,SRC="https://niftyindices.com/docs/default-source/indices/nifty-50/nifty-50-whitepaper_2026.pdf";
const st={i:Y.length-1,hi:null,co:null,mode:"now",ix:"sec"};
const LAST=Y.length-1;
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
  for(const y of[1995,2005,2015,2026])h+=`<text x="${y===Y0?0:y===Y1?n*W:(y-Y0)*W+W/2}" y="${H+14}" text-anchor="${y===Y0?"start":y===Y1?"end":"middle"}" class="sw-ax">${y}</text>`;
  return`<svg class="sw-bar" id="sw-bar" viewBox="-2 -4 ${n*W+4} ${H+20}" preserveAspectRatio="none" role="slider" aria-label="Year" aria-valuemin="${Y0}" aria-valuemax="${Y1}" aria-valuenow="${Y[st.i].y}" tabindex="0">${h}</svg>`}
function list(){const S=Y[st.i],P=st.i>0?Y[st.i-1]:null;
  return order(S.w).map(k=>{const v=S.w[k],d=P?v-P.w[k]:null;
    return`<button class="sw-r${st.hi===k?" on":""}" data-k="${k}"><i style="background:${col(k)}"></i><span class="sw-nm">${esc(nm(k))}</span><b>${f1(v)}%</b>${d==null?"":`<span class="sw-d ${d>=0?"up":"dn"}">${d>=0?"+":""}${f1(d)}</span>`}</button>`}).join("")}
function note(){const S=Y[st.i];const a=[`Nifty 50, ${S.d}. ${S.full?"Full market cap.":"Free-float market cap."}`];
  if(S.calc)a.push("Worked out from each company's weight on 19 Aug 2026 and its closing prices since. It matches NSE's 30 Nov 2026 factsheet within 0.15 points for every sector.");
  if(S.old)a.push("NSE's older sector names, put into today's: consumer goods counted as FMCG (consumer durables inside it), pharma as healthcare.");
  return a.join(" ")}
/* company pie: a sector's companies, each company over 0.5% of the Nifty 50 named beside its slice (user: "whoever has ... more than
   maybe 0.5% of share, that will be represented on the chart with the name of the company. I can tap on the pie chart") */
const SHORT={SBIN:"SBI",KOTAKBANK:"Kotak Bank",SHRIRAMFIN:"Shriram Fin.",RELIANCE:"Reliance",LT:"L&T",BHARTIARTL:"Airtel",HINDUNILVR:"HUL",
  MARUTI:"Maruti",APOLLOHOSP:"Apollo Hosp.",MAXHEALTH:"Max Health",ADANIENT:"Adani Ent.",INDIGO:"IndiGo",ULTRACEMCO:"UltraTech",
  TATACONSUM:"Tata Consumer",TMPV:"Tata Motors PV",HCLTECH:"HCL Tech",EICHERMOT:"Eicher",NESTLEIND:"Nestle",ETERNAL:"Eternal",HDFCBANK:"HDFC Bank",
  BEL:"BEL",SUNPHARMA:"Sun Pharma",ADANIPORTS:"Adani Ports",POWERGRID:"Power Grid",INFY:"Infosys",DRREDDY:"Dr Reddy's",BAJFINANCE:"Bajaj Finance",TATASTEEL:"Tata Steel",ASIANPAINT:"Asian Paints",TECHM:"Tech Mahindra","M&M":"M&M",
  ICICIBANK:"ICICI Bank",AXISBANK:"Axis Bank",FEDERALBNK:"Federal Bank",INDUSINDBK:"IndusInd",IDFCFIRSTB:"IDFC First",AUBANK:"AU Bank",
  BANKBARODA:"BoB",PNB:"PNB",CANBK:"Canara Bank",UNIONBANK:"Union Bank",YESBANK:"Yes Bank",ITC:"ITC",MCX:"MCX",PAYTM:"Paytm",
  ICICIAMC:"ICICI AMC",ICICIGI:"ICICI Lombard",GROWW:"Groww",MEESHO:"Meesho",LENSKART:"Lenskart",INDHOTEL:"Indian Hotels",
  LAURUSLABS:"Laurus Labs",COFORGE:"Coforge",PERSISTENT:"Persistent",HEROMOTOCO:"Hero Moto",BHEL:"BHEL",NAVINFLUOR:"Navin Fluorine",
  SONACOMS:"Sona BLW",ATHERENERG:"Ather",WELCORP:"Welspun Corp",SAILIFE:"Sai Life",KARURVYSYA:"Karur Vysya",CDSL:"CDSL",
  DELHIVERY:"Delhivery",GLAND:"Gland",RBLBANK:"RBL Bank",CUPID:"Cupid"};
const CCOL=["#1565c0","#ef6c00","#2e7d32","#8e24aa","#00897b","#d81b60","#f9a825","#6d4c41","#00acc1","#5c6bc0","#7cb342","#ff7043","#546e7a","#ab47bc"];
/* one pie of companies: L = [[symbol, name, colour, weight]]; every company over `min`% is named beside its slice, and when one side runs
   out of room the biggest companies keep their names */
const lab=(sym,n)=>{if(SHORT[sym])return SHORT[sym];let t=String(n).replace(/\s+(Ltd\.?|Limited)$/i,"").replace(/\s+(Co\.|Company)$/i,"").replace(/\s+\(India\)$/i,"");return t.length>11?t.slice(0,10).trim()+"…":t};
function cPie(L,cTop,cSub,aria,min,sub,maxLab){const tot=L.reduce((s,c)=>s+c[3],0),big=L.length>16,H=big?440:300,cx=180,cy=H/2,R1=big?122:92,R0=Math.round(R1*.52);let a=0,h="",labs=[];
  L.forEach(c=>{const a1=a+c[3]/tot*Math.PI*2,on=st.hi===c[0],mid=(a+a1)/2,dx=on?5*Math.sin(mid):0,dy=on?-5*Math.cos(mid):0;
    h+=`<path d="${arc(cx+dx,cy+dy,R0,on?R1+5:R1,a,a1)}" fill="${c[2]}" data-c="${c[0]}" opacity="${st.hi&&!on?.45:1}" stroke="var(--card)" stroke-width="${big?.8:1.2}"><title>${esc(c[1])} ${c[3].toFixed(2)}%</title></path>`;
    if(c[3]>=min)labs.push({c,mid,side:Math.sin(mid)>=0?1:-1,y:cy-(R1+10)*Math.cos(mid)});a=a1});
  if(maxLab&&labs.length>maxLab)labs=labs.sort((p,q)=>q.c[3]-p.c[3]).slice(0,maxLab);
  const slots=Math.floor((H-14)/14);
  for(const sd of[1,-1]){let g=labs.filter(l=>l.side===sd);if(g.length>slots)g=g.sort((p,q)=>q.c[3]-p.c[3]).slice(0,slots);
    g.sort((p,q)=>p.y-q.y);let last=-1e9;for(const l of g){l.ly=Math.max(l.y,last+14,9);last=l.ly}
    const over=g.length?g[g.length-1].ly-(H-6):0;if(over>0){g.forEach(l=>l.ly-=over);for(let i=0;i<g.length;i++)g[i].ly=Math.max(g[i].ly,9+i*14)}
    for(const l of g){const ax=cx+(R1+2)*Math.sin(l.mid),ay=cy-(R1+2)*Math.cos(l.mid),ex=cx+sd*(R1+18),tx=cx+sd*(R1+22);
      h+=`<polyline points="${ax.toFixed(1)},${ay.toFixed(1)} ${ex.toFixed(1)},${l.ly.toFixed(1)} ${(ex+sd*3).toFixed(1)},${l.ly.toFixed(1)}" fill="none" stroke="${l.c[2]}" stroke-width="1"/><text x="${tx.toFixed(1)}" y="${(l.ly+3.5).toFixed(1)}" text-anchor="${sd>0?"start":"end"}" class="sw-lab${st.hi===l.c[0]?" on":""}" data-c="${l.c[0]}">${esc(lab(l.c[0],l.c[1]))}</text>`}}
  const sel=L.find(c=>c[0]===st.hi);
  h+=sel?`<text x="${cx}" y="${cy-4}" text-anchor="middle" class="sw-p2">${sel[3].toFixed(2)}%</text><text x="${cx}" y="${cy+13}" text-anchor="middle" class="sw-n">${esc(sub)}</text>`
        :`<text x="${cx}" y="${cy-4}" text-anchor="middle" class="sw-p2">${cTop}</text><text x="${cx}" y="${cy+13}" text-anchor="middle" class="sw-n">${esc(cSub)}</text>`;
  return`<svg class="sw-cpie" viewBox="-40 0 440 ${H}" role="img" aria-label="${esc(aria)}">${h}</svg>`}
const N50NOTE=`Weights at the 24 Dec 2026 close, worked out from each company's weight on 19 Aug 2026 (an index fund's published list) and its NSE closing prices since. BSE joined and Wipro left on 30 Sep 2026. Checked against NSE's 30 Nov 2026 factsheet: each top-10 company within 0.1 points. Source: <a href="https://www.niftyindices.com/Factsheet/Ind_Nifty50.pdf" target="_blank" rel="noopener">NSE Nifty 50 factsheet</a>.`;
function coDraw(el){const k=st.co,L=CO.filter(c=>c[2]===k).sort((a,b)=>b[3]-a[3]).map((c,i)=>[c[0],c[1],CCOL[i%CCOL.length],c[3]]),tot=L.reduce((s,c)=>s+c[3],0);
  el.innerHTML=`<div class="row between"><button class="chip sw-back" aria-label="Back to all sectors">‹ All sectors</button><span class="sub">${Y[LAST].d}</span></div>
<div class="sw-cht"><i style="background:${col(k)}"></i><b>${esc(nm(k))}</b><span>${f1(tot)}% of Nifty 50</span></div>
<div class="sw-top">${cPie(L,f1(tot)+"%",`${L.length} ${L.length===1?"company":"companies"}`,nm(k)+" companies",0.5,"of Nifty 50")}</div>
<div class="sub sw-tip">Tap a slice or a name to see that company. Names show for companies over 0.5% of the Nifty 50.</div>
<div class="sw-list"><div class="sub sw-vs">of Nifty 50 · of sector</div>${L.map(c=>`<button class="sw-r${st.hi===c[0]?" on":""}" data-c="${c[0]}"><i style="background:${c[2]}"></i><span class="sw-nm">${esc(c[1])}</span><b>${c[3].toFixed(2)}%</b><span class="sw-d">${f1(c[3]/tot*100)}%</span></button>`).join("")}</div>
<div class="sub sw-note">${N50NOTE}</div>`}
/* Dec 27 (user: "give me the current pie chart only, and with the button there, if I press there, then it opens on the historical pie
   chart ... We also want a pie chart of the Nifty 50, the Bank Nifty, Nifty 500 ... mid cap, small cap"): the page opens on today's pie;
   History opens the timeline; the chips switch between the sector pie and each index's companies. */
const IX=[["sec","Sectors"],["n50","Nifty 50"],["bank","Bank"],["n500","Nifty 500"],["mid150","Midcap 150"],["sml250","Smallcap 250"]];
/* Dec 27 (user chose "Use the filings"): Nifty Bank, 500, Midcap 150 and Smallcap 250 come from the weekly Index weights job
   (scripts/index_weights.py → weights.json on the weights branch): each company's free float (shares outside the promoter holding in
   its latest shareholding filing, via Yahoo Finance) times its last close. An estimate; VAL says how close it came to NSE's factsheet. */
const WURL="https://raw.githubusercontent.com/UnboxingBitcoin/indian-stocks/weights/weights.json";
let W=null,wErr=false,wBusy=false;
function wLoad(){if(W||wBusy)return;wBusy=true;wErr=false;
  fetch(WURL,{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{W=j}).catch(()=>{wErr=true}).finally(()=>{wBusy=false;if(st.ix!=="sec"&&st.ix!=="n50")draw()})}
const IND={"financial services":"fin","information technology":"it","oil gas & consumable fuels":"oil","fast moving consumer goods":"fmcg",
  "automobile and auto components":"auto","metals & mining":"met","healthcare":"hc","construction":"con","telecommunication":"tel",
  "consumer durables":"cd","power":"pow","consumer services":"cs","services":"svc","capital goods":"cap","construction materials":"cm",
  "chemicals":"chem","media entertainment & publication":"med","textiles":"tex","realty":"rlt","diversified":"div","forest materials":"for"};
const secOf=ind=>IND[String(ind||"").toLowerCase().trim()]||"oth";
const VAL={// how close the 24 Dec 2026 estimate came to NSE's own factsheets of 30 Nov 2026 (prices moved in between)
  bank:`Checked against <a href="https://www.niftyindices.com/Factsheet/ind_nifty_bank.pdf" target="_blank" rel="noopener">NSE's 30 Nov 2026 factsheet</a>: the same top 10 banks, each within 1.3 points (0.6 on average).`,
  n500:`Checked against <a href="https://www.niftyindices.com/Factsheet/ind_nifty_500.pdf" target="_blank" rel="noopener">NSE's 30 Nov 2026 factsheet</a>: the same top 10 companies, each within 0.35 points (0.14 on average).`,
  mid150:`Checked against <a href="https://www.niftyindices.com/Factsheet/ind_nifty_midcap_150.pdf" target="_blank" rel="noopener">NSE's 30 Nov 2026 factsheet</a>: 9 of NSE's top 10 are in this top 10, each within 0.55 points (0.2 on average).`,
  sml250:`Checked against <a href="https://www.niftyindices.com/Factsheet/ind_nifty_smallcap_250.pdf" target="_blank" rel="noopener">NSE's 30 Nov 2026 factsheet</a>: 9 of NSE's top 10 are in this top 10, each within 0.4 points (0.18 on average).`};
const fd=d=>{const m=/^(\d{4})-(\d\d)-(\d\d)/.exec(d||"");return m?`${+m[3]} ${"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")[m[2]-1]} ${m[1]}`:d||""};
function wDraw(el,k){const nmI=(IX.find(x=>x[0]===k)||[])[1];
  if(!W){if(!wErr)wLoad();el.innerHTML=`${ixHead()}<div class="sub sw-tip">${wErr?`Couldn't load the company weights just now. <button class="chip sw-retry">Try again</button>`:"Loading the company weights…"}</div>`;return}
  const D=W.idx&&W.idx[k];
  if(!D){el.innerHTML=`${ixHead()}<div class="sub sw-tip">The ${esc(nmI)} weights aren't ready yet. They're worked out every Saturday.</div>`;return}
  const R=D.rows.map(r=>({s:r[0],n:r[1],k:secOf(r[2]),w:r[3]})),bank=k==="bank";
  const sw={};R.forEach(r=>{sw[r.k]=(sw[r.k]||0)+r.w});const so=Object.keys(sw).sort((a,b)=>sw[b]-sw[a]);
  const L=bank?R.map((r,i)=>[r.s,r.n,CCOL[i%CCOL.length],r.w]):R.slice().sort((a,b)=>so.indexOf(a.k)-so.indexOf(b.k)||b.w-a.w).map(r=>[r.s,r.n,col(r.k),r.w]);
  const cmap=Object.fromEntries(L.map(c=>[c[0],c[2]])),show=st.all?R:R.slice(0,30),day=fd(W.asof);
  el.innerHTML=`${ixHead()}<div class="row between sw-t"><b>${esc(D.name)} companies</b><span class="sub">${esc(day)} · estimate</span></div>
<div class="sw-top">${cPie(L,String(R.length),"companies",D.name+" companies",bank?0.5:0.8,"of "+D.name,bank?0:20)}</div>
<div class="sub sw-tip">${bank?"":"Slices are grouped by sector, in the sector's colour, with names where there is room. "}Tap a slice or a name to see that company.</div>
${bank?"":`<div class="sw-list"><div class="sub sw-vs">Sectors</div>${so.map(s=>`<div class="sw-r sw-rs"><i style="background:${col(s)}"></i><span class="sw-nm">${esc(nm(s))}</span><b>${f1(sw[s])}%</b></div>`).join("")}</div>`}
<div class="sw-list"><div class="sub sw-vs">of ${esc(D.name)}</div>${show.map(r=>`<button class="sw-r${st.hi===r.s?" on":""}" data-c="${esc(r.s)}"><i style="background:${cmap[r.s]}"></i><span class="sw-nm">${esc(r.n)}${bank?"":`<small class="sw-sec">${esc(nm(r.k))}</small>`}</span><b>${r.w.toFixed(2)}%</b></button>`).join("")}
${R.length>30?`<button class="chip sw-all">${st.all?"Show the top 30":`Show all ${R.length}`}</button>`:""}</div>
<div class="sub sw-note">An estimate at the ${esc(day)} close. Each company's weight is its free float (the shares outside the promoter holding in its latest quarterly shareholding filing, read through Yahoo Finance) times its closing price.${bank?" As NSE has done since December 2025, the largest bank is capped at 19%, the second at 14% and every other bank at 10%.":""} NSE also leaves out some other locked-in shares and rounds its factors, so the figures can differ a little from NSE's.${VAL[k]?" "+VAL[k]:""}${D.missing&&D.missing.length?` No data for ${D.missing.length} of ${D.n} companies, left out: ${esc(D.missing.join(", "))}.`:""} Updated every Saturday.</div>`}
function ixHead(){return`<div class="sw-head"><div class="chips sw-ix" role="tablist">${IX.map(([k,n])=>`<button class="chip${st.ix===k?" on":""}" data-ix="${k}" role="tab" aria-selected="${st.ix===k}">${n}</button>`).join("")}</div><button class="chip sw-hist" aria-label="Sector weights over the years">History ›</button></div>`}
function n50Draw(el){// every Nifty 50 company, grouped by sector, each in its sector's colour
  const so=order(Y[LAST].w),L=CO.slice().sort((a,b)=>so.indexOf(a[2])-so.indexOf(b[2])||b[3]-a[3]).map(c=>[c[0],c[1],col(c[2]),c[3]]);
  const sorted=CO.slice().sort((a,b)=>b[3]-a[3]);
  el.innerHTML=`${ixHead()}<div class="row between sw-t"><b>Nifty 50 companies</b><span class="sub">${Y[LAST].d}</span></div>
<div class="sw-top">${cPie(L,"50","companies","Nifty 50 companies",0.5,"of Nifty 50")}</div>
<div class="sub sw-tip">Slices are grouped by sector, in the sector's colour, with names where there is room. Tap a slice or a name to see that company.</div>
<div class="sw-list"><div class="sub sw-vs">of Nifty 50</div>${sorted.map(c=>`<button class="sw-r${st.hi===c[0]?" on":""}" data-c="${c[0]}"><i style="background:${col(c[2])}"></i><span class="sw-nm">${esc(c[1])}<small class="sw-sec">${esc(nm(c[2]))}</small></span><b>${c[3].toFixed(2)}%</b></button>`).join("")}</div>
<div class="sub sw-note">${N50NOTE}</div>`}
function nowDraw(el){st.i=LAST;const P=Y[LAST-1];
  el.innerHTML=`${ixHead()}<div class="row between sw-t"><b>Sector weights</b><span class="sub">Nifty 50 · ${Y[LAST].d}</span></div>
<div class="sw-top">${pie()}</div>
<div class="sub sw-tip">Tap a sector to see its companies. History shows how the weights changed since 1995.</div>
<div class="sw-list"><div class="sub sw-vs">Change since ${P.d}</div>${list()}</div>
<div class="sub sw-note">${esc(note())}</div>`}
function histDraw(el){const S=Y[st.i],P=st.i>0?Y[st.i-1]:null;
  el.innerHTML=`<div class="row between"><button class="chip sw-cur" aria-label="Back to today's pie">‹ Current</button><span class="sub">Sector weights · Nifty 50 · NSE</span></div>
<div class="sw-top">${pie()}</div>
<div class="sw-yr"><button class="chip sw-st" data-s="-1" aria-label="Earlier year" ${st.i?"":"disabled"}>‹</button><b>${S.d}</b><button class="chip sw-st" data-s="1" aria-label="Later year" ${st.i<Y.length-1?"":"disabled"}>›</button></div>
${bar()}
<div class="sub sw-tip">Swipe along the bar to move through the years. NSE has figures for ${Y.map(x=>x.y).join(", ")}. Tap a sector to light it up across the years.</div>
<div class="sw-list">${P?`<div class="sub sw-vs">Change since ${P.y}</div>`:""}${list()}</div>
<div class="sub sw-note">${esc(note())} Source: <a href="${SRC}" target="_blank" rel="noopener">NSE Indices, Nifty 50 white papers</a>.</div>`}
function draw(){const el=document.getElementById("sw");if(!el)return;
  if(st.mode==="hist")return histDraw(el);if(st.co)return coDraw(el);if(st.ix==="n50")return n50Draw(el);if(st.ix!=="sec")return wDraw(el,st.ix);nowDraw(el)}
function pick(i){i=Math.max(0,Math.min(Y.length-1,i));if(i!==st.i){st.i=i;draw();try{navigator.vibrate&&navigator.vibrate(5)}catch(e){}}}
function yearAt(b,cx){const r=b.getBoundingClientRect(),vb=b.viewBox.baseVal,x=vb.x+(cx-r.left)/r.width*vb.width,y=Y0+x/10-.5;
  let best=0;Y.forEach((S,i)=>{if(Math.abs(S.y-y)<Math.abs(Y[best].y-y))best=i});return best}
function bind(){const el=document.getElementById("sw");if(!el||el._b)return;el._b=1;
  el.addEventListener("click",e=>{const s=e.target.closest(".sw-st");if(s){pick(st.i+ +s.dataset.s);return}
    if(e.target.closest(".sw-back")){st.co=null;st.hi=null;draw();el.scrollIntoView({block:"start"});return}
    if(e.target.closest(".sw-hist")){st.mode="hist";st.i=LAST;st.hi=null;st.co=null;draw();el.scrollIntoView({block:"start"});return}
    if(e.target.closest(".sw-cur")){st.mode="now";st.i=LAST;st.hi=null;draw();el.scrollIntoView({block:"start"});return}
    const x=e.target.closest("[data-ix]");if(x){st.ix=x.dataset.ix;st.hi=null;st.co=null;st.all=false;draw();return}
    if(e.target.closest(".sw-all")){st.all=!st.all;draw();return}
    if(e.target.closest(".sw-retry")){wErr=false;draw();return}
    const c=e.target.closest("[data-c]");if(c){st.hi=st.hi===c.dataset.c?null:c.dataset.c;draw();return}
    const r=e.target.closest("[data-k]");if(r){const k=r.dataset.k;
      if(st.mode!=="hist"&&CO.some(x=>x[2]===k)){st.co=k;st.hi=null;draw();el.scrollIntoView({block:"start"});return}
      st.hi=st.hi===k?null:k;draw()}});
  let drag=false;
  el.addEventListener("pointerdown",e=>{const b=e.target.closest("#sw-bar");if(!b)return;drag=true;try{b.setPointerCapture(e.pointerId)}catch(x){}pick(yearAt(b,e.clientX))});
  el.addEventListener("pointermove",e=>{if(!drag)return;const b=document.getElementById("sw-bar");if(b)pick(yearAt(b,e.clientX))});
  ["pointerup","pointercancel"].forEach(ev=>el.addEventListener(ev,()=>{drag=false}));
  el.addEventListener("keydown",e=>{if(!e.target.closest("#sw-bar"))return;if(e.key==="ArrowLeft"){pick(st.i-1);e.preventDefault()}if(e.key==="ArrowRight"){pick(st.i+1);e.preventDefault()}})}
window.secRender=function(){bind();draw()};
window.SECTORS={Y,SEC,CO};
})();
