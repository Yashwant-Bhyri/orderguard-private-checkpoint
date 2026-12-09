"use strict";
const $ = id => document.getElementById(id);
const node = (tag,cls="",txt="") => { const e=document.createElement(tag); if(cls)e.className=cls;e.textContent=txt;return e; };
const labelTime = raw => {const d=new Date(raw);return Number.isFinite(d.getTime())?new Intl.DateTimeFormat(undefined,{month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZoneName:"short"}).format(d):"Not recorded";};
let data={status:null,reports:[],documents:[],warnings:[]},lastPayload="",selectedDoc="",docSeq=0,polling=false;
const isWarn = s => /block|error|fail|stale|paused|unverified|missing/i.test(s);
function stamp(){
 const raw=data.status?.updated_at;let delta=raw?Date.now()-Date.parse(raw):NaN;
 $("updated").textContent=raw?labelTime(raw):"No timestamp";
 let text="Unverified";if(Number.isFinite(delta)&&delta>=-60000)text=delta>=3600000?"Last report ≥1h ago":"Reported within 1h";
 $("fresh").textContent=text;$("fresh").className="tag"+(text==="Reported within 1h"?"":" warn");
}
function renderStatus(){
 const s=data.status||{};$("headline").textContent=s.headline||"No founder brief has been reported.";$("ask").textContent=s.founder_ask||"No founder request recorded.";$("check").textContent=s.next_checkpoint||"No next checkpoint recorded.";stamp();
 const open=new Set([...$("lanes").querySelectorAll("details[open]")].map(x=>x.dataset.id));
 const lanes=s.lanes||[];$("lane-count").textContent=lanes.length+" reported lane"+(lanes.length===1?"":"s");
 $("lanes").replaceChildren(...lanes.map(l=>{
  const e=node("article","lane"),row=node("div","lane-top"),tag=node("span","tag"+(isWarn(l.state)?" warn":""),l.state||"State unreported");
  row.append(node("h3","",l.name||"Unnamed lane"),tag);e.append(row,node("p","description",l.summary||"No summary recorded."));
  const next=node("p","next");next.append(node("b","","Next: "),document.createTextNode(l.next||"Not recorded"));e.append(next);
  const d=node("details");d.dataset.id=l.id;d.open=open.has(l.id);const agents=l.agents||[];
  d.append(node("summary","","Roster · "+agents.length+" reported "+(agents.length===1?"assignment":"assignments")));
  const ul=node("ul","roster");for(const a of agents){const li=node("li"),p=node("div","person");p.append(node("strong","",a.name||"Unnamed"),node("span","",a.role||"Role unreported"));li.append(p,node("span","tag"+(isWarn(a.state)?" warn":""),a.state||"State unreported"));ul.append(li);}d.append(ul);e.append(d);return e;
 }));if(!lanes.length)$("lanes").append(node("p","empty","No work lanes have been reported."));
 const prev=$("lane").value,ids=new Set([...lanes.map(l=>l.id),...data.reports.map(r=>r.lane)].filter(Boolean));$("lane").replaceChildren(new Option("All lanes",""));for(const id of ids)$("lane").add(new Option(lanes.find(l=>l.id===id)?.name||id,id));if(ids.has(prev))$("lane").value=prev;
}
const filters={evidence:/find|test|eval|benchmark|result|research|experiment/i,decisions:/decision|debate|review|tradeoff|critique/i,problems:/issue|error|block|fail|incident/i,plans:/plan|next|handoff|checkpoint|queue/i};
function renderFeed(){
 const q=$("search").value.toLowerCase().trim(),kind=$("kind").value,lane=$("lane").value;
 const rows=data.reports.filter(r=>(!kind||filters[kind].test(r.kind))&&(!lane||r.lane===lane)&&(!q||[r.title,r.summary,r.agent,r.kind,r.lane].join(" ").toLowerCase().includes(q))).sort((a,b)=>(Date.parse(b.at)||0)-(Date.parse(a.at)||0));
 $("report-count").textContent=rows.length+" of "+data.reports.length+" briefs";$("feed").replaceChildren(...rows.map(r=>{const e=node("article","entry"),m=node("div","report-meta");m.append(node("span","tag"+(isWarn(r.kind)||r.kind==="issue"?" warn":""),r.kind||"brief"),node("span","",r.lane||"program"),node("span","",r.agent||"Unattributed"),node("time","",labelTime(r.at)));e.append(m,node("h3","",r.title),node("p","",r.summary));return e;}));
 if(!rows.length)$("feed").append(node("p","empty",data.reports.length?"No briefs match these filters.":"No team briefs have been recorded."));
}
async function showDoc(doc,quiet=false){
 selectedDoc=doc.slug;const seq=++docSeq;for(const b of $("documents").querySelectorAll("button")){const v=b.dataset.id===doc.slug;b.classList.toggle("selected",v);b.setAttribute("aria-pressed",v?"true":"false");}
 if(!quiet){$("doc-title").textContent=doc.title;$("doc-text").textContent="Loading document…";}
 try{const r=await fetch("/docs/"+encodeURIComponent(doc.slug),{cache:"no-store"});if(!r.ok)throw Error();const body=await r.text();if(seq===docSeq&&$("doc-text").textContent!==body)$("doc-text").textContent=body;}
 catch{if(seq===docSeq)$("doc-text").textContent="This document is not available to read right now.";}
}
function renderDocs(){
 const grouped=new Map();for(const d of data.documents){if(!grouped.has(d.group))grouped.set(d.group,[]);grouped.get(d.group).push(d);}
 const list=[];for(const [group,docs] of grouped){list.push(node("p","micro docgroup",group));for(const doc of docs){const b=node("button","docbtn"+(doc.slug===selectedDoc?" selected":""),doc.title+(doc.available?"":" · not available"));b.dataset.id=doc.slug;b.disabled=!doc.available;b.setAttribute("aria-pressed",doc.slug===selectedDoc?"true":"false");b.addEventListener("click",()=>showDoc(doc));list.push(b);}}
 $("documents").replaceChildren(...list);
}
function warn(messages){$("warnings").replaceChildren(...messages.map(x=>node("div","warning",x)));}
async function poll(){
 if(polling)return;polling=true;
 try{const r=await fetch("/api/board",{cache:"no-store"});if(!r.ok)throw Error();const raw=await r.text();if(raw!==lastPayload){const b=JSON.parse(raw);if(!Array.isArray(b.reports)||!Array.isArray(b.documents)||!Array.isArray(b.warnings))throw Error();data=b;renderStatus();renderFeed();renderDocs();lastPayload=raw;}stamp();warn(data.warnings);
 $("poll-state").textContent="Board checked "+new Date().toLocaleTimeString()+" · refreshes every 20s";if(selectedDoc&&!$("library").hidden){const d=data.documents.find(x=>x.slug===selectedDoc);if(d)await showDoc(d,true);}
 }catch{warn(["Board disconnected. Displaying the last information received, if any."]);$("poll-state").textContent="Refresh failed · retrying every 20s";$("fresh").textContent="Disconnected";$("fresh").className="tag warn";}
 finally{polling=false;}
}
document.querySelectorAll(".tab").forEach(btn=>btn.addEventListener("click",()=>{for(const b of document.querySelectorAll(".tab")){const active=b===btn;b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));$(b.dataset.tab).hidden=!active;}}));
$("search").addEventListener("input",renderFeed);$("kind").addEventListener("change",renderFeed);$("lane").addEventListener("change",renderFeed);$("refresh").addEventListener("click",poll);poll();setInterval(poll,20000);

// Local allowlist: only these two pre-rendered, audited fictional transcripts. No fetch or CLI.
(() => {
 const views=Object.freeze({clean:"clean",missing:"missing"});
 const panel=$("correction-review");
 function choose(key) {
  if(!Object.prototype.hasOwnProperty.call(views,key))return;
  for(const id of Object.keys(views)){
   $("review-"+id+"-choice").setAttribute("aria-pressed",String(id===key));
   $("review-"+id+"-text").hidden=(id!==key);
   $("review-"+id+"-proof").open=false;
  }
 }
 for(const key of Object.keys(views))$("review-"+key+"-choice").addEventListener("click",()=>choose(key));
 function deepLink(){
  const key=location.hash==="#review-clean"?"clean":location.hash==="#review-missing"||location.hash==="#correction-review"?"missing":null;
  if(!key)return;
  document.querySelector('[data-tab="overview"]').click();panel.open=true;choose(key);
  requestAnimationFrame(()=>panel.scrollIntoView({block:"start"}));
 }
 window.addEventListener("hashchange",deepLink);deepLink();
})();

// The reviewed snapshot is embedded as inert JSON. Dynamic values enter the DOM as text, never HTML.
(() => {
 const panel=$("readiness");if(!panel)return;
 const fmt=x=>Number(x).toLocaleString(undefined,{maximumFractionDigits:2});
 const mkProof=(pairs)=>{const dl=node("dl","component-proof");for(const [k,v] of pairs){dl.append(node("dt","",k),node("dd","",v));}return dl;};
 const jump=()=>{if(location.hash==="#readiness"){document.querySelector('[data-tab="overview"]').click();requestAnimationFrame(()=>panel.scrollIntoView({block:"start"}));}};
 window.addEventListener("hashchange",jump);document.querySelector('a[href="#readiness"]')?.addEventListener("click",()=>requestAnimationFrame(jump));jump();
 try{
  const r=JSON.parse($("readiness-snapshot").textContent),c=r.components,h=r.hardening;
  if(!Array.isArray(c)||c.length!==15||!Array.isArray(h)||!Array.isArray(r.rubric)||!r.next_checkpoint)throw Error();
  if(!(r.mvp_max===100&&r.production_target===150&&r.hardening_max===50&&Number.isFinite(r.mvp_score)&&r.mvp_score>=0&&r.mvp_score<=100&&Number.isFinite(r.hardening_earned)&&r.hardening_earned>=0&&r.hardening_earned<=50))throw Error();
  if(Math.abs(c.reduce((a,x)=>a+x.earned,0)-r.mvp_score)>.11)throw Error();
  const tm=$("readiness-date");tm.dateTime=r.as_of;tm.textContent="Assessed "+labelTime(r.as_of);
  $("mvp-value").textContent="≈ "+Math.round(r.mvp_score);$("mvp-bar").value=r.mvp_score;
  $("mvp-bar").setAttribute("aria-valuetext",fmt(r.mvp_score)+" of 100 points for a working MVP. Production target: 150.");
  $("readiness-message").textContent="Engineering evidence, not percent of work finished or permission to trade.";
  $("hardening-value").textContent=fmt(r.hardening_earned)+" / 50 hardening credits";
  $("next-proof-title").textContent=r.next_checkpoint.title;$("next-proof-summary").textContent=r.next_checkpoint.why;
  const ul=node("ul");for(const x of [].concat(r.next_checkpoint.proof))ul.append(node("li","",x));$("next-proof-criteria").replaceChildren(ul);
  const parts=$("readiness-components"),rub=new Map(r.rubric.map(x=>[String(x.tier),x.label]));
  $("readiness-method").textContent="Earned points are weighted by component. Together they total "+fmt(r.mvp_score)+" / 100. Open a component for its evidence and next proof.";
  for(const x of c){const row=node("details","ready-component"),sum=node("summary");
   sum.append(node("strong","",x.id+" · "+x.name),node("small","",fmt(x.earned)+" of "+fmt(x.weight)+" points"));
   row.append(sum,mkProof([["Evidence tier",rub.get(String(x.tier))||String(x.tier)],["What works",x.works],["Evidence",x.evidence],["Next proof",x.next]]));parts.append(row);
  }
  const guide=node("details","ready-component");guide.append(node("summary","","How the evidence tiers work"),node("p","hint",r.scope_note),mkProof(r.rubric.map(x=>[x.label,x.definition])));parts.append(guide);
  const hard=node("details","ready-component");hard.append(node("summary","","How hardening credits were earned"),mkProof(h.map(x=>[x.name+" ("+fmt(x.earned)+" / "+fmt(x.weight)+")",x.next])));parts.append(hard);
  $("readiness-error").hidden=true;$("readiness-body").hidden=false;
 }catch{$("readiness-body").hidden=true;$("readiness-error").hidden=false;}
})();
