"""Approved examples for rule v1. Run python -m unittest -v."""
import unittest

from lighthouse_contract import classify, read_contract, validate


class LighthouseContract(unittest.TestCase):
    def setUp(self):
        self.config = read_contract()

    def test_version_approved(self):
        self.assertEqual((self.config["version"], self.config["threshold"]), (1, 900))

    def test_boundary(self):
        cases = [(899, "OK"), (900, "OK"), (901, "NOTIFY")]
        for seconds_elapsed, expected in cases:
            with self.subTest(seconds_elapsed=seconds_elapsed):
                self.assertEqual(classify(seconds_elapsed, self.config), expected)

    def test_without_elapsed_valid(self):
        for seconds_elapsed in (None, -1):
            self.assertEqual(classify(seconds_elapsed, self.config), "CHECK_CLOCK")

    def test_configurations_invalid(self):
        for change in ({"threshold": 0}, {"threshold": True}, {"version": 0},
                        {"unit": "minutes"}, {"action": "BLOCK"},
                        {"owner": " "}, {"thresholdd": 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate({**self.config, **change})

    def test_without_owner(self):
        del self.config["owner"]
        with self.assertRaises(ValueError):
            validate(self.config)
