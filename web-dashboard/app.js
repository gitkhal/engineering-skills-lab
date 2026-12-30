"use strict";
const M=DashboardModel;
const $=id=>document.getElementById(id);
const nf=new Intl.NumberFormat("en-US");
const pct=x=>x.toFixed(2)+"%";
function addText(parent,tag,value,className){
  const el=document.createElement(tag);
  if(className)el.className=className;
  el.textContent=value;
  parent.append(el);
  return el;
}
function bar(parent,label,value,ratio,rank=false){
  const row=document.createElement("div");
  row.className=rank?"rank-row":"trend-row";
  row.setAttribute("role","listitem");
  addText(row,"span",label);
  const track=addText(row,"div","","track");
  track.setAttribute("aria-hidden","true");
  const fill=addText(track,"div","","fill");
  fill.style.width=Math.max(0,Math.min(100,ratio*100))+"%";
  addText(row,"span",value,"num");
  parent.append(row);
}
for(const name of [...new Set(SAMPLE.map(r=>r.service))].sort()){
  const op=document.createElement("option");
  op.value=name;
  op.textContent=name;
  $("service").append(op);
}
let visibleSummary=[];
function render(){
  const service=$("service").value,days=Number($("range").value);
  const selected=M.filter(SAMPLE,service,days);
  const totals=M.aggregate(selected);
  const services=M.group(selected,"service");
  const trend=M.group(selected,"day").sort((a,b)=>a.label.localeCompare(b.label));
  visibleSummary=M.sortServices(services,$("sort").value);
  $("context").textContent=(service==="all"?"All services":service)+" · "+trend[0].label+" to "+trend.at(-1).label+" · "+selected.length+" synthetic observations";
  $("requests").textContent=nf.format(totals.requests);
  $("error-rate").textContent=pct(totals.errorRate);
  $("latency").textContent=totals.meanMs.toFixed(1)+" ms";
  $("count").textContent=services.length;
  $("trend").replaceChildren();
  $("ranking").replaceChildren();
  $("summary").replaceChildren();
  const max=Math.max(...trend.map(r=>r.requests),1);
  const worst=Math.max(...services.map(r=>r.errorRate),0.01);
  for(const r of trend)bar($("trend"),r.label.slice(5),nf.format(r.requests),r.requests/max);
  for(const r of M.sortServices(services,"errors"))bar($("ranking"),r.label,pct(r.errorRate),r.errorRate/worst,true);
  for(const r of visibleSummary){
    const tr=document.createElement("tr");
    for(const val of [r.label,nf.format(r.requests),nf.format(r.errors),pct(r.errorRate),r.meanMs.toFixed(1)+" ms"])
      addText(tr,"td",String(val));
    $("summary").append(tr);
  }
}
$("filters").addEventListener("change",render);
$("filters").addEventListener("submit",e=>e.preventDefault());
$("reset-filters").addEventListener("click",()=>{
  $("filters").reset();
  render();
});
$("export").addEventListener("click",()=>{
  const url=URL.createObjectURL(new Blob([M.toCSV(visibleSummary)],{type:"text/csv;charset=utf-8"}));
  const a=document.createElement("a");
  a.href=url;
  a.download="service-summary.csv";
  a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
render();
