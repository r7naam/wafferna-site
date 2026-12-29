"""The compensation calculators against the authorities' own numbers.

calc() is taken out of the built pages (the text between /*calc*/ and /*end*/) and run with node, so this checks the
script that visitors get, not a copy of it.   python3 -m unittest tools.test_compensation -v
"""
import json, re, shutil, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from compensation_calc import SDR

FLIGHT, CAR, POWER = "video-flight-delay-compensation", "replacement-car-agency-saudi", "power-outage-compensation-saudi"


def run(slug, cases):
    page = (ROOT / f"{slug}.html").read_text("utf-8")
    calc = re.search(r"/\*calc\*/(.*?)/\*end\*/", page, re.S).group(1)
    code = calc + ";process.stdout.write(JSON.stringify(" + json.dumps(cases) + ".map(calc)))"
    return json.loads(subprocess.run(["node", "-"], input=code, capture_output=True, encoding="utf-8", check=True).stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class Compensation(unittest.TestCase):
    def table(self, slug, key, cases):
        for (case, want), got in zip(cases, run(slug, [c for c, _ in cases])):
            with self.subTest(case=case):
                self.assertEqual(got[key], want)

    def test_power(self):
        # the first three rows are the examples in the regulator's questions (sera.gov.sa/ar/standards)
        self.table(POWER, "sum", [
            ({"k": "e", "h": 6}, 150), ({"k": "p", "h": 7, "n": True}, 200), ({"k": "b", "h": 6, "m": 30}, 1200),
            ({"k": "e", "h": 3}, 0), ({"k": "e", "h": 3, "m": 15}, 50), ({"k": "e", "h": 4}, 50), ({"k": "e", "h": 5}, 100),
            ({"k": "p", "h": 6, "n": True}, 0), ({"k": "p", "h": 6, "n": False}, 100), ({"k": "p", "h": 7, "n": False}, 300),
            ({"k": "p", "h": 8, "n": True}, 250), ({"k": "b", "h": 6}, 150), ({"k": "f"}, 500), ({"k": "r", "h": 2}, 0),
            ({"k": "r", "h": 2, "m": 15}, 100), ({"k": "r", "h": 4}, 200), ({"k": "c", "d": 5}, 0), ({"k": "c", "d": 6}, 100),
            ({"k": "c", "d": 8}, 200), ({"k": "m", "d": 3}, 0), ({"k": "m", "d": 5}, 120), ({"k": "i", "d": 20, "l": 20}, 0),
            ({"k": "i", "d": 21, "l": 20}, 400), ({"k": "i", "d": 30, "l": 20}, 580), ({"k": "i", "d": 30, "l": 60}, 0)])
        self.table(POWER, "most", [({"k": "b", "h": 7}, True), ({"k": "b", "h": 5}, False), ({"k": "e", "h": 9}, False)])

    def test_car(self):
        # value / 400 x days late: article 21, and the ministry's spokesman (spa.gov.sa/2309554)
        self.table(CAR, "sum", [
            ({"k": "w", "v": 100000, "d": 10}, 2500), ({"k": "w", "v": 80000, "d": 1}, 200), ({"k": "c", "v": 80000, "d": 7}, 1400),
            ({"k": "r", "v": 100000, "d": 14}, 0), ({"k": "r", "v": 100000, "d": 20}, 1500), ({"k": "s", "v": 100000, "d": 7}, 0),
            ({"k": "s", "v": 100000, "d": 9}, 500), ({"k": "l", "v": 160000, "d": 3}, 1200), ({"k": "w", "v": 4000, "d": 5}, 50)])

    def test_flight_units(self):
        # articles 10, 15, 16 and 17 of the passenger rights regulation
        d = lambda h, n=1, c=(False, False, False): {"k": "d", "h": h, "n": n, "c": list(c)}
        self.table(FLIGHT, "units", [
            (d(0), 0), (d(1), 50), (d(2), 50), (d(3), 150), (d(3, 4), 600), (d(1, 1, (False, True, False)), 80),
            (d(3, 2, (True, True, True)), 580), ({"k": "c", "a": True, "h": 3, "n": 1}, 150), ({"k": "b", "a": True, "h": 1, "n": 2}, 100),
            ({"k": "l", "d": 1}, 148), ({"k": "l", "d": 2}, 208), ({"k": "l", "d": 20}, 1288), ({"k": "l", "d": 21}, 1288),
            ({"k": "l", "d": 30}, 1288), ({"k": "x"}, 1288), ({"k": "s", "q": 1, "n": 1}, 100), ({"k": "s", "q": 2, "n": 3}, 600)])

    def test_flight_money(self):
        # articles 12, 13 and 14: the ticket back plus a share of it
        self.table(FLIGHT, "sar", [
            ({"k": "c", "w": 0, "p": 800}, 2000), ({"k": "c", "w": 1, "p": 800}, 1400), ({"k": "c", "w": 2, "p": 800}, 1200),
            ({"k": "c", "w": 3, "p": 800}, 800), ({"k": "b", "p": 500}, 1500), ({"k": "g", "a": True, "p": 400}, 600),
            ({"k": "g", "a": False, "p": 500}, 1500), ({"k": "d", "h": 1, "n": 1}, round(50 * SDR)), ({"k": "d", "h": 3, "n": 1}, round(150 * SDR))])


if __name__ == "__main__":
    unittest.main()
