# Road Networks: C-scan parse, packed Dijkstra, Dial ring, raw POSIX IO

`main.py` reads the maps from `/input/<id>.in` and writes one
`count sum` line per map to `/output/<id>.out`: how many nodes the
hubs can reach and the sum of their shortest distances.

How it is fast:

- One C scan (`_json` scanner after a `bytes.translate`) parses every
  integer; only C pieces of the standard library are imported, so
  startup stays close to an empty program. Input and output go
  through raw POSIX calls, skipping the io stack.
- Strided slices feed the three road columns to the C `zip` iterator,
  so building adjacency unpacks one road per step with no index
  arithmetic. Roads are packed integers (target in the high bits,
  length in the low twenty); very dense maps collapse parallel roads
  to the shortest per pair first.
- All hubs seed one Dijkstra with packed heap entries, or a Dial
  bucket ring when every road is at most 64 long. Count and sum
  accrue as nodes settle, stopping when every node has settled.

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/muhammadaldy198/roadnet-rawio-1217/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/muhammadaldy198/roadnet-rawio-1217/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Run the checks with `python3 -P -s test_entry.py`.
