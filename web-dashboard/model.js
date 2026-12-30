/* Pure data functions: usable in both the browser and Node's test runner. */
(function(root){
  "use strict";
  function filter(records, service, days) {
    const dates=[...new Set(records.map(row=>row.day))].sort();
    const selected=new Set(dates.slice(-days));
    return records.filter(row=>selected.has(row.day)&&(service==="all"||row.service===service));
  }

  function aggregate(records) {
    const totals=records.reduce((a,row)=>({
      requests:a.requests+row.requests,
      errors:a.errors+row.errors,
      weighted:a.weighted+row.requests*row.meanMs
    }),{requests:0,errors:0,weighted:0});
    return {requests:totals.requests,errors:totals.errors,
      errorRate:totals.requests?totals.errors/totals.requests*100:0,
      meanMs:totals.requests?totals.weighted/totals.requests:0};
  }

  function group(records,key) {
    const groups=new Map();
    for(const r of records){
      const value=r[key];
      if(!groups.has(value))groups.set(value,[]);
      groups.get(value).push(r);
    }
    return [...groups].map(([label,rows])=>({label,...aggregate(rows)}));
  }

  const sortKeys={errors:"errorRate",requests:"requests",latency:"meanMs"};
  function sortServices(rows,sort) {
    const key=sortKeys[sort]||"errorRate";
    return rows.slice().sort((a,b)=>b[key]-a[key]||a.label.localeCompare(b.label));
  }

  function csvEscape(value) {
    // Quote text; neutralize spreadsheet formula prefixes in untrusted strings.
    let s=String(value);
    if(typeof value==="string"&&/^[=+\-@\t\r]/.test(s))s="'"+s;
    return '"'+s.replace(/"/g,'""')+'"';
  }
  function toCSV(rows) {
    return ["service,requests,errors,error_pct,mean_ms",...rows.map(r=>
      [csvEscape(r.label),r.requests,r.errors,r.errorRate.toFixed(2),r.meanMs.toFixed(2)].join(",")
    )].join("\n")+"\n";
  }
  const api={filter,aggregate,group,sortServices,toCSV};
  if(typeof module==="object"&&module.exports)module.exports=api;
  else root.DashboardModel=api;
})(typeof globalThis==="object"?globalThis:this);
