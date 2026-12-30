# Pulse: service health dashboard

A dependency-free, responsive HTML/CSS/JavaScript dashboard visualizing seven days of synthetic service telemetry. It complements the C++ log analyzer with client-side reporting principles, using independent demonstration data.

![Desktop dashboard screenshot](preview.webp)

## Run

Open `index.html` directly in your browser, or run a local HTTP server from this directory:

```sh
python3 -m http.server 8000
```

Choose a service, switch between three and seven sample days, sort by error rate/requests/mean latency, reset filters, or download the displayed table as CSV. No network requests or real monitoring data.

## Design

- Pure aggregation and filtering functions are separated from the browser UI.
- Error rates use total errors divided by total requests. Mean latency is weighted by request count; neither is an average of averages.
- Charts show numerical labels, so color alone is not required. Bar lengths are normalized to the largest displayed metric.
- Semantic headings, labeled native form controls, visible focus styles, live filter status and scrollable tabular detail support different screen widths and keyboard navigation.
- CSV export reflects the visible filtered and sorted summary.

## Tests

Node.js 18+ (built-in test runner):

```sh
node --test tests/model.test.cjs
```

Tests cover date/service filtering, weighted aggregation, empty data, grouping, deterministic sorting, and CSV escaping.

Browser smoke checks passed at 360, 768 and 1280 px: filters, aggregation, CSV download, resetting, sorting, and no document overflow.

AI-assisted reference implementation for study and extension; all data is synthetic.
