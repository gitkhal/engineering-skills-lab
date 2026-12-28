# Service log analyzer (C++17)

Summarize request logs by service: request count, HTTP 5xx errors, error rate, mean latency and nearest-rank p95. Results are sorted by service name. No external dependencies.

## Build and run

Requires a C++17 compiler, Make and Python 3 (tests only).

```sh
make
./log-analyzer samples/requests.tsv
make test
```

Input is UTF-8 TSV, with a header and three columns: service, HTTP status (100–599), latency in milliseconds (0–1,000,000,000). Services must contain only ASCII letters, digits, underscores, periods or hyphens. Lines may use LF or CRLF. Invalid records are reported to stderr; valid records are summarized and exit status is 2 when any record is rejected. Missing files, bad headers or read errors return 1. Empty datasets return just the output header.

```csv
service,requests,errors,error_pct,mean_ms,p95_ms
api,4,1,25.00,100.00,240
worker,2,1,50.00,35.00,60
```

The analyzer streams input, groups rows using an ordered map, and sorts each group's latencies exactly once for p95. Time is O(n log n) in the worst case, memory O(n) for exact percentiles. Large production logs may benefit from approximate quantile sketches. Percentile uses the nearest-rank convention (ceil(0.95 * n)).

## Practice extensions

- Add a time bucket field and compare per-window statistics.
- Replace exact quantiles with a bounded-memory histogram; measure error.
- Add benchmarks against generated million-row fixtures.

Synthetic sample and AI-assisted practice implementation.
