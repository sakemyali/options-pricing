## Base case: S=100, K=100, r=0.05, sigma=0.2, T=1, 12 dates

Reference price 6.156037 (SE 7.5e-06), 10000 paths per pricing, pilot 1000, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 2.88 | 1 (itself) | 0.0008 ± 0.0000 | 0.932 ± 0.013 | 1.059 | -1.36 |
| antithetic | none | 2.0806 ± 0.0038 | 1.79 | 3.3576 ± 0.0061 | 0.0026 ± 0.0000 | 0.968 ± 0.009 | 0.958 | -0.36 |
| geometric_cv | none | 1281.43 ± 3.37 | 2.88 | 1279.92 ± 3.41 | 1 (itself) | 0.938 ± 0.012 | 1.001 | +1.19 |
| delta_cv | none | 39.1145 ± 0.0576 | 7.14 | 15.7836 ± 0.0239 | 0.0123 ± 0.0000 | 0.965 ± 0.009 | 0.978 | +0.18 |
| geometric_delta_cv | none | 1285.52 ± 3.56 | 7.13 | 519.22 ± 1.45 | 0.4057 ± 0.0014 | 0.965 ± 0.009 | 0.982 | +0.40 |
| neural_cv | base_hedge | 37.9993 ± 0.0554 | 193.19 | 0.5666 ± 0.0008 | 0.0004 ± 0.0000 | 0.927 ± 0.013 | 1.063 | +0.01 |
| combined_cv | base_residual | 3341.63 ± 7.02 | 179.03 | 53.769 ± 0.115 | 0.0420 ± 0.0001 | 0.958 ± 0.010 | 0.986 | -0.30 |
| combined_cv | base_residual_w16d2 | 3019.83 ± 5.95 | 69.25 | 125.625 ± 0.249 | 0.0982 ± 0.0003 | 0.970 ± 0.009 | 0.950 | -0.63 |
| combined_cv | base_residual_w4d1 | 2199.11 ± 4.67 | 12.10 | 523.48 ± 1.12 | 0.4090 ± 0.0012 | 0.953 ± 0.011 | 1.032 | -0.57 |
| combined_cv | base_residual_w8d1 | 2943.40 ± 6.07 | 18.73 | 452.743 ± 0.941 | 0.3537 ± 0.0010 | 0.953 ± 0.011 | 1.009 | -1.37 |

## Base case with 1000 paths per pricing

Reference price 6.156037 (SE 7.5e-06), 1000 paths per pricing, pilot 100, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 0.29 | 1 (itself) | 0.0008 ± 0.0000 | 0.958 ± 0.010 | 0.978 | +0.43 |
| antithetic | none | 2.0809 ± 0.0120 | 0.18 | 3.3484 ± 0.0203 | 0.0027 ± 0.0000 | 0.950 ± 0.011 | 0.982 | -1.01 |
| geometric_cv | none | 1227.8 ± 11.4 | 0.29 | 1222.6 ± 11.5 | 1 (itself) | 0.948 ± 0.011 | 1.021 | -0.32 |
| delta_cv | none | 38.561 ± 0.170 | 0.71 | 15.5452 ± 0.0726 | 0.0127 ± 0.0001 | 0.945 ± 0.011 | 1.004 | +2.29 |
| geometric_delta_cv | none | 1228.1 ± 10.1 | 0.71 | 493.93 ± 4.14 | 0.4040 ± 0.0046 | 0.938 ± 0.012 | 1.039 | +0.25 |
| neural_cv | base_hedge | 37.606 ± 0.174 | 19.34 | 0.5592 ± 0.0027 | 0.0005 ± 0.0000 | 0.948 ± 0.011 | 0.997 | +0.54 |
| combined_cv | base_residual | 3105.8 ± 24.7 | 17.73 | 50.348 ± 0.407 | 0.0412 ± 0.0005 | 0.943 ± 0.012 | 1.000 | +1.94 |

## Hard case: sigma=0.5, T=3, otherwise as base

Reference price 22.768180 (SE 1.9e-04), 10000 paths per pricing, pilot 1000, 400 seeds per method.

| method | network | var ratio vs plain | ms per pricing | efficiency vs plain | efficiency vs geometric | 95% coverage | sd/SE | bias z |
|---|---|---|---|---|---|---|---|---|
| plain | none | 1 (itself) | 2.88 | 1 (itself) | 0.0186 ± 0.0002 | 0.960 ± 0.010 | 0.992 | +0.56 |
| antithetic | none | 1.3199 ± 0.0060 | 1.81 | 2.0996 ± 0.0108 | 0.0391 ± 0.0005 | 0.953 ± 0.011 | 1.001 | +0.69 |
| geometric_cv | none | 54.213 ± 0.701 | 2.91 | 53.651 ± 0.698 | 1 (itself) | 0.945 ± 0.011 | 1.033 | +0.63 |
| delta_cv | none | 36.016 ± 0.250 | 7.21 | 14.3871 ± 0.1000 | 0.2682 ± 0.0038 | 0.955 ± 0.010 | 0.976 | -0.51 |
| geometric_delta_cv | none | 56.891 ± 0.556 | 7.17 | 22.836 ± 0.224 | 0.4256 ± 0.0067 | 0.953 ± 0.011 | 0.955 | -0.42 |
| neural_cv | hard_hedge | 69.189 ± 0.204 | 204.56 | 0.9740 ± 0.0033 | 0.0182 ± 0.0002 | 0.943 ± 0.012 | 1.041 | +0.47 |
| combined_cv | hard_residual | 323.80 ± 1.49 | 195.59 | 4.7672 ± 0.0231 | 0.0889 ± 0.0012 | 0.963 ± 0.009 | 0.998 | +1.04 |

## Training cost and payback

Pricing cost is one core of the CPU to reach a standard error of 0.001. Training time is wall-clock on the GPU. The analytic baseline is delta_cv for a hedge network and geometric_delta_cv for a residual network.

| network | case | parameters | training s | network s at target | analytic s at target | geometric s at target | plain s at target | repaid vs plain after | repaid vs geometric after | repaid vs analytic after |
|---|---|---|---|---|---|---|---|---|---|---|
| base_hedge | base | 1217 | 7.2 | 36.830 | 1.3222 | 0.0163 | 20.869 | never | never | never |
| base_residual | base | 1217 | 7.2 | 0.388 | 0.0402 | 0.0163 | 20.869 | 1 | never | never |
| base_residual_w16d2 | base | 353 | 4.4 | 0.166 | 0.0402 | 0.0163 | 20.869 | 1 | never | never |
| base_residual_w4d1 | base | 21 | 3.8 | 0.040 | 0.0402 | 0.0163 | 20.869 | 1 | never | 11638 |
| base_residual_w8d1 | base | 41 | 3.9 | 0.046 | 0.0402 | 0.0163 | 20.869 | 1 | never | never |
| hard_hedge | hard | 1217 | 7.2 | 628.018 | 42.5154 | 11.4008 | 611.672 | never | never | never |
| hard_residual | hard | 1217 | 7.1 | 128.308 | 26.7856 | 11.4008 | 611.672 | 1 | never | never |

## Parameters the networks were not trained on

Networks trained only at the base case (S=K=100, sigma=0.2, T=1) and used unchanged. Variance ratio against plain Monte Carlo, then 95% coverage.

| case | geometric_cv | delta_cv | geometric_delta_cv | neural_cv | combined_cv | combined_cv efficiency vs geometric_cv |
|---|---|---|---|---|---|---|
| expiry_0.5 | 2685.0 ± 13.2 | 34.3501 ± 0.0844 | 2681.5 ± 13.6 | 26.6235 ± 0.0601 | 6167.8 ± 24.2 | 0.0372 ± 0.0002 |
| expiry_2 | 596.97 ± 3.44 | 46.877 ± 0.132 | 598.79 ± 3.82 | 36.086 ± 0.111 | 1677.36 ± 7.06 | 0.0454 ± 0.0003 |
| strike_80 | 1624.80 ± 7.67 | 1063.78 ± 5.06 | 1701.40 ± 7.06 | 247.080 ± 0.766 | 4708.3 ± 14.1 | 0.0446 ± 0.0003 |
| strike_90 | 1725.94 ± 9.14 | 163.305 ± 0.524 | 1714.52 ± 8.54 | 144.137 ± 0.458 | 4607.3 ± 15.9 | 0.0425 ± 0.0003 |
| base | 1281.43 ± 3.37 | 39.1145 ± 0.0576 | 1285.52 ± 3.56 | 37.9993 ± 0.0554 | 3341.63 ± 7.02 | 0.0420 ± 0.0001 |
| strike_110 | 616.08 ± 3.82 | 16.7312 ± 0.0664 | 617.18 ± 3.87 | 15.7295 ± 0.0654 | 1163.31 ± 5.85 | 0.0300 ± 0.0002 |
| strike_120 | 233.64 ± 2.54 | 10.2048 ± 0.0800 | 230.05 ± 2.31 | 8.3208 ± 0.0628 | 318.01 ± 2.70 | 0.0210 ± 0.0002 |
| vol_0.10 | 4568.5 ± 21.0 | 49.460 ± 0.130 | 4592.4 ± 19.0 | 31.0614 ± 0.0794 | 12208.0 ± 43.1 | 0.0438 ± 0.0002 |
| vol_0.15 | 2199.4 ± 11.1 | 41.851 ± 0.117 | 2215.8 ± 12.4 | 36.3477 ± 0.0960 | 5914.0 ± 23.2 | 0.0442 ± 0.0003 |
| vol_0.30 | 579.99 ± 3.57 | 38.068 ± 0.114 | 585.60 ± 3.79 | 31.326 ± 0.100 | 1426.48 ± 5.95 | 0.0397 ± 0.0003 |
| vol_0.40 | 324.90 ± 2.42 | 38.058 ± 0.132 | 325.78 ± 2.37 | 23.6651 ± 0.0870 | 770.38 ± 3.89 | 0.0379 ± 0.0003 |

| case | geometric_cv | delta_cv | geometric_delta_cv | neural_cv | combined_cv |
|---|---|---|---|---|---|
| expiry_0.5 | 0.930 | 0.910 | 0.950 | 0.970 | 0.980 |
| expiry_2 | 0.930 | 0.940 | 0.970 | 0.940 | 0.960 |
| strike_80 | 0.960 | 0.960 | 0.960 | 0.950 | 0.970 |
| strike_90 | 0.960 | 0.900 | 0.970 | 0.940 | 0.950 |
| base | 0.938 | 0.965 | 0.965 | 0.927 | 0.958 |
| strike_110 | 0.970 | 0.970 | 0.910 | 0.920 | 0.950 |
| strike_120 | 0.930 | 0.950 | 0.970 | 0.940 | 0.970 |
| vol_0.10 | 0.940 | 0.920 | 0.940 | 0.940 | 0.910 |
| vol_0.15 | 0.950 | 0.920 | 0.920 | 0.970 | 0.970 |
| vol_0.30 | 0.990 | 0.950 | 0.980 | 0.960 | 0.960 |
| vol_0.40 | 0.960 | 0.940 | 0.950 | 0.950 | 0.960 |
