import unittest
from main import cascade, demo_network, screen_contingencies, simulate


class GridTests(unittest.TestCase):
    def test_original_cascade(self):
        graph = {0: [1], 1: [0, 2], 2: [1]}
        self.assertEqual(cascade(graph, {n: 5 for n in graph},
                                 {n: 9 for n in graph}, {0}), [[0], [1], [2]])

    def test_conservation(self):
        graph, loads, limits = demo_network()
        for node in graph:
            rounds, remaining, dead = simulate(graph, loads, limits, [node])
            for round_ in rounds:
                self.assertAlmostEqual(round_.served + round_.shed, sum(loads.values()))
            self.assertTrue(all(remaining[n] == 0 for n in dead))

    def test_no_failure_with_headroom(self):
        graph = {0: [1], 1: [0]}
        rounds, remaining, dead = simulate(graph, {0: 2, 1: 3}, {0: 10, 1: 10}, [0])
        self.assertEqual(dead, {0})
        self.assertEqual(remaining[1], 5)
        self.assertEqual(rounds[-1].shed, 0)

    def test_isolated_node_and_initial_overload(self):
        rounds, _, dead = simulate({0: []}, {0: 10}, {0: 5})
        self.assertEqual(dead, {0})
        self.assertEqual(rounds[-1].shed, 10)

    def test_screening(self):
        results = screen_contingencies(*demo_network())
        self.assertEqual(len(results), 5)
        self.assertEqual([r[2] for r in results], sorted((r[2] for r in results), reverse=True))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            simulate({0: [1]}, {0: 5}, {0: 6})
        with self.assertRaises(ValueError):
            simulate({0: []}, {0: -1}, {0: 6})


if __name__ == "__main__":
    unittest.main()
