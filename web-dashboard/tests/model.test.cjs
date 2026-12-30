const test=require("node:test");
const assert=require("node:assert/strict");
const M=require("../model.js");
const rows=[
  {day:"2026-12-01",service:"API",requests:100,errors:5,meanMs:20},
  {day:"2026-12-02",service:"Worker",requests:400,errors:8,meanMs:100},
  {day:"2026-12-03",service:"API",requests:300,errors:3,meanMs:40}
];
test("filter date range uses sample days not system clock",()=>{
  assert.deepEqual(M.filter(rows,"all",2),rows.slice(1));
});
test("filter intersects service and range",()=>{
  assert.deepEqual(M.filter(rows,"API",2),[rows[2]]);
});
test("aggregate uses weighted mean and overall error rate",()=>{
  const r=M.aggregate(rows);
  assert.equal(r.requests,800);assert.equal(r.errors,16);
  assert.equal(r.errorRate,2);assert.equal(r.meanMs,67.5);
});
test("empty aggregation avoids NaN",()=>{
  assert.deepEqual(M.aggregate([]),{requests:0,errors:0,errorRate:0,meanMs:0});
});
test("group combines daily summaries without averaging averages",()=>{
  const api=M.group(rows,"service").find(r=>r.label==="API");
  assert.equal(api.requests,400);assert.equal(api.errorRate,2);assert.equal(api.meanMs,35);
});
test("sort is deterministic, by selected metric, and non-mutating",()=>{
  const r=M.group(rows,"service");
  assert.equal(M.sortServices(r,"latency")[0].label,"Worker");
  assert.equal(M.sortServices(r,"errors")[0].label,"API");
  assert.equal(r[0].label,"API");
});
test("CSV escaping prevents malformed cells and common formula prefixes",()=>{
  const csv=M.toCSV([{label:'=A,"B"',requests:1,errors:0,errorRate:0,meanMs:2.5}]);
  assert.equal(csv,"service,requests,errors,error_pct,mean_ms\n\"'=A,\"\"B\"\"\",1,0,0.00,2.50\n");
});
