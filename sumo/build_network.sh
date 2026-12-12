#!/bin/bash
# Re-creates the 2x2 and 3x3 grid networks (fixed-time and actuated versions) and the route files.
# 200 m links, 2 lanes per direction, traffic lights guessed by SUMO, no U-turns.
set -e
cd "$(dirname "$0")"
for N in 2 3; do
  OPTS="--grid --grid.number=$N --grid.length=200 --grid.attach-length=200 --default.lanenumber=2 --tls.guess=true --no-turnarounds=true"
  netgenerate $OPTS -o grid${N}x${N}.net.xml
  netgenerate $OPTS --tls.default-type=actuated -o grid${N}x${N}_actuated.net.xml
done
python make_routes.py
