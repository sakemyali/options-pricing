## Base case: S=100, K=100, r=0.05, sigma=0.2, T=1, 12 dates

Reference price 6.156037 (SE 7.5e-06), 10000 paths per pricing, pilot 1000, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | efficiency vs antithetic+geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 2.90 | 1 (itself) | 0.0008 ± 0.0000 | 0.0006 ± 0.0000 | 0.930 ± 0.013 | 1.061 | -1.48 |
| antithetic | none | 2.0795 ± 0.0038 | 1.82 | 3.3100 ± 0.0325 | 0.0026 ± 0.0000 | 0.0019 ± 0.0000 | 0.968 ± 0.009 | 0.958 | -0.36 |
| geometric_cv | none | 1280.75 ± 3.37 | 2.90 | 1280.9 ± 11.4 | 1 (itself) | 0.7440 ± 0.0026 | 0.938 ± 0.012 | 1.001 | +1.19 |
| antithetic_geometric_cv | none | 1178.68 ± 3.17 | 1.99 | 1721.8 ± 15.4 | 1.3442 ± 0.0047 | 1 (itself) | 0.958 ± 0.010 | 0.984 | -0.49 |
| delta_cv | none | 39.0938 ± 0.0574 | 7.18 | 15.807 ± 0.138 | 0.0123 ± 0.0000 | 0.0092 ± 0.0000 | 0.965 ± 0.009 | 0.978 | +0.18 |
| geometric_delta_cv | none | 1284.84 ± 3.55 | 7.26 | 513.51 ± 4.60 | 0.4009 ± 0.0014 | 0.2982 ± 0.0011 | 0.965 ± 0.009 | 0.982 | +0.40 |
| neural_cv | base_hedge | 37.9792 ± 0.0552 | 184.46 | 0.5977 ± 0.0052 | 0.0005 ± 0.0000 | 0.0003 ± 0.0000 | 0.927 ± 0.013 | 1.063 | +0.01 |
| neural_cv | base_hedge@fast | 38.0132 ± 0.0555 | 101.77 | 1.0842 ± 0.0095 | 0.0008 ± 0.0000 | 0.0006 ± 0.0000 | 0.968 ± 0.009 | 0.949 | -0.94 |
| combined_cv | base_residual | 3339.86 ± 7.00 | 165.16 | 58.699 ± 0.521 | 0.0458 ± 0.0001 | 0.0341 ± 0.0001 | 0.958 ± 0.010 | 0.986 | -0.30 |
| combined_cv | base_residual@fast | 3348.89 ± 6.67 | 101.87 | 95.429 ± 0.839 | 0.0745 ± 0.0002 | 0.0554 ± 0.0002 | 0.950 ± 0.011 | 0.990 | -1.18 |
| combined_cv | base_residual_w16d2 | 3018.23 ± 5.94 | 66.41 | 131.93 ± 1.18 | 0.1030 ± 0.0003 | 0.0766 ± 0.0003 | 0.970 ± 0.009 | 0.950 | -0.63 |
| combined_cv | base_residual_w16d2@fast | 3019.53 ± 5.90 | 38.85 | 225.63 ± 1.98 | 0.1761 ± 0.0005 | 0.1310 ± 0.0004 | 0.980 ± 0.007 | 0.886 | +0.52 |
| combined_cv | base_residual_w4d1 | 2197.95 ± 4.66 | 12.75 | 500.32 ± 4.46 | 0.3906 ± 0.0013 | 0.2906 ± 0.0010 | 0.953 ± 0.011 | 1.032 | -0.57 |
| combined_cv | base_residual_w4d1@fast | 2192.59 ± 4.86 | 8.99 | 708.16 ± 6.24 | 0.5528 ± 0.0017 | 0.4113 ± 0.0013 | 0.958 ± 0.010 | 0.989 | +0.03 |
| combined_cv | base_residual_w8d1 | 2941.84 ± 6.06 | 19.65 | 434.55 ± 3.81 | 0.3392 ± 0.0010 | 0.2524 ± 0.0008 | 0.953 ± 0.011 | 1.009 | -1.37 |
| combined_cv | base_residual_w8d1@fast | 2946.61 ± 6.07 | 11.98 | 713.78 ± 6.26 | 0.5572 ± 0.0016 | 0.4146 ± 0.0013 | 0.953 ± 0.011 | 1.017 | -0.48 |

## Base case with 1000 paths per pricing

Reference price 6.156037 (SE 7.5e-06), 1000 paths per pricing, pilot 100, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | efficiency vs antithetic+geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 0.26 | 1 (itself) | 0.0009 ± 0.0000 | 0.0007 ± 0.0000 | 0.940 ± 0.012 | 1.011 | -0.27 |
| antithetic | none | 2.0759 ± 0.0121 | 0.18 | 3.0284 ± 0.0188 | 0.0027 ± 0.0000 | 0.0021 ± 0.0000 | 0.950 ± 0.011 | 0.982 | -1.01 |
| geometric_cv | none | 1224.8 ± 11.4 | 0.29 | 1105.7 ± 10.5 | 1 (itself) | 0.7496 ± 0.0092 | 0.948 ± 0.011 | 1.021 | -0.32 |
| antithetic_geometric_cv | none | 1117.3 ± 10.4 | 0.20 | 1475.0 ± 13.9 | 1.3341 ± 0.0164 | 1 (itself) | 0.943 ± 0.012 | 1.032 | +0.19 |
| delta_cv | none | 38.467 ± 0.173 | 0.72 | 14.1002 ± 0.0659 | 0.0128 ± 0.0001 | 0.0096 ± 0.0001 | 0.945 ± 0.011 | 1.004 | +2.29 |
| geometric_delta_cv | none | 1225.1 ± 10.1 | 0.72 | 448.31 ± 3.75 | 0.4055 ± 0.0047 | 0.3039 ± 0.0035 | 0.938 ± 0.012 | 1.039 | +0.25 |
| neural_cv | base_hedge | 37.515 ± 0.177 | 18.43 | 0.5347 ± 0.0027 | 0.0005 ± 0.0000 | 0.0004 ± 0.0000 | 0.948 ± 0.011 | 0.997 | +0.54 |
| combined_cv | base_residual | 3098.3 ± 24.8 | 16.48 | 49.388 ± 0.403 | 0.0447 ± 0.0005 | 0.0335 ± 0.0004 | 0.943 ± 0.012 | 1.000 | +1.94 |

## Hard case: sigma=0.5, T=3, otherwise as base

Reference price 22.768180 (SE 1.9e-04), 10000 paths per pricing, pilot 1000, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | efficiency vs antithetic+geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 2.63 | 1 (itself) | 0.0206 ± 0.0003 | 0.0140 ± 0.0002 | 0.935 ± 0.012 | 1.024 | +0.79 |
| antithetic | none | 1.3201 ± 0.0060 | 1.80 | 1.9235 ± 0.0089 | 0.0396 ± 0.0005 | 0.0269 ± 0.0003 | 0.953 ± 0.011 | 1.001 | +0.69 |
| geometric_cv | none | 54.219 ± 0.702 | 2.93 | 48.549 ± 0.651 | 1 (itself) | 0.6780 ± 0.0118 | 0.945 ± 0.011 | 1.033 | +0.63 |
| antithetic_geometric_cv | none | 54.185 ± 0.644 | 1.99 | 71.604 ± 0.852 | 1.4749 ± 0.0257 | 1 (itself) | 0.960 ± 0.010 | 1.032 | -0.19 |
| delta_cv | none | 36.021 ± 0.251 | 7.19 | 13.1467 ± 0.0918 | 0.2708 ± 0.0039 | 0.1836 ± 0.0024 | 0.955 ± 0.010 | 0.976 | -0.51 |
| geometric_delta_cv | none | 56.898 ± 0.558 | 7.22 | 20.686 ± 0.204 | 0.4261 ± 0.0069 | 0.2889 ± 0.0043 | 0.953 ± 0.011 | 0.955 | -0.42 |
| neural_cv | hard_hedge | 69.198 ± 0.210 | 194.92 | 0.9320 ± 0.0029 | 0.0192 ± 0.0003 | 0.0130 ± 0.0002 | 0.943 ± 0.012 | 1.041 | +0.47 |
| neural_cv | hard_hedge@fast | 69.013 ± 0.218 | 101.38 | 1.7871 ± 0.0057 | 0.0368 ± 0.0005 | 0.0250 ± 0.0003 | 0.948 ± 0.011 | 0.978 | +0.28 |
| combined_cv | hard_residual | 323.84 ± 1.51 | 184.63 | 4.6049 ± 0.0217 | 0.0949 ± 0.0013 | 0.0643 ± 0.0008 | 0.963 ± 0.009 | 0.998 | +1.04 |
| combined_cv | hard_residual@fast | 321.37 ± 1.74 | 101.44 | 8.3169 ± 0.0453 | 0.1713 ± 0.0024 | 0.1162 ± 0.0014 | 0.948 ± 0.011 | 1.008 | -0.32 |

## Training cost and payback

Pricing cost is one core of the CPU to reach a standard error of 0.001. Training time is wall-clock on the GPU. The analytic baseline is delta_cv for a hedge network and geometric_delta_cv for a residual network.

| network | case | parameters | training s | network s at target | with fast tanh | analytic s at target | antithetic+geometric s at target | plain s at target | repaid vs plain after | repaid vs analytic after | repaid vs antithetic+geometric after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base_hedge | base | 1217 | 9.4 | 35.165 | 19.385 | 1.3296 | 0.0122 | 21.017 | 6 | never | never |
| base_residual | base | 1217 | 7.2 | 0.358 | 0.220 | 0.0409 | 0.0122 | 21.017 | 1 | never | never |
| base_residual_w16d2 | base | 353 | 4.4 | 0.159 | 0.093 | 0.0409 | 0.0122 | 21.017 | 1 | never | never |
| base_residual_w4d1 | base | 21 | 3.7 | 0.042 | 0.030 | 0.0409 | 0.0122 | 21.017 | 1 | 331 | never |
| base_residual_w8d1 | base | 41 | 3.7 | 0.048 | 0.029 | 0.0409 | 0.0122 | 21.017 | 1 | 327 | never |
| hard_hedge | hard | 1217 | 7.1 | 598.430 | 312.091 | 42.4230 | 7.7890 | 557.724 | 1 | never | never |
| hard_residual | hard | 1217 | 7.2 | 121.116 | 67.059 | 26.9610 | 7.7890 | 557.724 | 1 | never | never |

## Parameters the networks were not trained on

Networks trained only at the base case (S=K=100, sigma=0.2, T=1) and used unchanged. Variance ratio against plain Monte Carlo, then 95% coverage.

| case | geometric_cv | antithetic_geometric_cv | delta_cv | geometric_delta_cv | neural_cv | combined_cv | combined_cv efficiency vs antithetic+geometric |
|---|---|---|---|---|---|---|---|
| expiry_0.5 | 2686.3 ± 13.4 | 2501.5 ± 15.1 | 34.3666 ± 0.0888 | 2682.8 ± 13.7 | 26.6363 ± 0.0638 | 6170.7 ± 24.7 | 0.0303 ± 0.0002 |
| expiry_2 | 596.03 ± 3.41 | 549.95 ± 3.09 | 46.803 ± 0.128 | 597.85 ± 3.80 | 36.029 ± 0.108 | 1674.72 ± 6.96 | 0.0365 ± 0.0002 |
| strike_80 | 1624.93 ± 7.62 | 1167.12 ± 5.98 | 1063.87 ± 5.03 | 1701.54 ± 6.99 | 247.100 ± 0.755 | 4708.7 ± 13.9 | 0.0467 ± 0.0003 |
| strike_90 | 1726.71 ± 9.12 | 1383.46 ± 7.13 | 163.379 ± 0.521 | 1715.29 ± 8.52 | 144.202 ± 0.455 | 4609.4 ± 15.9 | 0.0396 ± 0.0002 |
| base | 1280.75 ± 3.37 | 1178.68 ± 3.17 | 39.0938 ± 0.0574 | 1284.84 ± 3.55 | 37.9792 ± 0.0552 | 3339.86 ± 7.00 | 0.0341 ± 0.0001 |
| strike_110 | 617.06 ± 3.79 | 631.14 ± 3.90 | 16.7579 ± 0.0651 | 618.16 ± 3.85 | 15.7546 ± 0.0642 | 1165.17 ± 5.78 | 0.0222 ± 0.0001 |
| strike_120 | 233.69 ± 2.54 | 236.86 ± 2.56 | 10.2071 ± 0.0800 | 230.10 ± 2.31 | 8.3227 ± 0.0628 | 318.09 ± 2.70 | 0.0154 ± 0.0002 |
| vol_0.10 | 4574.4 ± 21.0 | 4198.5 ± 19.8 | 49.523 ± 0.130 | 4598.3 ± 19.0 | 31.1012 ± 0.0789 | 12223.7 ± 42.9 | 0.0359 ± 0.0002 |
| vol_0.15 | 2197.9 ± 11.1 | 2001.7 ± 10.3 | 41.823 ± 0.116 | 2214.3 ± 12.4 | 36.3233 ± 0.0953 | 5910.0 ± 23.1 | 0.0359 ± 0.0002 |
| vol_0.30 | 580.01 ± 3.58 | 562.79 ± 3.26 | 38.069 ± 0.115 | 585.63 ± 3.80 | 31.328 ± 0.101 | 1426.55 ± 5.98 | 0.0300 ± 0.0002 |
| vol_0.40 | 325.15 ± 2.41 | 323.77 ± 2.68 | 38.087 ± 0.129 | 326.03 ± 2.36 | 23.6831 ± 0.0851 | 770.97 ± 3.84 | 0.0280 ± 0.0003 |

| case | geometric_cv | antithetic_geometric_cv | delta_cv | geometric_delta_cv | neural_cv | combined_cv |
|---|---|---|---|---|---|---|
| expiry_0.5 | 0.930 | 0.940 | 0.910 | 0.950 | 0.970 | 0.980 |
| expiry_2 | 0.930 | 0.980 | 0.940 | 0.970 | 0.940 | 0.960 |
| strike_80 | 0.960 | 0.950 | 0.960 | 0.960 | 0.950 | 0.970 |
| strike_90 | 0.960 | 0.960 | 0.900 | 0.970 | 0.940 | 0.950 |
| base | 0.938 | 0.958 | 0.965 | 0.965 | 0.927 | 0.958 |
| strike_110 | 0.970 | 0.960 | 0.970 | 0.910 | 0.920 | 0.950 |
| strike_120 | 0.930 | 0.910 | 0.950 | 0.970 | 0.940 | 0.970 |
| vol_0.10 | 0.940 | 0.950 | 0.920 | 0.940 | 0.940 | 0.910 |
| vol_0.15 | 0.950 | 0.950 | 0.920 | 0.920 | 0.970 | 0.970 |
| vol_0.30 | 0.990 | 0.950 | 0.950 | 0.980 | 0.960 | 0.960 |
| vol_0.40 | 0.960 | 0.960 | 0.940 | 0.950 | 0.950 | 0.960 |
