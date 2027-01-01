import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("agent", Path(__file__).parents[1] / "agent.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class AgentTests(unittest.TestCase):
    def test_demo(self):
        result = agent.run(agent.scripted_model, "Which service has the highest error rate?")
        self.assertEqual(result["answer"], "worker has the highest error rate (8.0%).")
        self.assertEqual([e["name"] for e in result["trace"] if e["role"] == "tool"],
                         ["list_services", "service_metrics", "service_metrics", "service_metrics"])

    def test_zero_budget_final(self):
        model = lambda *_: '{"type":"final","answer":"No tools needed"}'
        self.assertEqual(agent.run(model, "Question", 0)["answer"], "No tools needed")

    def test_budget(self):
        with self.assertRaisesRegex(agent.ProtocolError, "budget"):
            agent.run(agent.scripted_model, "Question", 3)

    def test_bad_budget(self):
        for budget in (-1, 21, True, 1.5):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                agent.run(agent.scripted_model, "Question", budget)

    def test_unknown_tool(self):
        model = lambda *_: '{"type":"call","name":"shell","arguments":{}}'
        with self.assertRaisesRegex(agent.ProtocolError, "allowlisted"):
            agent.run(model, "Question")

    def test_wrong_arguments(self):
        for args in ({}, {"service": 1}, {"service": "api", "extra": True}, {"service": "unknown"}):
            with self.subTest(args=args), self.assertRaises(agent.ProtocolError):
                agent.dispatch("service_metrics", args)

    def test_list_rejects_extra(self):
        with self.assertRaises(agent.ProtocolError):
            agent.dispatch("list_services", {"extra": True})

    def test_invalid_actions(self):
        for raw in ("not JSON", "[]", "{}", '{"type":"final","answer":1}',
                    '{"type":"final","answer":"ok","extra":1}',
                    '{"type":"call","name":[],"arguments":{}}',
                    '{"type":"call","name":"list_services","arguments":[]}',
                    '{"type":"final","answer":"a","answer":"b"}',
                    " " * 4097):
            with self.subTest(raw=raw[:80]), self.assertRaises(agent.ProtocolError):
                agent.parse_action(raw)

    def test_model_cannot_modify_trace_or_schema(self):
        def model(trace, tools):
            trace.clear()
            tools.clear()
            return '{"type":"final","answer":"ok"}'
        result = agent.run(model, "Original")
        self.assertEqual(result["trace"][0]["content"], "Original")
        self.assertEqual(len(agent.TOOLS), 2)

    def test_tool_results_are_independent(self):
        result = agent.dispatch("service_metrics", {"service": "api"})
        result["errors"] = -1
        self.assertEqual(agent.dispatch("service_metrics", {"service": "api"})["errors"], 6)


if __name__ == "__main__":
    unittest.main()
