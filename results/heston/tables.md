# Heston basket study: tables

Written by `run.py report` from the files in `raw/`.

## Case A

Reference price 5.679139, standard error 3.27e-06 (268435456 paths of antithetic with multi_fit1d).

### Classical methods, selection seeds

| method | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d | 1.654e+04 | 1 | -1.30 | 0.00565 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d | 5.311e+04 | 0.3273 | 0.21 | 0.104 | 131072 |
| rqmc_lead/lead64/m65536/multi_fit1d | 1.287e+04 | 0.3075 | 0.60 | 0.0336 | 65536 |
| rqmc_lead/lead16/m262144/multi_fit1d | 4.183e+04 | 0.271 | 0.53 | 0.0323 | 131072 |
| plain/multi_fit1d | 4.478e+03 | 0.2709 | -1.45 | 0.00556 | 131072 |
| rqmc_lead/lead256/m262144/multi_fit1d | 6.188e+04 | 0.2566 | -0.13 | 0.373 | 32768 |
| rqmc_full/m262144/geo | 9.683e+04 | 0.2496 | 0.11 | 6.19 | 32768 |
| rqmc_full/m262144/multi_fit1d | 9.512e+04 | 0.2406 | 1.41 | 6.14 | 131072 |
| rqmc_lead/lead16/m65536/multi_fit1d | 9.009e+03 | 0.2274 | 2.15 | 0.0101 | 65536 |
| rqmc_full/m262144/multi | 8.586e+04 | 0.2203 | -0.75 | 6.18 | 32768 |
| rqmc_lead/lead256/m65536/multi_fit1d | 1.232e+04 | 0.2086 | 1.39 | 0.11 | 32768 |
| rqmc_full/m65536/geo | 1.678e+04 | 0.1725 | 1.40 | 1.66 | 32768 |
| rqmc_full/m65536/multi_fit1d | 1.589e+04 | 0.1591 | -0.35 | 1.66 | 65536 |
| rqmc_full/m262144/fit1d | 6.219e+04 | 0.1573 | 0.63 | 6.2 | 262144 |
| rqmc_lead/lead64/m65536/geo | 6.395e+03 | 0.157 | -0.10 | 0.0318 | 32768 |
| rqmc_lead/lead256/m65536/geo | 9.122e+03 | 0.1556 | -0.98 | 0.108 | 32768 |
| rqmc_lead/lead64/m262144/geo | 2.426e+04 | 0.154 | 0.42 | 0.103 | 131072 |
| rqmc_lead/lead64/m262144/multi | 2.381e+04 | 0.1496 | -0.63 | 0.102 | 131072 |
| rqmc_lead/lead256/m262144/geo | 3.450e+04 | 0.1469 | 0.29 | 0.367 | 32768 |
| rqmc_lead/lead256/m65536/fit1d | 8.554e+03 | 0.1455 | -0.58 | 0.109 | 32768 |
| rqmc_lead/lead64/m65536/fit1d | 5.827e+03 | 0.14 | -0.56 | 0.033 | 65536 |
| rqmc_lead/lead64/m65536/multi | 5.764e+03 | 0.1399 | -1.33 | 0.0322 | 32768 |
| rqmc_lead/lead256/m262144/none | 3.202e+04 | 0.1367 | 0.90 | 0.37 | 32768 |
| rqmc_full/m65536/fit1d | 1.328e+04 | 0.1334 | 0.54 | 1.64 | 65536 |
| rqmc_lead/lead256/m262144/multi | 3.078e+04 | 0.1304 | -0.62 | 0.361 | 32768 |
| rqmc_full/m65536/multi | 1.223e+04 | 0.1252 | -0.34 | 1.65 | 32768 |
| rqmc_lead/lead64/m262144/fit1d | 1.977e+04 | 0.1222 | -1.68 | 0.104 | 131072 |
| rqmc_lead/lead256/m262144/fit1d | 2.820e+04 | 0.1175 | 0.18 | 0.371 | 32768 |
| rqmc_lead/lead16/m65536/multi | 4.476e+03 | 0.1163 | -0.01 | 0.00878 | 65536 |
| rqmc_lead/lead256/m65536/none | 6.488e+03 | 0.1106 | 0.50 | 0.106 | 32768 |
| rqmc_lead/lead256/m65536/multi | 6.436e+03 | 0.1094 | -0.39 | 0.107 | 32768 |
| plain/multi | 1.493e+03 | 0.106 | 0.11 | 0.00491 | 262144 |
| rqmc_lead/lead16/m262144/multi | 1.528e+04 | 0.1015 | -0.66 | 0.0317 | 262144 |
| rqmc_lead/lead16/m65536/fit1d | 3.893e+03 | 0.0988 | -2.10 | 0.00979 | 65536 |
| rqmc_lead/lead16/m262144/geo | 1.429e+04 | 0.09585 | -0.54 | 0.0311 | 262144 |
| rqmc_full/m262144/none | 3.299e+04 | 0.08523 | -0.84 | 6.17 | 32768 |
| plain/fit1d | 1.359e+03 | 0.08456 | 0.08 | 0.00544 | 262144 |
| rqmc_lead/lead16/m262144/fit1d | 1.272e+04 | 0.08287 | -0.02 | 0.0322 | 131072 |
| rqmc_lead/lead16/m65536/geo | 3.037e+03 | 0.0799 | 0.66 | 0.0102 | 65536 |
| antithetic/geo | 1.050e+03 | 0.07704 | -0.52 | 0.00472 | 262144 |
| antithetic/multi | 1.051e+03 | 0.0741 | 0.54 | 0.00488 | 262144 |
| plain/geo | 944.5 | 0.06968 | -0.07 | 0.0114 | 262144 |
| antithetic/fit1d | 1.105e+03 | 0.06872 | 1.60 | 0.00538 | 262144 |
| rqmc_full/m65536/none | 4.321e+03 | 0.04451 | 0.32 | 1.66 | 32768 |
| rqmc_lead/lead64/m262144/none | 975.7 | 0.006204 | -0.08 | 0.0992 | 131072 |
| rqmc_lead/lead64/m65536/none | 206.2 | 0.005085 | -0.80 | 0.0284 | 32768 |
| rqmc_lead/lead16/m262144/none | 272.7 | 0.001835 | -1.38 | 0.0252 | 262144 |
| rqmc_lead/lead16/m65536/none | 69.04 | 0.001821 | -0.67 | 0.0105 | 65536 |
| antithetic/none | 2.154 | 1.585e-04 | -1.08 | 1.078e-04 | 262144 |
| plain/none | 1 | 7.505e-05 | 0.47 | 1.272e-04 | 262144 |

### Trained networks

| network | target | parameters | train s | final loss / variance | quadrature change | quadrature - brute force | brute force se |
| --- | --- | --- | --- | --- | --- | --- | --- |
| payoff_d2_w4x1 | payoff | 4017 | 4.0 | 0.002852 | 7.556e-09 | -0.001164 | 0.001857 |
| payoff_d2_w16x2 | payoff | 4337 | 4.2 | 6.240e-04 | 1.057e-08 | -5.522e-04 | 0.001859 |
| payoff_d2_w64x2 | payoff | 8417 | 4.3 | 4.752e-04 | 1.941e-10 | -7.872e-04 | 0.001859 |
| payoff_d2_w256x2 | payoff | 70817 | 4.3 | 4.487e-04 | 2.755e-09 | -9.445e-04 | 0.001859 |
| payoff_d2_w1024x2 | payoff | 1057697 | 11.4 | 4.216e-04 | 4.430e-08 | 0.001902 | 0.001858 |
| payoff_d2_w2048x3 | payoff | 8404897 | 69.3 | 4.104e-04 | 2.214e-09 | 0.002001 | 0.001858 |
| payoff_d1_w64x2 | payoff | 6353 | 4.2 | 4.127e-04 | 1.935e-08 | -0.001059 | 0.001859 |
| payoff_d3_w64x2 | payoff | 10481 | 3.9 | 4.752e-04 | 7.790e-11 | 0.003743 | 0.001858 |
| payoff_d4_w64x2 | payoff | 12545 | 3.9 | 4.671e-04 | 8.243e-07 | 0.004264 | 0.001858 |
| residual_d2_w4x1 | residual | 4017 | 6.0 | 0.5378 | 7.432e-10 | -2.284e-05 | 1.575e-05 |
| residual_d2_w16x2 | residual | 4337 | 6.4 | 0.411 | 5.940e-10 | -2.847e-06 | 1.960e-05 |
| residual_d2_w64x2 | residual | 8417 | 6.4 | 0.3786 | 3.053e-10 | -1.154e-05 | 1.976e-05 |
| residual_d2_w256x2 | residual | 70817 | 6.3 | 0.4837 | 2.378e-10 | 3.628e-05 | 1.983e-05 |
| residual_d2_w1024x2 | residual | 1057697 | 12.4 | 0.3242 | 6.261e-10 | 3.021e-05 | 1.993e-05 |
| residual_d2_w2048x3 | residual | 8404897 | 69.7 | 0.2936 | 1.124e-10 | -1.570e-05 | 2.075e-05 |
| residual_d1_w64x2 | residual | 6353 | 6.3 | 0.6396 | 1.402e-10 | 1.044e-05 | 1.500e-05 |
| residual_d3_w64x2 | residual | 10481 | 6.3 | 0.2904 | 6.925e-09 | 1.216e-05 | 2.069e-05 |
| residual_d4_w64x2 | residual | 12545 | 6.6 | 0.2913 | 1.662e-06 | -2.397e-05 | 2.081e-05 |

### Network methods, selection seeds

| method | parameters | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d/residual_d3_w64x2 | 10481 | 3.887e+04 | 1.387 | 0.00 | 7.15 | 131072 |
| antithetic/multi_fit1d/residual_d2_w16x2 | 4337 | 2.843e+04 | 1.302 | -0.09 | 7.02 | 131072 |
| antithetic/multi_fit1d/residual_d2_w64x2 | 8417 | 3.029e+04 | 1.156 | -0.75 | 6.98 | 131072 |
| antithetic/multi_fit1d/residual_d4_w64x2 | 12545 | 3.203e+04 | 1.076 | -0.50 | 15.5 | 131072 |
| antithetic/multi_fit1d/residual_d2_w4x1 | 4017 | 2.167e+04 | 1.033 | -0.70 | 6.52 | 131072 |
| antithetic/multi_fit1d/residual_d1_w64x2 | 6353 | 2.001e+04 | 0.889 | -0.52 | 6.29 | 131072 |
| antithetic/multi_fit1d/residual_d2_w256x2 | 70817 | 3.296e+04 | 0.786 | 0.67 | 6.97 | 131072 |
| plain/multi_fit1d/residual_d2_w16x2 | 4337 | 1.288e+04 | 0.5913 | 0.81 | 7.02 | 131072 |
| plain/multi_fit1d/residual_d4_w64x2 | 12545 | 1.732e+04 | 0.5811 | -0.79 | 15.5 | 131072 |
| plain/multi_fit1d/residual_d3_w64x2 | 10481 | 1.600e+04 | 0.5711 | 0.53 | 7.15 | 131072 |
| plain/multi_fit1d/residual_d2_w64x2 | 8417 | 1.447e+04 | 0.5519 | 0.88 | 6.98 | 131072 |
| plain/multi_fit1d/residual_d1_w64x2 | 6353 | 1.056e+04 | 0.4691 | 0.65 | 6.3 | 131072 |
| plain/multi_fit1d/residual_d2_w4x1 | 4017 | 9.793e+03 | 0.4667 | -1.74 | 6.52 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w64x2 | 8417 | 7.282e+04 | 0.4289 | 0.31 | 7.08 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w256x2 | 70817 | 7.645e+04 | 0.4158 | -0.45 | 7.07 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d4_w64x2 | 12545 | 6.592e+04 | 0.3853 | 1.13 | 15.6 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d1_w64x2 | 6353 | 6.243e+04 | 0.3735 | 0.03 | 6.39 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d3_w64x2 | 10481 | 6.268e+04 | 0.3679 | 0.04 | 7.25 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w4x1 | 4017 | 5.554e+04 | 0.3382 | 0.30 | 6.62 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w16x2 | 4337 | 5.558e+04 | 0.3365 | -0.93 | 7.12 | 131072 |
| plain/multi_fit1d/residual_d2_w256x2 | 70817 | 1.192e+04 | 0.2926 | 0.59 | 6.97 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w1024x2 | 1057697 | 6.814e+04 | 0.2076 | -0.25 | 14.1 | 65536 |
| antithetic/multi_fit1d/residual_d2_w1024x2 | 1057697 | 3.724e+04 | 0.2061 | -2.31 | 14 | 65536 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w256x2 | 70817 | 3.355e+04 | 0.1911 | 0.28 | 5.03 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d1_w64x2 | 6353 | 3.100e+04 | 0.191 | -1.46 | 4.32 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w64x2 | 8417 | 2.466e+04 | 0.1499 | -0.58 | 4.99 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d4_w64x2 | 12545 | 2.201e+04 | 0.1332 | -0.23 | 12.9 | 131072 |
| antithetic/none/payoff_d1_w64x2 | 6353 | 2.387e+03 | 0.1248 | -0.44 | 4.22 | 131072 |
| plain/none/payoff_d1_w64x2 | 6353 | 2.351e+03 | 0.1231 | -0.68 | 5.24 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w1024x2 | 1057697 | 3.643e+04 | 0.1134 | -0.82 | 13.1 | 32768 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w2048x3 | 8404897 | 1.287e+05 | 0.1056 | 0.81 | 81.4 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d3_w64x2 | 10481 | 1.739e+04 | 0.1055 | 0.28 | 4.84 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w16x2 | 4337 | 1.677e+04 | 0.1046 | 0.46 | 4.96 | 131072 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w4x1 | 4017 | 1.599e+04 | 0.1005 | -0.86 | 4.64 | 131072 |
| plain/none/payoff_d2_w64x2 | 8417 | 2.149e+03 | 0.09962 | 0.10 | 4.9 | 131072 |
| plain/none/payoff_d3_w64x2 | 10481 | 2.112e+03 | 0.09062 | 1.69 | 5.96 | 131072 |
| antithetic/none/payoff_d2_w64x2 | 8417 | 1.800e+03 | 0.08343 | -2.09 | 4.9 | 131072 |
| plain/none/payoff_d2_w16x2 | 4337 | 1.500e+03 | 0.08127 | -0.99 | 4.87 | 262144 |
| plain/multi_fit1d/residual_d2_w1024x2 | 1057697 | 1.448e+04 | 0.08003 | -0.38 | 14 | 32768 |
| antithetic/none/payoff_d4_w64x2 | 12545 | 1.816e+03 | 0.07257 | 0.40 | 12.8 | 131072 |
| antithetic/none/payoff_d3_w64x2 | 10481 | 1.649e+03 | 0.07036 | -1.50 | 4.74 | 131072 |
| plain/none/payoff_d4_w64x2 | 12545 | 1.742e+03 | 0.06945 | 0.18 | 14.1 | 131072 |
| antithetic/none/payoff_d2_w16x2 | 4337 | 1.237e+03 | 0.06663 | -0.14 | 4.87 | 262144 |
| plain/none/payoff_d2_w256x2 | 70817 | 1.958e+03 | 0.06039 | 0.24 | 4.94 | 32768 |
| antithetic/none/payoff_d2_w256x2 | 70817 | 1.944e+03 | 0.05203 | -0.31 | 4.94 | 262144 |
| antithetic/multi_fit1d/residual_d2_w2048x3 | 8404897 | 5.345e+04 | 0.0497 | -0.70 | 81.4 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w2048x3 | 8404897 | 4.304e+04 | 0.03537 | -1.86 | 81 | 32768 |
| antithetic/none/payoff_d2_w4x1 | 4017 | 520 | 0.02928 | 0.83 | 4.54 | 262144 |
| plain/multi_fit1d/residual_d2_w2048x3 | 8404897 | 2.119e+04 | 0.01966 | 1.09 | 81.3 | 32768 |
| plain/none/payoff_d2_w4x1 | 4017 | 260.9 | 0.0147 | -0.01 | 5.72 | 262144 |
| plain/none/payoff_d2_w1024x2 | 1057697 | 2.414e+03 | 0.01384 | -0.44 | 13 | 32768 |
| antithetic/none/payoff_d2_w1024x2 | 1057697 | 1.881e+03 | 0.01071 | 0.33 | 13 | 65536 |
| antithetic/none/payoff_d2_w2048x3 | 8404897 | 2.217e+03 | 0.002089 | 0.23 | 80.9 | 32768 |
| plain/none/payoff_d2_w2048x3 | 8404897 | 2.017e+03 | 0.001907 | 1.76 | 80.9 | 32768 |

### Reproduction of the paper's Table 5, Asian column

| method | variance ratio vs plain | cost | speed-up |
| --- | --- | --- | --- |
| paper, method 2, Table 5 | 502.49 | 1.27 | 395.66 |
| ours, method 2, best payoff network: plain/none/payoff_d1_w64x2 | 2.351e+03 | 973.9 | 2.414 |
| ours, best classical: antithetic/multi_fit1d | 1.654e+04 | 2.289 | 7.227e+03 |
| ours, best network: antithetic/multi_fit1d/residual_d3_w64x2 | 3.887e+04 | 1.328e+03 | 29.28 |

Cost is (setup + pricing time) / plain pricing time, both at the 538194 paths plain Monte Carlo needs for a standard error of 0.01.

### Final comparison, final seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.67914 | 1.186e-08 | 0.003448 | 2.446e+10 | 0.00546 |
| network | antithetic/multi_fit1d/residual_d3_w64x2 | 5.67914 | 5.954e-09 | 0.005537 | 3.033e+10 | 7.15 |

- efficiency ratio network / classical: 1.24, 95% interval [1.089, 1.411], network wins: True
- with setup time at standard error 0.01: 0.0007642, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 3.297e-07, classical 4.089e-07
- pricings before the network's setup pays back: 90124852

### Rerun comparison, rerun seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.67915 | 1.135e-08 | 0.003432 | 2.569e+10 | 0.00608 |
| network | antithetic/multi_fit1d/residual_d3_w64x2 | 5.67914 | 5.475e-09 | 0.005637 | 3.240e+10 | 7.54 |

- efficiency ratio network / classical: 1.262, 95% interval [1.114, 1.425], network wins: True
- with setup time at standard error 0.01: 0.0008059, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 3.086e-07, classical 3.893e-07
- pricings before the network's setup pays back: 93304858

## Case B

Reference price 5.481427, standard error 2.66e-05 (268435456 paths of antithetic with multi_fit1d).

### Classical methods, selection seeds

| method | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d | 218.3 | 1 | 0.70 | 0.0119 | 131072 |
| antithetic/multi | 98.16 | 0.4672 | 0.11 | 0.011 | 262144 |
| plain/multi_fit1d | 99.59 | 0.4554 | 1.59 | 0.0118 | 131072 |
| plain/multi | 67.2 | 0.3198 | -0.96 | 0.0111 | 262144 |
| rqmc_full/m262144/multi_fit1d | 872.7 | 0.156 | -0.83 | 15.6 | 65536 |
| rqmc_full/m65536/multi | 211.9 | 0.1522 | -1.26 | 4.15 | 65536 |
| rqmc_full/m262144/multi | 813 | 0.146 | 0.36 | 15.7 | 65536 |
| plain/fit1d | 28.43 | 0.1313 | 0.04 | 0.0119 | 131072 |
| rqmc_full/m65536/multi_fit1d | 170.7 | 0.1221 | -0.38 | 4.14 | 65536 |
| antithetic/fit1d | 23.34 | 0.1081 | 0.14 | 0.012 | 131072 |
| rqmc_full/m262144/geo | 559.4 | 0.1007 | -0.54 | 15.7 | 65536 |
| rqmc_full/m65536/none | 108.7 | 0.07822 | 1.73 | 4.14 | 65536 |
| rqmc_full/m65536/geo | 104.7 | 0.07537 | -0.37 | 4.15 | 65536 |
| rqmc_full/m262144/none | 333.8 | 0.06009 | -1.32 | 15.8 | 65536 |
| rqmc_lead/lead16/m262144/multi_fit1d | 121.9 | 0.05619 | -1.76 | 0.0271 | 262144 |
| rqmc_full/m65536/fit1d | 78.03 | 0.05581 | -1.80 | 4.16 | 65536 |
| antithetic/geo | 11.41 | 0.05539 | 1.83 | 0.0111 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d | 119.2 | 0.05293 | 0.41 | 0.117 | 262144 |
| rqmc_lead/lead16/m262144/multi | 110.8 | 0.05165 | 1.80 | 0.0259 | 262144 |
| plain/geo | 10.23 | 0.04972 | 0.69 | 0.0108 | 131072 |
| rqmc_lead/lead64/m262144/multi | 103.5 | 0.04646 | 1.28 | 0.114 | 262144 |
| rqmc_lead/lead16/m65536/multi_fit1d | 26.12 | 0.04112 | -0.28 | 0.02 | 65536 |
| rqmc_full/m262144/fit1d | 220.4 | 0.03943 | 0.23 | 15.7 | 65536 |
| rqmc_lead/lead64/m65536/multi_fit1d | 25.65 | 0.03873 | -0.48 | 0.0301 | 65536 |
| rqmc_lead/lead16/m65536/multi | 23.74 | 0.03778 | 0.21 | 0.0189 | 65536 |
| rqmc_lead/lead256/m262144/multi | 114.3 | 0.03672 | -2.34 | 0.379 | 262144 |
| rqmc_lead/lead64/m65536/multi | 24.04 | 0.03639 | -1.20 | 0.029 | 32768 |
| rqmc_lead/lead256/m65536/multi_fit1d | 29.16 | 0.03382 | -0.18 | 0.118 | 32768 |
| rqmc_lead/lead256/m262144/multi_fit1d | 102.1 | 0.03244 | 1.01 | 0.382 | 262144 |
| rqmc_lead/lead256/m65536/multi | 21.49 | 0.02537 | 0.42 | 0.118 | 32768 |
| rqmc_lead/lead16/m262144/fit1d | 46.93 | 0.0217 | 1.63 | 0.0268 | 262144 |
| antithetic/none | 4.201 | 0.02047 | -1.76 | 1.373e-04 | 262144 |
| rqmc_lead/lead64/m262144/geo | 42.48 | 0.01917 | 0.07 | 0.115 | 262144 |
| rqmc_lead/lead64/m262144/none | 39.36 | 0.01776 | 0.68 | 0.0937 | 262144 |
| rqmc_lead/lead64/m65536/geo | 11.57 | 0.0177 | 1.52 | 0.0287 | 65536 |
| rqmc_lead/lead64/m262144/fit1d | 39 | 0.01737 | 1.29 | 0.116 | 262144 |
| rqmc_lead/lead16/m262144/geo | 36.04 | 0.01687 | -0.67 | 0.0259 | 262144 |
| rqmc_lead/lead64/m65536/fit1d | 10.17 | 0.0154 | 1.29 | 0.0297 | 65536 |
| rqmc_lead/lead16/m262144/none | 32.56 | 0.01525 | 0.76 | 0.0244 | 262144 |
| rqmc_lead/lead16/m65536/fit1d | 9.654 | 0.01522 | 0.45 | 0.0196 | 65536 |
| rqmc_lead/lead16/m65536/geo | 9.309 | 0.01485 | -0.33 | 0.0189 | 65536 |
| rqmc_lead/lead256/m262144/none | 43.88 | 0.01413 | 1.45 | 0.374 | 262144 |
| rqmc_lead/lead16/m65536/none | 8.492 | 0.01358 | -0.58 | 0.013 | 65536 |
| rqmc_lead/lead64/m65536/none | 7.913 | 0.01204 | -1.52 | 0.0225 | 32768 |
| rqmc_lead/lead256/m262144/geo | 36.81 | 0.01185 | 0.57 | 0.379 | 262144 |
| rqmc_lead/lead256/m65536/fit1d | 10.1 | 0.01177 | 1.50 | 0.119 | 32768 |
| rqmc_lead/lead256/m65536/geo | 9.894 | 0.01168 | -2.50 | 0.117 | 32768 |
| rqmc_lead/lead256/m65536/none | 9.652 | 0.01139 | -0.31 | 0.114 | 32768 |
| rqmc_lead/lead256/m262144/fit1d | 34.66 | 0.01108 | 0.23 | 0.38 | 262144 |
| plain/none | 1 | 0.004873 | 0.48 | 1.536e-04 | 131072 |

### Trained networks

| network | target | parameters | train s | final loss / variance | quadrature change | quadrature - brute force | brute force se |
| --- | --- | --- | --- | --- | --- | --- | --- |
| payoff_d2_w4x1 | payoff | 10017 | 7.3 | 0.02464 | 1.000e-09 | 5.311e-04 | 0.001432 |
| payoff_d2_w16x2 | payoff | 10337 | 7.5 | 0.02302 | 8.737e-09 | 4.220e-04 | 0.001435 |
| payoff_d2_w64x2 | payoff | 14417 | 7.6 | 0.02266 | 4.835e-10 | -3.011e-04 | 0.001436 |
| payoff_d2_w256x2 | payoff | 76817 | 8.9 | 0.02254 | 2.096e-08 | 0.002066 | 0.001435 |
| payoff_d2_w1024x2 | payoff | 1063697 | 16.2 | 0.02205 | 3.703e-08 | 9.291e-04 | 0.001436 |
| payoff_d2_w2048x3 | payoff | 8410897 | 75.0 | 0.02436 | 5.666e-10 | 0.00241 | 0.001434 |
| payoff_d1_w64x2 | payoff | 9353 | 7.4 | 0.03076 | 8.455e-09 | 2.248e-04 | 0.00143 |
| payoff_d3_w64x2 | payoff | 19481 | 7.7 | 0.01606 | 1.519e-09 | -0.002017 | 0.00144 |
| payoff_d4_w64x2 | payoff | 24545 | 7.7 | 0.0144 | 2.915e-07 | 0.003262 | 0.001441 |
| residual_d2_w4x1 | residual | 10017 | 8.9 | 0.716 | 4.151e-09 | -5.002e-05 | 8.320e-05 |
| residual_d2_w16x2 | residual | 10337 | 9.0 | 0.6077 | 3.256e-10 | -8.228e-05 | 1.021e-04 |
| residual_d2_w64x2 | residual | 14417 | 9.2 | 0.5982 | 2.374e-12 | -1.458e-05 | 1.021e-04 |
| residual_d2_w256x2 | residual | 76817 | 10.6 | 0.5896 | 3.864e-10 | -2.092e-04 | 1.020e-04 |
| residual_d2_w1024x2 | residual | 1063697 | 17.0 | 0.5869 | 1.272e-09 | -1.263e-04 | 1.024e-04 |
| residual_d2_w2048x3 | residual | 8410897 | 75.3 | 0.5893 | 3.986e-10 | -2.568e-05 | 1.024e-04 |
| residual_d1_w64x2 | residual | 9353 | 9.0 | 0.8146 | 4.145e-09 | 8.909e-05 | 7.122e-05 |
| residual_d3_w64x2 | residual | 19481 | 9.3 | 0.4125 | 9.809e-11 | -1.177e-04 | 1.225e-04 |
| residual_d4_w64x2 | residual | 24545 | 9.3 | 0.358 | 1.125e-06 | -1.004e-04 | 1.285e-04 |

### Network methods, selection seeds

| method | parameters | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |
| --- | --- | --- | --- | --- | --- | --- |
| antithetic/multi_fit1d/residual_d4_w64x2 | 24545 | 400.8 | 1.161 | -0.17 | 18.1 | 131072 |
| antithetic/multi_fit1d/residual_d3_w64x2 | 19481 | 337.4 | 1.052 | 0.67 | 10.1 | 131072 |
| antithetic/multi_fit1d/residual_d2_w16x2 | 10337 | 261.8 | 0.9352 | 1.59 | 9.69 | 131072 |
| antithetic/multi_fit1d/residual_d2_w4x1 | 10017 | 201.7 | 0.7284 | -0.56 | 9.5 | 131072 |
| plain/multi_fit1d/residual_d4_w64x2 | 24545 | 239.9 | 0.6771 | -1.57 | 18.1 | 262144 |
| antithetic/multi_fit1d/residual_d2_w64x2 | 14417 | 195.3 | 0.6572 | -0.17 | 9.87 | 131072 |
| antithetic/multi_fit1d/residual_d1_w64x2 | 9353 | 165.3 | 0.6317 | -0.65 | 9.07 | 131072 |
| antithetic/multi_fit1d/residual_d2_w256x2 | 76817 | 214.8 | 0.5586 | -1.01 | 11.2 | 131072 |
| plain/multi_fit1d/residual_d3_w64x2 | 19481 | 178.5 | 0.5568 | 0.38 | 10.1 | 131072 |
| plain/multi_fit1d/residual_d2_w16x2 | 10337 | 139.1 | 0.4987 | 1.49 | 9.69 | 131072 |
| plain/multi_fit1d/residual_d2_w64x2 | 14417 | 140 | 0.4718 | -0.82 | 9.87 | 131072 |
| plain/multi_fit1d/residual_d2_w4x1 | 10017 | 127.1 | 0.4593 | -1.91 | 9.49 | 131072 |
| plain/multi_fit1d/residual_d2_w256x2 | 76817 | 158 | 0.4121 | -1.30 | 11.2 | 131072 |
| plain/multi_fit1d/residual_d1_w64x2 | 9353 | 95.28 | 0.3627 | 0.85 | 9.08 | 131072 |
| antithetic/multi_fit1d/residual_d2_w1024x2 | 1063697 | 239.8 | 0.2059 | 0.49 | 18.7 | 65536 |
| plain/none/payoff_d4_w64x2 | 24545 | 66.53 | 0.2034 | 0.02 | 16.6 | 131072 |
| plain/none/payoff_d3_w64x2 | 19481 | 60.56 | 0.2011 | -0.81 | 8.51 | 131072 |
| antithetic/none/payoff_d4_w64x2 | 24545 | 56.3 | 0.172 | 0.28 | 16.6 | 131072 |
| plain/none/payoff_d2_w16x2 | 10337 | 43.36 | 0.1679 | 1.37 | 8.09 | 262144 |
| plain/none/payoff_d2_w64x2 | 14417 | 43.51 | 0.1596 | 1.50 | 8.29 | 131072 |
| plain/none/payoff_d2_w4x1 | 10017 | 34.2 | 0.1344 | 1.13 | 7.91 | 262144 |
| antithetic/none/payoff_d3_w64x2 | 19481 | 39.98 | 0.1329 | -0.63 | 8.51 | 131072 |
| antithetic/none/payoff_d2_w16x2 | 10337 | 33.88 | 0.1316 | 0.67 | 8.1 | 131072 |
| plain/none/payoff_d2_w256x2 | 76817 | 44.68 | 0.1257 | -0.66 | 9.57 | 131072 |
| antithetic/none/payoff_d2_w4x1 | 10017 | 31.62 | 0.124 | 0.34 | 7.91 | 262144 |
| antithetic/none/payoff_d2_w64x2 | 14417 | 33.79 | 0.1237 | 1.91 | 8.29 | 131072 |
| plain/none/payoff_d1_w64x2 | 9353 | 30.03 | 0.1189 | -0.62 | 7.4 | 262144 |
| plain/multi_fit1d/residual_d2_w1024x2 | 1063697 | 125.5 | 0.1081 | 0.13 | 18.7 | 65536 |
| antithetic/none/payoff_d1_w64x2 | 9353 | 26.22 | 0.1062 | -2.13 | 7.39 | 131072 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d4_w64x2 | 24545 | 239.8 | 0.1038 | 0.53 | 18.2 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d3_w64x2 | 19481 | 215.5 | 0.09364 | -0.62 | 10.2 | 262144 |
| antithetic/none/payoff_d2_w256x2 | 76817 | 31.77 | 0.0877 | 2.77 | 9.57 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w256x2 | 76817 | 201.3 | 0.08463 | 1.08 | 11.3 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w64x2 | 14417 | 192.8 | 0.08382 | 0.40 | 9.97 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w4x1 | 10017 | 185.9 | 0.08219 | 1.79 | 9.6 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w16x2 | 10337 | 156.7 | 0.06915 | -1.26 | 9.79 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w1024x2 | 1063697 | 183.5 | 0.05755 | 0.75 | 18.8 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d1_w64x2 | 9353 | 118.1 | 0.05178 | 0.03 | 9.17 | 262144 |
| plain/none/payoff_d2_w1024x2 | 1063697 | 48.3 | 0.04265 | 2.25 | 17.8 | 65536 |
| antithetic/multi_fit1d/residual_d2_w2048x3 | 8410897 | 231.7 | 0.03792 | -0.30 | 87 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d4_w64x2 | 24545 | 73.87 | 0.03267 | 0.99 | 16.7 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w16x2 | 10337 | 71.88 | 0.03228 | 0.63 | 8.2 | 262144 |
| antithetic/none/payoff_d2_w1024x2 | 1063697 | 32.31 | 0.02853 | -1.49 | 17.8 | 65536 |
| plain/multi_fit1d/residual_d2_w2048x3 | 8410897 | 170.6 | 0.0275 | -0.82 | 87 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d3_w64x2 | 19481 | 61.15 | 0.02708 | 0.32 | 8.61 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w256x2 | 76817 | 60.86 | 0.02629 | -1.15 | 9.68 | 262144 |
| rqmc_lead/lead64/m262144/multi_fit1d/residual_d2_w2048x3 | 8410897 | 204.5 | 0.02532 | -0.19 | 87.1 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w4x1 | 10017 | 51.65 | 0.02322 | 0.07 | 8 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w64x2 | 14417 | 51.83 | 0.02294 | -0.15 | 8.39 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d1_w64x2 | 9353 | 41.46 | 0.01848 | 0.54 | 7.49 | 262144 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w1024x2 | 1063697 | 54.35 | 0.01722 | -0.59 | 17.9 | 262144 |
| plain/none/payoff_d2_w2048x3 | 8410897 | 42.33 | 0.00698 | 0.33 | 86.6 | 32768 |
| antithetic/none/payoff_d2_w2048x3 | 8410897 | 36.78 | 0.006047 | -1.64 | 86.6 | 32768 |
| rqmc_lead/lead64/m262144/none/payoff_d2_w2048x3 | 8410897 | 45.06 | 0.005595 | 0.07 | 86.7 | 262144 |

### Final comparison, final seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.48141 | 6.642e-07 | 0.007804 | 1.929e+08 | 0.0115 |
| network | antithetic/multi_fit1d/residual_d4_w64x2 | 5.48139 | 3.198e-07 | 0.01264 | 2.474e+08 | 18.1 |

- efficiency ratio network / classical: 1.282, 95% interval [1.129, 1.455], network wins: True
- with setup time at standard error 0.01: 0.0006349, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 4.042e-05, classical 5.183e-05
- pricings before the network's setup pays back: 1589172

### Rerun comparison, rerun seeds

| side | method | mean | variance of one pricing | seconds | efficiency | setup s |
| --- | --- | --- | --- | --- | --- | --- |
| classical | antithetic/multi_fit1d | 5.48144 | 6.942e-07 | 0.007703 | 1.870e+08 | 0.00899 |
| network | antithetic/multi_fit1d/residual_d4_w64x2 | 5.48140 | 2.982e-07 | 0.01218 | 2.753e+08 | 18.1 |

- efficiency ratio network / classical: 1.472, 95% interval [1.306, 1.654], network wins: True
- with setup time at standard error 0.01: 0.0004984, network wins: False, no interval since setup time dominates and every resample gives this value to four digits
- seconds for one pricing at standard error 0.01: network 3.633e-05, classical 5.347e-05
- pricings before the network's setup pays back: 1057673

## One network for many parameters, case B, final seeds

Architecture {'directions': 4, 'width': 64, 'depth': 2}, sampler {'sampler': 'antithetic'}, classical controls multi_fit1d. Shared network trained once in 16.1 s.

| strike | vol | correlation | shared / classical | own / classical | own train s |
| --- | --- | --- | --- | --- | --- |
| 100.0 | 0.2 | 0.75 | 0.3418 | 0.3403 | 7.7 |
| 90.0 | 0.15 | 0.5 | 0.4753 | 0.6063 | 7.7 |
| 110.0 | 0.3 | 0.9 | 0.6637 | 0.645 | 7.7 |
| 92.0 | 0.28 | 0.6 | 0.6163 | 0.5275 | 7.7 |
| 108.0 | 0.17 | 0.85 | 0.8793 | 0.9698 | 7.7 |

