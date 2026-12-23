"""Educational cascading-load simulation. Not an electrical power-flow solver."""
from dataclasses import dataclass
import argparse
import csv
import math


@dataclass(frozen=True)
class Round:
    failed: tuple
    served: float
    shed: float


def simulate(graph, loads, limits, failed=()):
    """Simultaneous failure rounds; redistribute equally to surviving neighbors."""
    nodes = set(graph)
    failed = set(failed)
    if nodes != set(loads) or nodes != set(limits):
        raise ValueError("Graph, load and capacity must describe the same nodes")
    if any(set(adj) - nodes for adj in graph.values()) or set(failed) - nodes:
        raise ValueError("Unknown node")
    if any(n in adj for n, adj in graph.items()):
        raise ValueError("Self-loops are not supported")
    if any(not math.isfinite(loads[n]) or not math.isfinite(limits[n])
           or loads[n] < 0 or limits[n] <= 0 for n in nodes):
        raise ValueError("Loads must be nonnegative and capacity positive")
    loads = dict(loads)
    dead = set()
    pending = set(failed) | {n for n in nodes if loads[n] > limits[n]}
    shed = 0.0
    rounds = []
    while pending:
        dead.update(pending)
        # All failures in this round are removed before redistribution.
        for n in sorted(pending):
            live = sorted(set(graph[n]) - dead)
            if live:
                share = loads[n] / len(live)
                for neighbor in live:
                    loads[neighbor] += share
            else:
                shed += loads[n]
            loads[n] = 0
        rounds.append(Round(tuple(sorted(pending)), sum(loads.values()), shed))
        pending = {n for n in nodes - dead if loads[n] > limits[n]}
    return rounds, loads, dead


def cascade(graph, loads, limits, failed):
    """Original interface, preserving the list of failed nodes by round."""
    return [list(r.failed) for r in simulate(graph, loads, limits, failed)[0]]


def screen_contingencies(graph, loads, limits):
    """Compare every single-node outage, ranked by load shed and failures."""
    results = []
    for node in sorted(graph):
        rounds, _, dead = simulate(graph, loads, limits, [node])
        shed = rounds[-1].shed if rounds else 0.0
        results.append((node, len(dead), shed, len(rounds)))
    return sorted(results, key=lambda r: (-r[2], -r[1], r[0]))


def demo_network():
    graph = {0: [1, 2], 1: [0, 2, 3], 2: [0, 1, 4],
             3: [1, 4], 4: [2, 3]}
    loads = {0: 5, 1: 6, 2: 4, 3: 5, 4: 6}
    limits = {0: 8, 1: 8, 2: 9, 3: 8, 4: 8}
    return graph, loads, limits


def demo():
    rows = screen_contingencies(*demo_network())
    for node, failures, shed, rounds in rows:
        print(f"Outage {node}: {failures} failed | {shed:.2f} load shed | {rounds} rounds")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headroom", type=float, default=1.0,
                        help="Capacity multiplier for synthetic network")
    parser.add_argument("--csv", help="Output contingency ranking")
    args = parser.parse_args()
    if not math.isfinite(args.headroom) or args.headroom <= 0:
        parser.error("headroom must be positive")
    graph, loads, limits = demo_network()
    limits = {n: cap * args.headroom for n, cap in limits.items()}
    rows = screen_contingencies(graph, loads, limits)
    for node, failures, shed, rounds in rows:
        print(f"Outage {node}: {failures} failed | {shed:.2f} load shed | {rounds} rounds")
    if args.csv:
        with open(args.csv, "w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["initial_outage", "failed_nodes", "load_shed", "rounds"])
            writer.writerows(rows)


if __name__ == "__main__":
    main()
