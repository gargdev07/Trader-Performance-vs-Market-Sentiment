import unittest
from datetime import date

from research_validation import split_examples, synthetic_rows
from regime_summary import summarize


class ValidationTests(unittest.TestCase):
    def test_split_separates_accounts_and_time(self):
        cutoff = date(2024, 3, 1)
        train, test = split_examples(synthetic_rows(), cutoff)
        self.assertTrue(train and test)
        self.assertFalse({e[0] for e in train} & {e[0] for e in test})
        self.assertTrue(all(e[2] < cutoff for e in train))
        self.assertTrue(all(e[1] >= cutoff for e in test))
        self.assertEqual(train, split_examples(synthetic_rows(), cutoff)[0])

    def test_duplicate_account_day_rejected(self):
        row = synthetic_rows()[0]
        with self.assertRaises(ValueError):
            split_examples([row, row], date(2024, 3, 1))

    def test_regime_summary_is_reproducible(self):
        rows = synthetic_rows()
        self.assertEqual(summarize(rows), summarize(rows))
        self.assertEqual(summarize(rows)[0], 40)


if __name__ == "__main__":
    unittest.main()
