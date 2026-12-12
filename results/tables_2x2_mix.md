
**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 20.6 ± 0.1 | 21.8 ± 0.1 | 59.0 ± 10.4 | 82.8 ± 7.2 | 44.6 ± 6.6 | 179.1 ± 120.0 |
| Actuated | 3.8 ± 0.2 | 6.2 ± 0.2 | 30.7 ± 8.8 | 14.7 ± 0.9 | 28.3 ± 3.4 | 176.1 ± 136.1 |
| Independent DQN (mixed training) | 8.0 ± 0.2 | 9.6 ± 0.3 | 20.0 ± 2.8 | 17.7 ± 1.1 | 19.7 ± 1.1 | 139.1 ± 66.6 |
| Shared DQN (mixed training) | 8.1 ± 0.3 | 9.7 ± 0.3 | 22.1 ± 4.8 | 17.1 ± 1.7 | 28.5 ± 12.5 | 100.8 ± 30.5 |
| Communicating DQN (mixed training) | 8.2 ± 0.3 | 10.0 ± 0.3 | 20.3 ± 2.5 | 18.5 ± 2.3 | 19.1 ± 1.4 | 156.3 ± 89.8 |
| PPO (shared) (mixed training) | 7.9 ± 0.3 | 9.2 ± 0.2 | 22.3 ± 4.2 | 15.6 ± 1.1 | 20.5 ± 0.9 | 101.5 ± 47.4 |

**Avg waiting time, completed trips (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 20.7 ± 0.2 | 21.9 ± 0.1 | 55.6 ± 8.4 | 72.3 ± 9.0 | 45.1 ± 6.8 | 84.5 ± 48.8 |
| Actuated | 3.8 ± 0.2 | 6.2 ± 0.2 | 29.7 ± 7.1 | 14.8 ± 1.0 | 28.7 ± 3.5 | 68.2 ± 54.1 |
| Independent DQN (mixed training) | 8.1 ± 0.2 | 9.7 ± 0.3 | 20.0 ± 2.7 | 17.8 ± 1.1 | 19.9 ± 1.1 | 102.0 ± 29.0 |
| Shared DQN (mixed training) | 8.2 ± 0.3 | 9.8 ± 0.3 | 21.0 ± 3.4 | 17.1 ± 1.9 | 25.0 ± 7.0 | 97.0 ± 22.9 |
| Communicating DQN (mixed training) | 8.3 ± 0.3 | 10.1 ± 0.3 | 20.3 ± 2.4 | 18.6 ± 2.5 | 19.4 ± 1.4 | 95.6 ± 41.0 |
| PPO (shared) (mixed training) | 8.0 ± 0.3 | 9.2 ± 0.2 | 21.9 ± 3.7 | 15.7 ± 1.2 | 20.8 ± 0.9 | 102.1 ± 44.2 |

**Waiting time of vehicles still in the network (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 17.8 ± 3.0 | 16.5 ± 0.6 | 126.4 ± 46.5 | 299.2 ± 65.3 | 14.5 ± 2.6 | 507.2 ± 811.7 |
| Actuated | 2.1 ± 0.5 | 4.7 ± 0.6 | 51.8 ± 43.7 | 10.1 ± 6.0 | 3.6 ± 0.6 | 524.3 ± 901.5 |
| Independent DQN (mixed training) | 5.3 ± 1.0 | 5.8 ± 0.8 | 21.2 ± 7.2 | 13.8 ± 5.5 | 5.7 ± 0.8 | 328.7 ± 437.1 |
| Shared DQN (mixed training) | 5.0 ± 1.0 | 6.4 ± 0.9 | 45.9 ± 45.9 | 14.3 ± 9.3 | 89.0 ± 125.6 | 103.8 ± 146.4 |
| Communicating DQN (mixed training) | 5.3 ± 1.3 | 6.0 ± 0.8 | 20.5 ± 6.0 | 14.8 ± 5.7 | 5.1 ± 0.7 | 376.5 ± 563.3 |
| PPO (shared) (mixed training) | 5.3 ± 0.9 | 6.0 ± 0.6 | 31.8 ± 18.2 | 13.5 ± 7.7 | 5.3 ± 0.8 | 41.3 ± 88.0 |

**95th percentile vehicle wait (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 55 ± 1 | 55 ± 2 | 259 ± 72 | 404 ± 47 | 180 ± 30 | 1072 ± 756 |
| Actuated | 13 ± 1 | 20 ± 1 | 125 ± 67 | 54 ± 5 | 137 ± 26 | 1100 ± 877 |
| Independent DQN (mixed training) | 22 ± 0 | 25 ± 1 | 66 ± 16 | 59 ± 6 | 73 ± 9 | 911 ± 433 |
| Shared DQN (mixed training) | 22 ± 1 | 25 ± 0 | 78 ± 26 | 57 ± 8 | 127 ± 76 | 624 ± 174 |
| Communicating DQN (mixed training) | 23 ± 1 | 26 ± 1 | 67 ± 13 | 62 ± 12 | 70 ± 9 | 992 ± 587 |
| PPO (shared) (mixed training) | 24 ± 1 | 25 ± 0 | 79 ± 21 | 51 ± 5 | 82 ± 7 | 679 ± 352 |

**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 49 ± 1 | 382 ± 116 | 788 ± 141 | 221 ± 105 | 6477 ± 7113 |
| Actuated | 4 ± 0 | 10 ± 1 | 185 ± 129 | 53 ± 2 | 132 ± 37 | 6417 ± 7906 |
| Independent DQN (mixed training) | 7 ± 0 | 12 ± 0 | 38 ± 9 | 34 ± 4 | 31 ± 3 | 3933 ± 4735 |
| Shared DQN (mixed training) | 7 ± 0 | 12 ± 0 | 68 ± 59 | 34 ± 4 | 194 ± 248 | 2227 ± 1173 |
| Communicating DQN (mixed training) | 8 ± 1 | 12 ± 0 | 37 ± 6 | 37 ± 5 | 30 ± 5 | 4674 ± 4838 |
| PPO (shared) (mixed training) | 9 ± 1 | 12 ± 0 | 51 ± 27 | 35 ± 2 | 33 ± 5 | 2932 ± 2806 |

**Avg queue (cars per intersection)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 2.4 ± 0.0 | 4.9 ± 0.0 | 21.0 ± 3.5 | 25.2 ± 2.1 | 12.8 ± 2.1 | 33.2 ± 15.4 |
| Actuated | 0.4 ± 0.0 | 1.3 ± 0.0 | 10.7 ± 3.2 | 4.4 ± 0.2 | 7.9 ± 1.1 | 31.7 ± 17.9 |
| Independent DQN (mixed training) | 0.7 ± 0.0 | 1.8 ± 0.1 | 6.6 ± 1.0 | 5.1 ± 0.3 | 5.2 ± 0.4 | 28.1 ± 10.2 |
| Shared DQN (mixed training) | 0.8 ± 0.0 | 1.8 ± 0.1 | 7.4 ± 1.7 | 4.9 ± 0.5 | 7.8 ± 3.6 | 21.5 ± 6.3 |
| Communicating DQN (mixed training) | 0.8 ± 0.0 | 1.9 ± 0.1 | 6.7 ± 0.9 | 5.4 ± 0.7 | 5.1 ± 0.4 | 30.1 ± 12.8 |
| PPO (shared) (mixed training) | 0.7 ± 0.0 | 1.7 ± 0.0 | 7.5 ± 1.5 | 4.5 ± 0.3 | 5.5 ± 0.3 | 21.5 ± 8.9 |

**Avg travel time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 75.5 ± 0.5 | 78.2 ± 0.1 | 124.4 ± 11.4 | 144.2 ± 11.6 | 110.5 ± 8.3 | 161.3 ± 57.8 |
| Actuated | 59.0 ± 0.4 | 62.9 ± 0.1 | 94.6 ± 9.2 | 75.1 ± 1.8 | 92.7 ± 4.3 | 141.2 ± 66.5 |
| Independent DQN (mixed training) | 63.8 ± 0.2 | 67.1 ± 0.5 | 85.5 ± 4.7 | 81.5 ± 2.0 | 85.4 ± 2.1 | 185.1 ± 32.8 |
| Shared DQN (mixed training) | 64.0 ± 0.6 | 67.3 ± 0.4 | 86.8 ± 5.5 | 80.2 ± 3.3 | 91.7 ± 8.0 | 183.8 ± 24.4 |
| Communicating DQN (mixed training) | 64.1 ± 0.6 | 67.7 ± 0.5 | 86.1 ± 4.3 | 82.9 ± 4.5 | 84.6 ± 2.3 | 180.6 ± 46.4 |
| PPO (shared) (mixed training) | 63.2 ± 0.5 | 66.3 ± 0.4 | 89.3 ± 6.8 | 77.0 ± 2.0 | 87.6 ± 1.8 | 190.9 ± 42.9 |

**Throughput (trips completed in 1 h)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 1574 ± 27 | 3138 ± 23 | 5011 ± 120 | 4243 ± 36 | 4114 ± 48 | 2713 ± 722 |
| Actuated | 1581 ± 27 | 3150 ± 24 | 5114 ± 83 | 4577 ± 36 | 4125 ± 52 | 2708 ± 754 |
| Independent DQN (mixed training) | 1577 ± 23 | 3147 ± 19 | 5146 ± 48 | 4570 ± 30 | 4119 ± 44 | 2857 ± 343 |
| Shared DQN (mixed training) | 1577 ± 24 | 3147 ± 20 | 5117 ± 81 | 4572 ± 29 | 4071 ± 97 | 3040 ± 157 |
| Communicating DQN (mixed training) | 1577 ± 24 | 3146 ± 20 | 5145 ± 44 | 4570 ± 31 | 4122 ± 44 | 2793 ± 500 |
| PPO (shared) (mixed training) | 1578 ± 22 | 3147 ± 21 | 5131 ± 60 | 4576 ± 30 | 4121 ± 44 | 3069 ± 217 |

**Vehicles left in the network**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 2 | 76 ± 4 | 238 ± 34 | 208 ± 20 | 76 ± 12 | 226 ± 221 |
| Actuated | 25 ± 3 | 64 ± 4 | 171 ± 64 | 82 ± 7 | 65 ± 11 | 206 ± 244 |
| Independent DQN (mixed training) | 29 ± 2 | 67 ± 4 | 139 ± 20 | 89 ± 10 | 71 ± 10 | 208 ± 134 |
| Shared DQN (mixed training) | 29 ± 2 | 67 ± 4 | 165 ± 50 | 87 ± 10 | 115 ± 69 | 132 ± 95 |
| Communicating DQN (mixed training) | 29 ± 2 | 68 ± 7 | 140 ± 17 | 89 ± 8 | 68 ± 9 | 214 ± 171 |
| PPO (shared) (mixed training) | 28 ± 1 | 67 ± 4 | 154 ± 36 | 83 ± 10 | 69 ± 9 | 110 ± 114 |

**Signal switches per junction per hour**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 |
| Actuated | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 |
| Independent DQN (mixed training) | 200 ± 3 | 228 ± 2 | 230 ± 2 | 208 ± 3 | 227 ± 1 | 195 ± 13 |
| Shared DQN (mixed training) | 214 ± 17 | 230 ± 6 | 228 ± 3 | 201 ± 6 | 222 ± 8 | 206 ± 5 |
| Communicating DQN (mixed training) | 214 ± 11 | 232 ± 3 | 232 ± 2 | 208 ± 4 | 229 ± 2 | 189 ± 19 |
| PPO (shared) (mixed training) | 204 ± 12 | 231 ± 4 | 234 ± 1 | 187 ± 6 | 231 ± 1 | 210 ± 6 |
