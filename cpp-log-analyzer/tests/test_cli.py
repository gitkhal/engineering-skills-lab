import csv
import io
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HEADER = "service\tstatus\tlatency_ms\n"
CSV_HEADER = "service,requests,errors,error_pct,mean_ms,p95_ms\n"


class AnalyzerTests(unittest.TestCase):
    def run_input(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "input.tsv"
            path.write_bytes(data.encode("utf-8"))
            return subprocess.run([str(ROOT / "log-analyzer"), str(path)],
                                  capture_output=True, text=True)

    def test_sample(self):
        r = self.run_input((ROOT / "samples/requests.tsv").read_text())
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "")
        self.assertEqual(r.stdout, CSV_HEADER +
                         "api,4,1,25.00,100.00,240\nworker,2,1,50.00,35.00,60\n")

    def test_bad_rows_are_reported(self):
        invalid = ["x\t99\t0", "x\t600\t0", "x\t200\t-1",
                   "x\t200\t1000000001", "x\t200\t999999999999",
                   "x\t2xx\t0", "bad,name\t200\t0", "x\t200\t0\textra",
                   "x\t200", "\t200\t0", ""]
        r = self.run_input(HEADER + "\n".join(invalid) + "\nvalid\t500\t0\n")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stderr.count("Invalid record"), len(invalid))
        self.assertEqual(r.stdout, CSV_HEADER + "valid,1,1,100.00,0.00,0\n")

    def test_nearest_rank(self):
        r = self.run_input(HEADER + "".join(f"a\t200\t{i}\n" for i in range(20, 0, -1)))
        self.assertEqual(r.returncode, 0)
        row = next(csv.DictReader(io.StringIO(r.stdout)))
        self.assertEqual(row["p95_ms"], "19")
        self.assertEqual(row["mean_ms"], "10.50")

    def test_crlf_and_final_line_without_newline(self):
        r = self.run_input(HEADER.replace("\n", "\r\n") + "x\t100\t0")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, CSV_HEADER + "x,1,0,0.00,0.00,0\n")

    def test_header_only(self):
        r = self.run_input(HEADER)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, CSV_HEADER)

    def test_invalid_header(self):
        for data in ("", "wrong\n"):
            with self.subTest(data=data):
                r = self.run_input(data)
                self.assertEqual(r.returncode, 1)
                self.assertEqual(r.stdout, "")

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([str(ROOT / "log-analyzer"), str(pathlib.Path(tmp) / "missing.tsv")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("Cannot open input", r.stderr)

    def test_usage(self):
        r = subprocess.run([str(ROOT / "log-analyzer")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Usage:", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
