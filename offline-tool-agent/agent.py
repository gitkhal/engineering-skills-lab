"""A deterministic, offline function-calling reference implementation."""
import json
from collections.abc import Callable

SERVICES = {
    "api": {"status": "healthy", "latency_ms": 42, "requests": 1200, "errors": 6},
    "worker": {"status": "degraded", "latency_ms": 180, "requests": 400, "errors": 32},
    "cache": {"status": "healthy", "latency_ms": 8, "requests": 2400, "errors": 0},
}

TOOLS = [
    {"name": "list_services", "description": "List synthetic service names",
     "parameters": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "service_metrics", "description": "Read metrics for one synthetic service",
     "parameters": {"type": "object", "properties": {"service": {"type": "string"}},
                    "required": ["service"], "additionalProperties": False}},
]


class ProtocolError(ValueError):
    """Invalid model output or exhausted tool budget."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProtocolError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_action(raw):
    if not isinstance(raw, str) or len(raw) > 4096:
        raise ProtocolError("Expected JSON text of at most 4096 characters")
    try:
        action = json.loads(raw, object_pairs_hook=unique_object)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ProtocolError("Invalid JSON") from exc
    if not isinstance(action, dict):
        raise ProtocolError("Action must be an object")
    if action.get("type") == "final":
        if set(action) != {"type", "answer"} or not isinstance(action["answer"], str):
            raise ProtocolError("Invalid final answer")
    elif action.get("type") == "call":
        if set(action) != {"type", "name", "arguments"}:
            raise ProtocolError("Invalid tool call fields")
        if not isinstance(action["name"], str) or not isinstance(action["arguments"], dict):
            raise ProtocolError("Invalid tool name or arguments")
    else:
        raise ProtocolError("Unsupported action type")
    return action


def dispatch(name, arguments):
    if name == "list_services":
        if arguments != {}:
            raise ProtocolError("list_services requires empty arguments")
        return sorted(SERVICES)
    if name == "service_metrics":
        if set(arguments) != {"service"} or not isinstance(arguments["service"], str):
            raise ProtocolError("service_metrics requires a string service")
        service = arguments["service"]
        if service not in SERVICES:
            raise ProtocolError("Unknown service")
        return {"service": service, **SERVICES[service]}
    raise ProtocolError("Tool is not allowlisted")


def run(model: Callable, question: str, max_calls: int = 4):
    """Return final answer and trace; model receives a copy of conversation and tool schema."""
    if type(max_calls) is not int or not 0 <= max_calls <= 20:
        raise ValueError("max_calls must be an integer from 0 to 20")
    if not isinstance(question, str):
        raise ValueError("question must be a string")
    trace = [{"role": "user", "content": question}]
    for used in range(max_calls + 1):
        action = parse_action(model(json.loads(json.dumps(trace)), json.loads(json.dumps(TOOLS))))
        trace.append({"role": "assistant", **action})
        if action["type"] == "final":
            return {"answer": action["answer"], "trace": trace}
        if used == max_calls:
            raise ProtocolError("Tool-call budget exhausted")
        result = dispatch(action["name"], action["arguments"])
        trace.append({"role": "tool", "name": action["name"], "result": result})
    raise AssertionError("unreachable")


def scripted_model(trace, tools):
    """Mock model: inspect each service and summarize the highest observed error rate."""
    results = [event["result"] for event in trace if event["role"] == "tool"]
    if not results:
        return json.dumps({"type": "call", "name": "list_services", "arguments": {}})
    names = results[0]
    metrics = results[1:]
    if len(metrics) < len(names):
        return json.dumps({"type": "call", "name": "service_metrics",
                           "arguments": {"service": names[len(metrics)]}})
    worst = max(metrics, key=lambda row: row["errors"] / row["requests"])
    rate = 100 * worst["errors"] / worst["requests"]
    return json.dumps({"type": "final", "answer":
                       f"{worst['service']} has the highest error rate ({rate:.1f}%)."})


if __name__ == "__main__":
    print(json.dumps(run(scripted_model, "Which service has the highest error rate?"), indent=2))
