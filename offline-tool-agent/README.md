# Offline function-calling agent

An AI-assisted Python reference example for studying structured tool calls, validation,
tool dispatch, and bounded agent loops. No API key, packages, external services, or network
access is needed. The "model" is a deterministic scripted mock, not an actual LLM.

## Run

From the repository root, with Python 3.10+:

```sh
python3 offline-tool-agent/agent.py
python3 -m unittest discover -s offline-tool-agent/tests -v
```

The JSON transcript records a question, one list-services call, three metrics calls,
and a final answer: **worker has the highest error rate (8.0%)**. All service data is fictional.

## How it works

```mermaid
flowchart LR
    Q[Question] --> M[Scripted model]
    M --> V[JSON validation]
    V -->|Tool call| B[Budget and allowlist]
    B --> T[Read-only synthetic tools]
    T --> M
    V -->|Final answer| A[Answer and trace]
```

The model adapter receives a conversation and tool definitions and returns either
a JSON tool call or a final answer. For example:

```json
{"type":"call","name":"service_metrics","arguments":{"service":"api"}}
```

The runner enforces exact action fields, typed arguments, a fixed tool allowlist,
a JSON size limit, and a maximum number of tool calls. Invalid requests fail closed.
Tool results are copied into the transcript, and the model receives copies of its
inputs. Tests cover normal execution and malformed, unauthorized, and over-budget calls.

## Extend it

Try adding a synthetic service or a new read-only metric, updating the schema,
dispatcher, mock model, and tests. A real LLM adapter would need provider-specific
request/response mapping, output validation, timeouts, error handling, secret
management, and independent safeguards for any side effects. This example does
not provide generic sandboxing, execute arbitrary tools, or use a live model.
