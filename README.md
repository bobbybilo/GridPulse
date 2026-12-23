# GridPulse — Cascading Load Simulator

An AI-assisted educational model of how node outages can cause cascading overloads in a small network. It compares contingencies and tracks load that can no longer be redistributed.

## Design

```mermaid
flowchart LR
  A[Network and capacities] --> B[Initial outage]
  B --> C[Remove failed nodes]
  C --> D[Redistribute load]
  D --> E{Overload?}
  E -->|Yes| C
  E -->|No| F[Rank contingencies]
```

All nodes failing in a round are removed together. Their load is divided equally among surviving adjacent nodes; if no live neighbor exists, that load is recorded as shed. Each round conserves original load as served plus shed. For each single-node outage the tool reports failures, shed load and rounds.

## Reproduce the experiment

Python 3.10+, no dependencies.

```sh
python main.py --csv contingencies.csv
python main.py --headroom 1.5
python -m unittest -v
```

Compare baseline capacity with 50% additional headroom; inspect the CSV to see which initial outage is most disruptive. Six test cases cover the original cascade example, conservation, sufficient headroom, isolated nodes, ranking and malformed input.

## Limitations

The five-node network and load units are synthetic. Equal redistribution is a graph abstraction: it does not obey Kirchhoff's laws or account for voltage, phase angle, impedance, generators or protection settings. It is not an AC/DC power-flow tool and should not be used to make real grid decisions.

## Next experiment

Replace equal redistribution with a DC power-flow approximation and validate against a small benchmark network.
