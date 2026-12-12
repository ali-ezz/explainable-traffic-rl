
**Avg waiting time, ALL vehicles (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 26.1 ± 0.5 | 28.1 ± 0.2 | 69.4 ± 4.9 | 81.4 ± 6.1 | 40.4 ± 2.7 | 153.2 ± 148.3 |
| Actuated | 4.4 ± 0.1 | 6.3 ± 0.2 | 26.6 ± 2.5 | 15.0 ± 0.9 | 15.7 ± 1.7 | 191.8 ± 137.7 |
| Independent DQN (mixed training) | 11.2 ± 0.1 | 13.2 ± 0.6 | 24.3 ± 0.8 | 19.8 ± 0.6 | 18.4 ± 1.0 | 151.7 ± 113.8 |
| Shared DQN (mixed training) | 12.6 ± 1.4 | 14.1 ± 0.3 | 24.3 ± 1.0 | 18.8 ± 1.1 | 19.1 ± 1.1 | 102.0 ± 100.6 |
| Communicating DQN (mixed training) | 11.8 ± 0.6 | 13.6 ± 0.4 | 31.3 ± 16.7 | 19.1 ± 0.7 | 18.8 ± 1.6 | 79.4 ± 26.9 |
| PPO (shared) (mixed training) | 9.7 ± 0.8 | 11.9 ± 0.8 | 23.2 ± 1.6 | 17.0 ± 0.5 | 16.6 ± 1.5 | 76.3 ± 91.4 |

**Avg waiting time, completed trips (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 26.4 ± 0.5 | 28.4 ± 0.3 | 67.7 ± 4.6 | 75.0 ± 6.7 | 40.9 ± 2.7 | 55.7 ± 23.4 |
| Actuated | 4.5 ± 0.1 | 6.4 ± 0.2 | 26.9 ± 2.4 | 15.1 ± 1.0 | 15.9 ± 1.7 | 15.9 ± 15.8 |
| Independent DQN (mixed training) | 11.4 ± 0.1 | 13.3 ± 0.6 | 24.6 ± 0.9 | 20.0 ± 0.6 | 18.6 ± 1.0 | 38.6 ± 18.0 |
| Shared DQN (mixed training) | 12.7 ± 1.5 | 14.2 ± 0.3 | 24.6 ± 0.9 | 19.0 ± 1.1 | 19.3 ± 1.1 | 39.7 ± 11.2 |
| Communicating DQN (mixed training) | 12.0 ± 0.5 | 13.7 ± 0.4 | 28.4 ± 8.8 | 19.3 ± 0.7 | 19.1 ± 1.7 | 74.4 ± 20.3 |
| PPO (shared) (mixed training) | 9.8 ± 0.8 | 12.0 ± 0.9 | 23.4 ± 1.6 | 17.1 ± 0.5 | 16.8 ± 1.5 | 37.0 ± 9.3 |

**Waiting time of vehicles still in the network (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 18.1 ± 5.0 | 18.4 ± 2.8 | 102.6 ± 6.7 | 190.7 ± 23.6 | 19.5 ± 1.1 | 422.5 ± 697.7 |
| Actuated | 3.3 ± 0.5 | 3.6 ± 1.6 | 18.4 ± 6.6 | 12.5 ± 2.1 | 4.7 ± 1.0 | 774.8 ± 668.9 |
| Independent DQN (mixed training) | 6.6 ± 1.3 | 7.5 ± 1.2 | 14.6 ± 1.4 | 14.3 ± 2.4 | 8.0 ± 0.6 | 539.7 ± 584.8 |
| Shared DQN (mixed training) | 7.7 ± 1.0 | 7.8 ± 1.3 | 14.9 ± 3.0 | 11.9 ± 1.6 | 7.8 ± 1.0 | 323.8 ± 502.6 |
| Communicating DQN (mixed training) | 6.5 ± 1.1 | 7.9 ± 0.7 | 66.3 ± 128.8 | 13.6 ± 2.9 | 7.4 ± 1.3 | 112.7 ± 146.5 |
| PPO (shared) (mixed training) | 4.4 ± 0.9 | 7.0 ± 1.0 | 16.5 ± 1.9 | 11.7 ± 0.8 | 7.0 ± 0.7 | 185.4 ± 437.7 |

**95th percentile vehicle wait (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 58 ± 1 | 61 ± 1 | 239 ± 46 | 316 ± 62 | 98 ± 17 | 859 ± 930 |
| Actuated | 13 ± 0 | 18 ± 1 | 89 ± 15 | 52 ± 3 | 57 ± 7 | 1301 ± 945 |
| Independent DQN (mixed training) | 27 ± 0 | 31 ± 1 | 69 ± 5 | 53 ± 3 | 49 ± 6 | 990 ± 756 |
| Shared DQN (mixed training) | 32 ± 5 | 32 ± 1 | 74 ± 5 | 52 ± 5 | 52 ± 5 | 649 ± 656 |
| Communicating DQN (mixed training) | 29 ± 3 | 31 ± 1 | 124 ± 125 | 52 ± 3 | 50 ± 8 | 533 ± 195 |
| PPO (shared) (mixed training) | 26 ± 1 | 29 ± 1 | 73 ± 9 | 50 ± 4 | 48 ± 6 | 496 ± 629 |

**Worst-lane waiting time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 32 ± 0 | 48 ± 0 | 719 ± 295 | 573 ± 56 | 99 ± 13 | 6166 ± 7970 |
| Actuated | 4 ± 0 | 8 ± 1 | 147 ± 42 | 52 ± 9 | 45 ± 10 | 9964 ± 7827 |
| Independent DQN (mixed training) | 9 ± 0 | 13 ± 0 | 41 ± 3 | 33 ± 3 | 22 ± 2 | 7038 ± 6421 |
| Shared DQN (mixed training) | 12 ± 4 | 14 ± 1 | 43 ± 3 | 35 ± 5 | 23 ± 2 | 3642 ± 5131 |
| Communicating DQN (mixed training) | 11 ± 3 | 14 ± 1 | 163 ± 290 | 33 ± 3 | 24 ± 7 | 1483 ± 648 |
| PPO (shared) (mixed training) | 9 ± 0 | 13 ± 0 | 44 ± 6 | 35 ± 4 | 22 ± 2 | 2542 ± 5188 |

**Avg queue (cars per intersection)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 1.5 ± 0.0 | 3.2 ± 0.1 | 15.2 ± 1.2 | 15.4 ± 1.3 | 6.0 ± 0.5 | 15.4 ± 13.6 |
| Actuated | 0.2 ± 0.0 | 0.7 ± 0.0 | 5.7 ± 0.6 | 2.7 ± 0.2 | 2.2 ± 0.3 | 18.8 ± 13.2 |
| Independent DQN (mixed training) | 0.5 ± 0.0 | 1.2 ± 0.1 | 4.9 ± 0.2 | 3.5 ± 0.1 | 2.4 ± 0.2 | 15.1 ± 10.9 |
| Shared DQN (mixed training) | 0.6 ± 0.1 | 1.3 ± 0.0 | 4.9 ± 0.3 | 3.3 ± 0.2 | 2.5 ± 0.2 | 10.1 ± 9.5 |
| Communicating DQN (mixed training) | 0.6 ± 0.0 | 1.3 ± 0.1 | 6.4 ± 3.5 | 3.3 ± 0.1 | 2.5 ± 0.3 | 8.5 ± 3.0 |
| PPO (shared) (mixed training) | 0.5 ± 0.0 | 1.1 ± 0.1 | 4.7 ± 0.4 | 2.9 ± 0.1 | 2.2 ± 0.2 | 7.7 ± 9.0 |

**Avg travel time (s)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 98.2 ± 0.4 | 101.5 ± 0.3 | 153.1 ± 5.0 | 163.5 ± 8.3 | 119.0 ± 4.2 | 138.5 ± 31.8 |
| Actuated | 77.4 ± 0.1 | 80.8 ± 0.6 | 110.0 ± 3.5 | 93.7 ± 1.7 | 94.2 ± 2.3 | 95.4 ± 21.8 |
| Independent DQN (mixed training) | 86.0 ± 0.2 | 89.8 ± 1.1 | 110.3 ± 1.6 | 102.2 ± 1.2 | 99.3 ± 1.7 | 126.1 ± 24.5 |
| Shared DQN (mixed training) | 87.7 ± 1.7 | 91.0 ± 0.5 | 110.5 ± 1.8 | 100.2 ± 2.1 | 100.6 ± 2.1 | 129.3 ± 16.2 |
| Communicating DQN (mixed training) | 86.6 ± 0.4 | 90.2 ± 0.8 | 114.4 ± 9.9 | 100.7 ± 1.2 | 99.9 ± 2.7 | 169.3 ± 21.9 |
| PPO (shared) (mixed training) | 83.0 ± 1.5 | 87.2 ± 1.6 | 108.2 ± 3.1 | 96.0 ± 1.1 | 95.9 ± 2.6 | 124.9 ± 13.1 |

**Throughput (trips completed in 1 h)**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 1728 ± 16 | 3513 ± 47 | 6839 ± 66 | 5881 ± 41 | 4723 ± 71 | 3149 ± 673 |
| Actuated | 1740 ± 20 | 3534 ± 51 | 7064 ± 58 | 6191 ± 71 | 4744 ± 73 | 2842 ± 611 |
| Independent DQN (mixed training) | 1737 ± 18 | 3526 ± 48 | 7062 ± 51 | 6168 ± 60 | 4736 ± 61 | 3064 ± 540 |
| Shared DQN (mixed training) | 1735 ± 18 | 3525 ± 49 | 7063 ± 50 | 6183 ± 64 | 4736 ± 61 | 3246 ± 476 |
| Communicating DQN (mixed training) | 1736 ± 20 | 3527 ± 47 | 6983 ± 220 | 6173 ± 64 | 4736 ± 61 | 3445 ± 99 |
| PPO (shared) (mixed training) | 1740 ± 19 | 3531 ± 49 | 7060 ± 47 | 6185 ± 61 | 4739 ± 66 | 3362 ± 397 |

**Vehicles left in the network**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 59 ± 4 | 102 ± 25 | 357 ± 44 | 346 ± 16 | 108 ± 15 | 335 ± 382 |
| Actuated | 47 ± 8 | 81 ± 22 | 222 ± 46 | 185 ± 5 | 87 ± 16 | 518 ± 383 |
| Independent DQN (mixed training) | 50 ± 8 | 89 ± 17 | 224 ± 30 | 208 ± 8 | 95 ± 14 | 402 ± 342 |
| Shared DQN (mixed training) | 52 ± 7 | 90 ± 16 | 222 ± 36 | 193 ± 10 | 95 ± 15 | 278 ± 292 |
| Communicating DQN (mixed training) | 51 ± 10 | 88 ± 17 | 265 ± 106 | 203 ± 12 | 96 ± 17 | 164 ± 108 |
| PPO (shared) (mixed training) | 47 ± 8 | 84 ± 16 | 226 ± 35 | 191 ± 6 | 92 ± 16 | 190 ± 274 |

**Signal switches per junction per hour**

| Controller | light | normal | rush | uneven | surge* | blocked* |
|---|---|---|---|---|---|---|
| Fixed-time | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 |
| Actuated | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 | 0 ± 0 |
| Independent DQN (mixed training) | 179 ± 3 | 218 ± 3 | 232 ± 1 | 212 ± 1 | 222 ± 1 | 193 ± 16 |
| Shared DQN (mixed training) | 185 ± 18 | 222 ± 10 | 233 ± 2 | 204 ± 11 | 225 ± 8 | 205 ± 16 |
| Communicating DQN (mixed training) | 168 ± 7 | 216 ± 4 | 227 ± 6 | 205 ± 7 | 219 ± 4 | 200 ± 4 |
| PPO (shared) (mixed training) | 207 ± 7 | 228 ± 5 | 230 ± 2 | 192 ± 3 | 227 ± 3 | 211 ± 12 |
