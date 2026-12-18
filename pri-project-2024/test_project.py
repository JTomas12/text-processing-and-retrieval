import csv
from pathlib import Path
import unittest
from demo.search import search

ROOT = Path(__file__).parent

class ProjectTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(len(search("nocturnal")), 3)
        self.assertEqual(len(search("invasive")), 2)
        self.assertEqual(search("invasive Portugal")[0][0], "Silver marsh reed")
        self.assertFalse(search("nonexistent"))
        self.assertFalse(search("!!!"))

    def test_reports(self):
        with (ROOT / "evaluation/metrics.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({(r["system"], r["topic"]) for r in rows}), 30)
        for row in rows:
            report = ROOT / "research/milestone3" / row["system"] / row["topic"] / "trec_eval_results.txt"
            values = {line.split()[0]: line.split()[-1] for line in report.read_text().splitlines() if line.strip()}
            for field, key in [("ap","map"),("p10","P_10"),("relevant","num_rel"),("retrieved","num_ret")]:
                self.assertEqual(row[field], values[key])

if __name__ == "__main__":
    unittest.main()
