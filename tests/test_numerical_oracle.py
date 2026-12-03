import math
import unittest


def solve_refurbishing_sd(initial_bad=10000.0, productivity=0.01, learn_factor=0.15, t_end=100.0, dt=0.001):
    bad = initial_bad
    refurb = 0.0
    t = 0.0
    snapshots = {0: (bad, refurb)}
    crossing_time = None
    steps = int(round(t_end / dt))
    for step in range(1, steps + 1):
        total = initial_bad
        manual = productivity * bad
        auto = learn_factor * refurb * bad / total
        rate = manual + auto
        bad -= rate * dt
        refurb += rate * dt
        t = step * dt
        if crossing_time is None and refurb >= bad:
            crossing_time = t
        if step % int(round(1.0 / dt)) == 0:
            sec = int(round(t))
            if sec in (10, 25, 50, 75, 100):
                snapshots[sec] = (bad, refurb)
    return snapshots, crossing_time


class TestNumericalOracle(unittest.TestCase):
    def test_01_task2_product_mix_exact_shares(self):
        hr = 0.5 * 1.0
        batched = 0.5 * 0.5
        crfh = batched * 0.5 * 0.5
        giga_from_so3 = batched * 0.5 * 0.5
        hrp = batched * 0.5 * 0.5
        crfp = batched * 0.5 * 0.5 * 0.5
        giga_from_so5 = batched * 0.5 * 0.5 * 0.5
        giga = giga_from_so3 + giga_from_so5
        total = hr + hrp + crfh + crfp + giga
        self.assertAlmostEqual(total, 0.75, places=6)
        self.assertAlmostEqual(100.0 * hr / total, 66.6667, delta=0.1)
        self.assertAlmostEqual(100.0 * giga / total, 12.5, delta=0.1)
        self.assertAlmostEqual(100.0 * crfh / total, 8.3333, delta=0.1)
        self.assertAlmostEqual(100.0 * hrp / total, 8.3333, delta=0.1)
        self.assertAlmostEqual(100.0 * crfp / total, 4.1667, delta=0.1)

    def test_02_task4_upper_bound_infeasibility(self):
        for rate_x2 in range(1, 21):
            input_rate = rate_x2 * 0.5
            max_prod = 2.0 * input_rate * 100.0 * 0.75
            self.assertLess(max_prod, 2000.0)
        self.assertAlmostEqual(2.0 * 10.0 * 100.0 * 0.75, 1500.0, places=6)

    def test_03_task5a_crane_availability(self):
        def available(n):
            return (6.0 / 8.0) * n - (2.0 * 2.0 / 5.0)
        self.assertLess(available(14), 10.0)
        self.assertGreaterEqual(available(15), 10.0)
        self.assertAlmostEqual(available(15), 10.45, places=2)

    def test_04_task5b_sd_reference_table_and_conservation(self):
        snaps, crossing = solve_refurbishing_sd()
        expected = {
            0: (10000, 0),
            10: (8019, 1981),
            25: (2299, 7701),
            50: (53, 9947),
            75: (1, 9999),
            100: (0, 10000)
        }
        for t, (eb, er) in expected.items():
            b, r = snaps[t]
            self.assertAlmostEqual(b + r, 10000.0, delta=0.01)
            self.assertAlmostEqual(b, eb, delta=5.0)
            self.assertAlmostEqual(r, er, delta=5.0)
        self.assertAlmostEqual(crossing, 17.7, delta=0.3)

    def test_05_task5b_sd_edge_cases_and_monotonicity(self):
        snaps_manual, _ = solve_refurbishing_sd(learn_factor=0.0)
        self.assertAlmostEqual(snaps_manual[100][0], 10000.0 * math.exp(-1.0), delta=2.0)
        snaps_zero, _ = solve_refurbishing_sd(productivity=0.0)
        self.assertAlmostEqual(snaps_zero[100][0], 10000.0, delta=0.01)
        _, c_low = solve_refurbishing_sd(learn_factor=0.05)
        _, c_mid = solve_refurbishing_sd(learn_factor=0.15)
        _, c_high = solve_refurbishing_sd(learn_factor=0.30)
        self.assertGreater(c_low, c_mid)
        self.assertGreater(c_mid, c_high)


if __name__ == "__main__":
    unittest.main()
