# Heston basket study: tables

Written by `run.py report` from the files in `raw/`.

## Case A

Reference price 5.679124, standard error 3.42e-06 (268435456 paths of antithetic with multi_fit1d).

### Classical methods, selection seeds

| method | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d | 1.955e+04 | 1 | 0.83 | 0.0067 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d | 6.246e+04 | 0.5278 | 1.06 | 0.0988 | 131072 |
| rqmc_lead/lead64/m65536/multi_fit1d | 1.506e+04 | 0.4916 | 1.07 | 0.0319 | 65536 |
| rqmc_lead/lead16/m262144/multi_fit1d | 4.880e+04 | 0.4361 | -0.44 | 0.0317 | 262144 |
| rqmc_lead/lead256/m262144/multi_fit1d | 7.301e+04 | 0.4232 | 0.14 | 0.352 | 65536 |
| rqmc_full/m262144/geo | 1.141e+05 | 0.4011 | 2.09 | 6.19 | 262144 |
| rqmc_full/m262144/multi_fit1d | 1.150e+05 | 0.4003 | 2.46 | 6.16 | 262144 |
| rqmc_lead/lead16/m65536/multi_fit1d | 1.059e+04 | 0.3689 | 2.59 | 0.0107 | 65536 |
| rqmc_full/m262144/multi | 1.012e+05 | 0.3543 | 1.41 | 6.11 | 262144 |
| plain/multi_fit1d | 6.889e+03 | 0.3533 | 1.68 | 0.00674 | 131072 |
| rqmc_lead/lead256/m65536/multi_fit1d | 1.465e+04 | 0.331 | 1.87 | 0.107 | 32768 |
| rqmc_full/m65536/geo | 1.978e+04 | 0.2763 | 2.49 | 1.5 | 32768 |
| rqmc_full/m65536/multi_fit1d | 1.971e+04 | 0.2692 | 0.19 | 1.52 | 65536 |
| rqmc_full/m262144/fit1d | 7.401e+04 | 0.258 | 3.33 | 6.18 | 262144 |
| rqmc_lead/lead64/m65536/geo | 7.538e+03 | 0.2556 | 0.62 | 0.031 | 32768 |
| rqmc_lead/lead256/m65536/geo | 1.075e+04 | 0.253 | -0.14 | 0.107 | 32768 |
| rqmc_lead/lead64/m262144/geo | 2.857e+04 | 0.2475 | 1.69 | 0.0976 | 131072 |
| rqmc_lead/lead256/m262144/geo | 4.066e+04 | 0.239 | 1.73 | 0.351 | 32768 |
| rqmc_lead/lead64/m262144/multi | 2.777e+04 | 0.2383 | 0.79 | 0.0979 | 131072 |
| rqmc_lead/lead256/m65536/fit1d | 1.012e+04 | 0.2308 | 0.67 | 0.107 | 32768 |
| rqmc_lead/lead64/m65536/multi | 6.819e+03 | 0.2294 | -0.57 | 0.0312 | 32768 |
| rqmc_lead/lead64/m65536/fit1d | 6.838e+03 | 0.224 | 0.49 | 0.0311 | 65536 |
| rqmc_lead/lead256/m262144/none | 3.774e+04 | 0.2232 | 3.06 | 0.352 | 32768 |
| rqmc_full/m65536/fit1d | 1.582e+04 | 0.2164 | 2.09 | 1.49 | 65536 |
| rqmc_lead/lead256/m262144/fit1d | 3.614e+04 | 0.2101 | 2.58 | 0.356 | 131072 |
| rqmc_lead/lead256/m262144/multi | 3.569e+04 | 0.2082 | 0.93 | 0.355 | 32768 |
| rqmc_full/m65536/multi | 1.440e+04 | 0.2004 | 0.75 | 1.48 | 32768 |
| rqmc_lead/lead64/m262144/fit1d | 2.323e+04 | 0.197 | 0.13 | 0.0986 | 131072 |
| rqmc_lead/lead16/m65536/multi | 5.239e+03 | 0.1873 | 0.65 | 0.00968 | 65536 |
| rqmc_lead/lead256/m65536/none | 7.647e+03 | 0.1805 | 1.61 | 0.104 | 32768 |
| rqmc_lead/lead256/m65536/multi | 7.492e+03 | 0.1756 | 0.40 | 0.107 | 32768 |
| rqmc_lead/lead16/m65536/fit1d | 4.577e+03 | 0.1601 | -1.23 | 0.0102 | 65536 |
| rqmc_lead/lead16/m262144/geo | 1.683e+04 | 0.1548 | 0.49 | 0.0299 | 262144 |
| rqmc_lead/lead16/m262144/multi | 1.512e+04 | 0.1374 | 0.55 | 0.0302 | 131072 |
| rqmc_full/m262144/none | 3.888e+04 | 0.1366 | 1.37 | 6.18 | 262144 |
| rqmc_lead/lead16/m262144/fit1d | 1.485e+04 | 0.1336 | -0.05 | 0.0312 | 262144 |
| rqmc_lead/lead16/m65536/geo | 3.583e+03 | 0.1293 | 1.16 | 0.0106 | 65536 |
| plain/fit1d | 1.612e+03 | 0.08513 | -0.57 | 0.00848 | 131072 |
| plain/multi | 1.394e+03 | 0.07712 | 0.23 | 0.00633 | 131072 |
| plain/geo | 1.317e+03 | 0.07431 | 0.85 | 0.0868 | 131072 |
| antithetic/fit1d | 1.398e+03 | 0.07355 | 0.86 | 0.00658 | 131072 |
| antithetic/multi | 1.315e+03 | 0.07256 | 1.17 | 0.00635 | 131072 |
| rqmc_full/m65536/none | 5.093e+03 | 0.07131 | 1.23 | 1.54 | 32768 |
| antithetic/geo | 891.4 | 0.05003 | 1.27 | 0.00627 | 131072 |
| rqmc_lead/lead64/m262144/none | 1.150e+03 | 0.00999 | 0.36 | 0.0936 | 131072 |
| rqmc_lead/lead64/m65536/none | 243 | 0.00828 | -0.60 | 0.026 | 32768 |
| rqmc_lead/lead16/m262144/none | 321.5 | 0.002962 | -1.14 | 0.0241 | 262144 |
| rqmc_lead/lead16/m65536/none | 81.37 | 0.002946 | -0.55 | 0.0108 | 65536 |
| antithetic/none | 2.311 | 1.298e-04 | -1.12 | 1.093e-04 | 131072 |
| plain/none | 1 | 5.680e-05 | 0.20 | 0.00188 | 262144 |

### Trained networks

| network | target | parameters | train s | final loss / variance | quadrature change | quadrature - brute force | brute force se |
| --- | --- | --- | --- | --- | --- | --- | --- |
| payoff_d2_w4x1 | payoff | 4017 | 4.1 | 0.002852 | 2.697e-08 | -0.001164 | 0.001857 |
| payoff_d2_w16x2 | payoff | 4337 | 3.9 | 6.240e-04 | 3.906e-08 | -5.520e-04 | 0.001859 |
| payoff_d2_w64x2 | payoff | 8417 | 3.9 | 4.752e-04 | 8.774e-10 | -7.873e-04 | 0.001859 |
| payoff_d2_w256x2 | payoff | 70817 | 4.2 | 4.487e-04 | 2.764e-10 | -9.445e-04 | 0.001859 |
| payoff_d2_w1024x2 | payoff | 1057697 | 11.1 | 4.216e-04 | 1.312e-08 | 0.001902 | 0.001858 |
| payoff_d2_w2048x3 | payoff | 8404897 | 68.3 | 4.104e-04 | 1.135e-09 | 0.002002 | 0.001858 |
| payoff_d1_w64x2 | payoff | 6353 | 3.8 | 4.127e-04 | 1.233e-08 | -0.001059 | 0.001859 |
| payoff_d3_w64x2 | payoff | 10481 | 3.9 | 4.752e-04 | 1.551e-09 | 0.003743 | 0.001858 |
| payoff_d4_w64x2 | payoff | 12545 | 3.9 | 4.671e-04 | 8.252e-07 | 0.004263 | 0.001858 |
| residual_d2_w4x1 | residual | 4017 | 6.0 | 0.5395 | 1.370e-10 | -2.278e-05 | 1.568e-05 |
| residual_d2_w16x2 | residual | 4337 | 6.3 | 0.4157 | 4.550e-10 | -2.881e-06 | 1.959e-05 |
| residual_d2_w64x2 | residual | 8417 | 6.4 | 0.3774 | 2.749e-10 | -1.110e-05 | 1.977e-05 |
| residual_d2_w256x2 | residual | 70817 | 6.4 | 0.482 | 2.580e-09 | 3.733e-05 | 1.984e-05 |
| residual_d2_w1024x2 | residual | 1057697 | 12.3 | 0.3253 | 5.067e-10 | 2.951e-05 | 1.992e-05 |
| residual_d2_w2048x3 | residual | 8404897 | 69.7 | 0.2925 | 3.831e-10 | -1.685e-05 | 2.075e-05 |
| residual_d1_w64x2 | residual | 6353 | 6.4 | 0.6338 | 1.277e-09 | 1.046e-05 | 1.508e-05 |
| residual_d3_w64x2 | residual | 10481 | 6.6 | 0.2902 | 6.806e-09 | 1.137e-05 | 2.068e-05 |
| residual_d4_w64x2 | residual | 12545 | 6.6 | 0.2906 | 1.276e-06 | -2.448e-05 | 2.082e-05 |

### Network methods, selection seeds

| method | parameters | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d/residual_d2_w16x2 | 4337 | 3.984e+04 | 1.67 | 1.36 | 6.93 | 131072 |
| antithetic/multi_fit1d/residual_d2_w64x2 | 8417 | 4.150e+04 | 1.589 | -0.42 | 6.98 | 131072 |
| antithetic/multi_fit1d/residual_d3_w64x2 | 10481 | 3.963e+04 | 1.447 | -1.39 | 7.41 | 131072 |
| antithetic/multi_fit1d/residual_d4_w64x2 | 12545 | 4.061e+04 | 1.414 | -0.72 | 15.5 | 131072 |
| antithetic/multi_fit1d/residual_d2_w4x1 | 4017 | 2.560e+04 | 1.094 | 0.77 | 6.54 | 131072 |
| antithetic/multi_fit1d/residual_d2_w256x2 | 70817 | 3.918e+04 | 1.071 | 0.68 | 7.05 | 131072 |
| antithetic/multi_fit1d/residual_d1_w64x2 | 6353 | 2.182e+04 | 0.9093 | -0.23 | 6.44 | 131072 |
| plain/multi_fit1d/residual_d3_w64x2 | 10481 | 2.153e+04 | 0.7861 | -1.16 | 7.41 | 131072 |
| plain/multi_fit1d/residual_d4_w64x2 | 12545 | 2.109e+04 | 0.7355 | 0.90 | 15.4 | 131072 |
| plain/multi_fit1d/residual_d2_w64x2 | 8417 | 1.873e+04 | 0.7175 | 1.57 | 6.98 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w64x2 | 8417 | 8.677e+04 | 0.7007 | 1.26 | 7.07 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w256x2 | 70817 | 9.023e+04 | 0.6791 | 0.56 | 7.14 | 131072 |
| plain/multi_fit1d/residual_d2_w16x2 | 4337 | 1.498e+04 | 0.629 | -0.41 | 6.93 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d4_w64x2 | 12545 | 7.693e+04 | 0.617 | 2.00 | 15.5 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d1_w64x2 | 6353 | 7.403e+04 | 0.6051 | 0.88 | 6.53 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d3_w64x2 | 10481 | 7.380e+04 | 0.5943 | 0.94 | 7.51 | 131072 |
| plain/multi_fit1d/residual_d2_w4x1 | 4017 | 1.371e+04 | 0.5853 | -1.08 | 6.55 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w16x2 | 4337 | 6.610e+04 | 0.5476 | -0.10 | 7.02 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w4x1 | 4017 | 6.519e+04 | 0.5428 | 1.05 | 6.63 | 131072 |
| plain/multi_fit1d/residual_d2_w256x2 | 70817 | 1.900e+04 | 0.5301 | 0.30 | 7.05 | 65536 |
| plain/multi_fit1d/residual_d1_w64x2 | 6353 | 8.949e+03 | 0.373 | 0.90 | 6.44 | 131072 |
| antithetic/multi_fit1d/residual_d2_w1024x2 | 1057697 | 4.675e+04 | 0.3329 | 0.00 | 13.9 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w1024x2 | 1057697 | 7.811e+04 | 0.3277 | 0.72 | 14 | 65536 |
| rqmc_lead/lead64/m262144/none/payoff_d1_w64x2 | 6353 | 3.653e+04 | 0.3068 | 0.70 | 3.95 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w256x2 | 70817 | 3.954e+04 | 0.2986 | 2.49 | 4.89 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w64x2 | 8417 | 2.906e+04 | 0.2421 | 1.40 | 4.64 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d4_w64x2 | 12545 | 2.594e+04 | 0.2136 | 1.65 | 12.8 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w1024x2 | 1057697 | 4.294e+04 | 0.1834 | 1.47 | 12.8 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d3_w64x2 | 10481 | 2.050e+04 | 0.1696 | 1.99 | 4.77 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w2048x3 | 8404897 | 1.504e+05 | 0.1693 | 1.89 | 81.5 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w16x2 | 4337 | 1.977e+04 | 0.169 | 2.15 | 4.61 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w4x1 | 4017 | 1.884e+04 | 0.1622 | 0.80 | 4.83 | 131072 |
| plain/multi_fit1d/residual_d2_w1024x2 | 1057697 | 1.864e+04 | 0.1328 | 0.13 | 13.9 | 32768 |
| plain/none/payoff_d1_w64x2 | 6353 | 2.582e+03 | 0.1164 | 2.19 | 4.7 | 131072 |
| plain/none/payoff_d2_w64x2 | 8417 | 2.479e+03 | 0.1051 | 0.52 | 4.54 | 131072 |
| antithetic/none/payoff_d1_w64x2 | 6353 | 2.195e+03 | 0.09882 | -0.14 | 3.85 | 131072 |
| antithetic/none/payoff_d2_w16x2 | 4337 | 1.961e+03 | 0.09122 | 2.34 | 4.51 | 131072 |
| antithetic/none/payoff_d2_w64x2 | 8417 | 2.101e+03 | 0.08905 | -1.20 | 4.54 | 131072 |
| plain/none/payoff_d3_w64x2 | 10481 | 2.081e+03 | 0.08303 | 3.04 | 5.52 | 131072 |
| antithetic/none/payoff_d3_w64x2 | 10481 | 2.066e+03 | 0.08233 | 0.78 | 4.68 | 131072 |
| plain/none/payoff_d4_w64x2 | 12545 | 2.086e+03 | 0.07927 | 0.40 | 13.6 | 131072 |
| plain/none/payoff_d2_w256x2 | 70817 | 2.511e+03 | 0.0773 | 0.38 | 4.78 | 32768 |
| plain/none/payoff_d2_w16x2 | 4337 | 1.645e+03 | 0.07621 | 2.00 | 4.51 | 65536 |
| antithetic/multi_fit1d/residual_d2_w2048x3 | 8404897 | 5.866e+04 | 0.07429 | -0.01 | 81.4 | 32768 |
| antithetic/none/payoff_d4_w64x2 | 12545 | 1.808e+03 | 0.06864 | 0.67 | 12.8 | 131072 |
| antithetic/none/payoff_d2_w256x2 | 70817 | 1.952e+03 | 0.06246 | 0.24 | 4.78 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w2048x3 | 8404897 | 5.072e+04 | 0.05713 | 0.58 | 79.8 | 32768 |
| plain/multi_fit1d/residual_d2_w2048x3 | 8404897 | 2.812e+04 | 0.03551 | 0.93 | 81.4 | 32768 |
| antithetic/none/payoff_d2_w4x1 | 4017 | 535.9 | 0.0255 | 0.95 | 4.73 | 131072 |
| plain/none/payoff_d2_w1024x2 | 1057697 | 2.668e+03 | 0.01953 | -0.17 | 12.7 | 32768 |
| antithetic/none/payoff_d2_w1024x2 | 1057697 | 2.564e+03 | 0.01882 | -0.33 | 12.7 | 32768 |
| plain/none/payoff_d2_w4x1 | 4017 | 376.5 | 0.01797 | -1.05 | 5.98 | 131072 |
| plain/none/payoff_d2_w2048x3 | 8404897 | 3.051e+03 | 0.003909 | -0.04 | 79.7 | 32768 |
| antithetic/none/payoff_d2_w2048x3 | 8404897 | 2.663e+03 | 0.0034 | 0.52 | 79.7 | 32768 |

### Reproduction of the paper's Table 5, Asian column

| method | variance ratio vs plain | cost | speed-up |
| --- | --- | --- | --- |
| paper, method 2, Table 5 | 502.49 | 1.27 | 395.66 |
| ours, method 2, best payoff network: plain/none/payoff_d1_w64x2 | 2.582e+03 | 409.5 | 6.305 |
| ours, best classical: antithetic/multi_fit1d | 1.955e+04 | 1.693 | 1.155e+04 |
| ours, best network: antithetic/multi_fit1d/residual_d2_w16x2 | 3.984e+04 | 603 | 66.07 |

Cost is (setup + pricing time) / plain pricing time, both at the 634311 paths plain Monte Carlo needs for a standard error of 0.01.

### Final comparison, final seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.67913 | 1.186e-08 | 0.005599 | 1.506e+10 | 0.477 |
| network | antithetic/multi_fit1d/residual_d2_w16x2 | 5.67913 | 7.244e-09 | 0.006494 | 2.126e+10 | 6.98 |

- efficiency ratio network / classical: 1.412, 95% interval [1.25, 1.599], network wins: True
- with setup time at standard error 0.01: 0.06837, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 4.704e-07, classical 6.642e-07
- pricings before the network's setup pays back: 33563578

### Rerun comparison, rerun seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.67912 | 1.087e-08 | 0.005674 | 1.622e+10 | 0.47 |
| network | antithetic/multi_fit1d/residual_d2_w16x2 | 5.67913 | 7.352e-09 | 0.006361 | 2.138e+10 | 7.26 |

- efficiency ratio network / classical: 1.318, 95% interval [1.163, 1.488], network wins: True
- with setup time at standard error 0.01: 0.06474, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 4.677e-07, classical 6.165e-07
- pricings before the network's setup pays back: 45623324

## Case B

Reference price 5.481385, standard error 2.58e-05 (268435456 paths of antithetic with multi_fit1d).

### Classical methods, selection seeds

| method | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d | 135.7 | 1 | -0.02 | 0.0143 | 131072 |
| antithetic/multi | 76.68 | 0.5791 | -0.95 | 0.0129 | 65536 |
| plain/multi_fit1d | 64.76 | 0.482 | 1.13 | 0.0143 | 131072 |
| plain/multi | 49.2 | 0.3768 | 1.73 | 0.0131 | 65536 |
| rqmc_full/m262144/multi_fit1d | 740.2 | 0.3626 | -0.02 | 15.7 | 65536 |
| rqmc_full/m65536/multi | 180 | 0.3526 | -0.81 | 3.98 | 65536 |
| rqmc_full/m262144/multi | 690.2 | 0.3398 | 1.10 | 15.7 | 65536 |
| rqmc_full/m65536/multi_fit1d | 144.8 | 0.2825 | 0.09 | 3.98 | 65536 |
| rqmc_full/m262144/geo | 475.4 | 0.2344 | 0.29 | 15.8 | 65536 |
| rqmc_full/m65536/none | 92.42 | 0.1811 | 2.22 | 4.01 | 65536 |
| plain/fit1d | 23.26 | 0.1759 | -0.93 | 0.0154 | 131072 |
| rqmc_full/m65536/geo | 89.02 | 0.1747 | 0.06 | 3.95 | 65536 |
| rqmc_full/m262144/none | 283.7 | 0.14 | -0.56 | 15.7 | 65536 |
| rqmc_lead/lead16/m262144/multi_fit1d | 103.8 | 0.1317 | -1.35 | 0.0466 | 262144 |
| rqmc_full/m65536/fit1d | 66.39 | 0.1296 | -1.40 | 4 | 65536 |
| rqmc_lead/lead64/m262144/multi_fit1d | 101.3 | 0.1238 | 0.83 | 0.114 | 262144 |
| rqmc_lead/lead16/m262144/multi | 94.1 | 0.1201 | 2.15 | 0.0458 | 262144 |
| antithetic/fit1d | 15.06 | 0.1124 | -0.82 | 0.0133 | 131072 |
| rqmc_lead/lead64/m262144/multi | 87.92 | 0.1081 | 1.61 | 0.114 | 262144 |
| rqmc_lead/lead16/m65536/multi_fit1d | 22.26 | 0.09625 | -0.09 | 0.027 | 65536 |
| rqmc_full/m262144/fit1d | 187.1 | 0.09175 | 0.89 | 15.6 | 65536 |
| rqmc_lead/lead16/m65536/multi | 20.18 | 0.08804 | 0.37 | 0.026 | 65536 |
| rqmc_lead/lead256/m262144/multi | 97.15 | 0.08472 | -2.00 | 0.379 | 262144 |
| rqmc_lead/lead64/m65536/multi | 19.47 | 0.08097 | -1.64 | 0.0464 | 65536 |
| rqmc_lead/lead256/m65536/multi_fit1d | 24.79 | 0.07867 | 0.04 | 0.122 | 32768 |
| antithetic/geo | 9.883 | 0.07551 | 0.62 | 0.013 | 65536 |
| rqmc_lead/lead256/m262144/multi_fit1d | 86.74 | 0.07544 | 1.40 | 0.38 | 262144 |
| rqmc_lead/lead64/m65536/multi_fit1d | 17.64 | 0.07237 | -0.94 | 0.0475 | 32768 |
| plain/geo | 8.475 | 0.06555 | 1.19 | 0.092 | 65536 |
| rqmc_lead/lead256/m65536/multi | 18.26 | 0.05823 | 0.57 | 0.12 | 32768 |
| rqmc_lead/lead16/m262144/fit1d | 39.9 | 0.05074 | 1.96 | 0.0466 | 262144 |
| rqmc_lead/lead64/m262144/geo | 36.11 | 0.04459 | 0.35 | 0.114 | 262144 |
| rqmc_lead/lead64/m262144/none | 33.46 | 0.04134 | 0.98 | 0.103 | 262144 |
| rqmc_lead/lead64/m262144/fit1d | 33.15 | 0.04058 | 1.59 | 0.115 | 262144 |
| rqmc_lead/lead16/m262144/geo | 30.63 | 0.03925 | -0.41 | 0.0455 | 262144 |
| rqmc_lead/lead64/m65536/fit1d | 8.648 | 0.03576 | 1.44 | 0.0469 | 65536 |
| rqmc_lead/lead16/m65536/fit1d | 8.206 | 0.03553 | 0.60 | 0.0263 | 65536 |
| rqmc_lead/lead16/m262144/none | 27.68 | 0.03549 | 1.03 | 0.0363 | 262144 |
| rqmc_lead/lead16/m65536/geo | 7.913 | 0.03466 | -0.20 | 0.0262 | 65536 |
| rqmc_lead/lead64/m65536/geo | 8.308 | 0.03466 | 0.73 | 0.0459 | 32768 |
| rqmc_lead/lead256/m262144/none | 37.3 | 0.03257 | 1.77 | 0.368 | 262144 |
| rqmc_lead/lead16/m65536/none | 7.217 | 0.03165 | -0.44 | 0.0189 | 65536 |
| rqmc_lead/lead64/m65536/none | 6.725 | 0.0281 | -1.38 | 0.0366 | 32768 |
| rqmc_lead/lead256/m65536/fit1d | 8.572 | 0.02771 | 1.66 | 0.121 | 32768 |
| rqmc_lead/lead256/m262144/geo | 31.29 | 0.0273 | 0.83 | 0.377 | 262144 |
| rqmc_lead/lead256/m65536/geo | 8.409 | 0.02716 | -2.36 | 0.12 | 32768 |
| rqmc_lead/lead256/m65536/none | 8.203 | 0.02652 | -0.16 | 0.113 | 32768 |
| antithetic/none | 3.372 | 0.02592 | -0.00 | 1.887e-04 | 65536 |
| rqmc_lead/lead256/m262144/fit1d | 29.46 | 0.02567 | 0.51 | 0.377 | 262144 |
| plain/none | 1 | 0.007797 | -0.61 | 0.00182 | 65536 |

### Trained networks

| network | target | parameters | train s | final loss / variance | quadrature change | quadrature - brute force | brute force se |
| --- | --- | --- | --- | --- | --- | --- | --- |
| payoff_d2_w4x1 | payoff | 10017 | 8.1 | 0.02464 | 4.509e-10 | 5.310e-04 | 0.001432 |
| payoff_d2_w16x2 | payoff | 10337 | 7.7 | 0.02302 | 2.379e-08 | 4.219e-04 | 0.001435 |
| payoff_d2_w64x2 | payoff | 14417 | 7.9 | 0.02266 | 5.158e-10 | -3.009e-04 | 0.001436 |
| payoff_d2_w256x2 | payoff | 76817 | 9.2 | 0.02254 | 2.413e-09 | 0.002066 | 0.001435 |
| payoff_d2_w1024x2 | payoff | 1063697 | 16.4 | 0.02205 | 3.990e-08 | 9.291e-04 | 0.001436 |
| payoff_d2_w2048x3 | payoff | 8410897 | 75.1 | 0.02436 | 6.708e-09 | 0.002409 | 0.001434 |
| payoff_d1_w64x2 | payoff | 9353 | 7.6 | 0.03076 | 2.587e-08 | 2.247e-04 | 0.00143 |
| payoff_d3_w64x2 | payoff | 19481 | 7.9 | 0.01606 | 1.056e-09 | -0.002017 | 0.00144 |
| payoff_d4_w64x2 | payoff | 24545 | 7.9 | 0.0144 | 2.903e-07 | 0.003262 | 0.001441 |
| residual_d2_w4x1 | residual | 10017 | 9.1 | 0.7159 | 2.396e-09 | -5.022e-05 | 8.319e-05 |
| residual_d2_w16x2 | residual | 10337 | 9.2 | 0.6099 | 2.459e-10 | -8.246e-05 | 1.018e-04 |
| residual_d2_w64x2 | residual | 14417 | 9.4 | 0.5985 | 3.020e-10 | -1.652e-05 | 1.021e-04 |
| residual_d2_w256x2 | residual | 76817 | 10.9 | 0.5894 | 3.413e-10 | -1.794e-04 | 1.022e-04 |
| residual_d2_w1024x2 | residual | 1063697 | 17.5 | 0.5856 | 4.581e-10 | -1.262e-04 | 1.024e-04 |
| residual_d2_w2048x3 | residual | 8410897 | 75.2 | 0.5905 | 2.269e-11 | -1.322e-05 | 1.023e-04 |
| residual_d1_w64x2 | residual | 9353 | 9.0 | 0.8147 | 2.304e-09 | 8.927e-05 | 7.120e-05 |
| residual_d3_w64x2 | residual | 19481 | 9.3 | 0.4131 | 1.120e-10 | -1.157e-04 | 1.224e-04 |
| residual_d4_w64x2 | residual | 24545 | 9.2 | 0.3588 | 4.928e-07 | -1.052e-04 | 1.284e-04 |

### Network methods, selection seeds

| method | parameters | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d/residual_d4_w64x2 | 24545 | 369.3 | 2.039 | 1.13 | 18.1 | 131072 |
| antithetic/multi_fit1d/residual_d3_w64x2 | 19481 | 313.6 | 1.824 | 1.09 | 10.1 | 131072 |
| plain/multi_fit1d/residual_d3_w64x2 | 19481 | 230.6 | 1.371 | 1.42 | 10.1 | 65536 |
| antithetic/multi_fit1d/residual_d2_w64x2 | 14417 | 217.6 | 1.335 | 0.54 | 10.1 | 131072 |
| plain/multi_fit1d/residual_d4_w64x2 | 24545 | 223.4 | 1.255 | 1.61 | 18.1 | 65536 |
| antithetic/multi_fit1d/residual_d2_w16x2 | 10337 | 182.6 | 1.172 | -0.35 | 9.9 | 65536 |
| antithetic/multi_fit1d/residual_d2_w256x2 | 76817 | 187.6 | 0.9832 | -0.43 | 11.6 | 65536 |
| antithetic/multi_fit1d/residual_d1_w64x2 | 9353 | 138.1 | 0.9095 | 0.58 | 9.02 | 131072 |
| antithetic/multi_fit1d/residual_d2_w4x1 | 10017 | 140.6 | 0.8948 | -0.58 | 9.7 | 131072 |
| plain/multi_fit1d/residual_d2_w16x2 | 10337 | 115.1 | 0.7399 | 1.47 | 9.9 | 65536 |
| plain/multi_fit1d/residual_d2_w64x2 | 14417 | 112.1 | 0.7044 | 0.55 | 10.1 | 65536 |
| plain/multi_fit1d/residual_d2_w256x2 | 76817 | 118 | 0.62 | 0.78 | 11.6 | 65536 |
| plain/multi_fit1d/residual_d1_w64x2 | 9353 | 87.33 | 0.5829 | -0.26 | 9.02 | 65536 |
| plain/multi_fit1d/residual_d2_w4x1 | 10017 | 86.47 | 0.5518 | 0.54 | 9.71 | 131072 |
| antithetic/multi_fit1d/residual_d2_w1024x2 | 1063697 | 209.9 | 0.439 | -0.33 | 19.1 | 65536 |
| plain/none/payoff_d3_w64x2 | 19481 | 54.97 | 0.3332 | -0.49 | 8.77 | 65536 |
| plain/none/payoff_d4_w64x2 | 24545 | 56.29 | 0.322 | 0.87 | 16.8 | 65536 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d4_w64x2 | 24545 | 203 | 0.2422 | 1.12 | 18.2 | 262144 |
| plain/none/payoff_d1_w64x2 | 9353 | 34.84 | 0.2376 | 0.42 | 7.63 | 65536 |
| plain/none/payoff_d2_w64x2 | 14417 | 36.3 | 0.2351 | 0.77 | 8.51 | 65536 |
| plain/multi_fit1d/residual_d2_w1024x2 | 1063697 | 112.5 | 0.2345 | -0.83 | 19.1 | 65536 |
| plain/none/payoff_d2_w16x2 | 10337 | 33.07 | 0.2196 | 1.23 | 8.32 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d3_w64x2 | 19481 | 183 | 0.219 | -0.05 | 10.2 | 262144 |
| antithetic/none/payoff_d3_w64x2 | 19481 | 35.27 | 0.2133 | 0.19 | 8.76 | 65536 |
| antithetic/none/payoff_d4_w64x2 | 24545 | 36.47 | 0.2084 | -0.56 | 16.8 | 65536 |
| plain/none/payoff_d2_w256x2 | 76817 | 37.33 | 0.1995 | 1.79 | 9.83 | 65536 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w256x2 | 76817 | 170.7 | 0.1992 | 1.62 | 11.7 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w64x2 | 14417 | 164 | 0.1968 | 0.91 | 10.2 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w4x1 | 10017 | 158.2 | 0.1927 | 2.31 | 9.8 | 262144 |
| plain/none/payoff_d2_w4x1 | 10017 | 28.69 | 0.1922 | -0.28 | 9.27 | 65536 |
| antithetic/none/payoff_d2_w64x2 | 14417 | 29.47 | 0.1899 | -2.29 | 8.51 | 65536 |
| antithetic/none/payoff_d2_w4x1 | 10017 | 26.86 | 0.1796 | -0.88 | 8.77 | 131072 |
| antithetic/none/payoff_d2_w16x2 | 10337 | 25.03 | 0.1662 | 0.23 | 8.32 | 65536 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w16x2 | 10337 | 132.9 | 0.1616 | -0.80 | 10 | 262144 |
| antithetic/none/payoff_d1_w64x2 | 9353 | 22.14 | 0.1509 | -0.28 | 7.62 | 65536 |
| antithetic/none/payoff_d2_w256x2 | 76817 | 26.04 | 0.1411 | 0.61 | 9.83 | 65536 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w1024x2 | 1063697 | 156.4 | 0.1355 | 1.27 | 19.2 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d1_w64x2 | 9353 | 100.2 | 0.121 | 0.42 | 9.11 | 262144 |
| antithetic/multi_fit1d/residual_d2_w2048x3 | 8410897 | 180.7 | 0.07898 | -1.06 | 86.9 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d4_w64x2 | 24545 | 62.79 | 0.07609 | 1.39 | 16.9 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w16x2 | 10337 | 61.1 | 0.07512 | 1.03 | 8.42 | 262144 |
| plain/none/payoff_d2_w1024x2 | 1063697 | 35.06 | 0.07447 | 0.46 | 18.1 | 32768 |
| antithetic/none/payoff_d2_w1024x2 | 1063697 | 30.36 | 0.06344 | -1.29 | 18.1 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d3_w64x2 | 19481 | 51.97 | 0.06303 | 0.69 | 8.87 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w256x2 | 76817 | 51.72 | 0.06057 | -0.78 | 9.94 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w2048x3 | 8410897 | 171 | 0.05469 | 0.91 | 87 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w4x1 | 10017 | 43.9 | 0.0541 | 0.41 | 8.87 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w64x2 | 14417 | 44.05 | 0.05338 | 0.19 | 8.62 | 262144 |
| plain/multi_fit1d/residual_d2_w2048x3 | 8410897 | 117.1 | 0.05131 | 1.06 | 86.9 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d1_w64x2 | 9353 | 35.24 | 0.04301 | 0.85 | 7.72 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w1024x2 | 1063697 | 46.2 | 0.04016 | -0.24 | 18.2 | 262144 |
| plain/none/payoff_d2_w2048x3 | 8410897 | 36.83 | 0.01609 | 0.87 | 86.8 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w2048x3 | 8410897 | 47.31 | 0.01508 | 0.99 | 86.8 | 131072 |
| antithetic/none/payoff_d2_w2048x3 | 8410897 | 26.57 | 0.01158 | 2.63 | 86.8 | 32768 |

### Final comparison, final seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.48143 | 7.099e-07 | 0.01341 | 1.050e+08 | 0.473 |
| network | antithetic/multi_fit1d/residual_d4_w64x2 | 5.48140 | 2.887e-07 | 0.0174 | 1.991e+08 | 18.2 |

- efficiency ratio network / classical: 1.895, 95% interval [1.684, 2.128], network wins: True
- with setup time at standard error 0.01: 0.02605, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 5.023e-05, classical 9.521e-05
- pricings before the network's setup pays back: 393336

### Rerun comparison, rerun seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.48143 | 6.646e-07 | 0.0133 | 1.131e+08 | 0.472 |
| network | antithetic/multi_fit1d/residual_d4_w64x2 | 5.48144 | 3.142e-07 | 0.01742 | 1.827e+08 | 18.2 |

- efficiency ratio network / classical: 1.615, 95% interval [1.421, 1.832], network wins: True
- with setup time at standard error 0.01: 0.02585, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 5.474e-05, classical 8.838e-05
- pricings before the network's setup pays back: 528281

## One network for many parameters, case B, final seeds

Architecture {'directions': 4, 'width': 64, 'depth': 2}, sampler {'sampler': 'antithetic'}, classical controls multi_fit1d. Shared network trained once in 16.5 s.

| strike | vol | correlation | shared / classical | own / classical | own train s |
| --- | --- | --- | --- | --- | --- |
| 100.0 | 0.2 | 0.75 | 0.5282 | 0.6456 | 7.8 |
| 90.0 | 0.15 | 0.5 | 0.6606 | 0.7842 | 7.8 |
| 110.0 | 0.3 | 0.9 | 1.062 | 1.044 | 7.8 |
| 92.0 | 0.28 | 0.6 | 0.6662 | 0.629 | 7.8 |
| 108.0 | 0.17 | 0.85 | 1.135 | 1.325 | 7.9 |

