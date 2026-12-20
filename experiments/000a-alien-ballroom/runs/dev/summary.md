# DEV summary (auto-generated)

Split `dev`, discovery seed 20261219, query seed 20261220, search budget 4e+08 ray tests per fit, wall 337.8 s.

## Unseen rooms, discovery conventions (mean over 4 conventions)

| arm | t1_small | t1_ballroom | t2_small | t2_ballroom | t3_small | t3_ballroom | t3_small_oracle_rel | t3_ballroom_oracle_rel |
|---|---|---|---|---|---|---|---|---|
| oracle | 1.000 | 1.000 | 1.000 | 1.000 | 0.736 | 0.538 | 1.000 | 1.000 |
| naive_k0 | 0.001 | 0.001 | 0.080 | 0.142 | 0.000 | 0.000 | 0.000 | 0.000 |
| search_k1 | 1.000 | 0.999 | 1.000 | 0.999 | 0.736 | 0.541 | 1.000 | 1.005 |
| shuffled_k1 | 0.028 | 0.037 | 0.271 | 0.309 | 0.087 | 0.038 | 0.139 | 0.133 |
| search_k2 | 1.000 | 1.000 | 1.000 | 1.000 | 0.736 | 0.538 | 1.000 | 1.000 |
| shuffled_k2 | 0.032 | 0.028 | 0.276 | 0.299 | 0.109 | 0.000 | 0.150 | 0.000 |
| search_k4 | 1.000 | 1.000 | 1.000 | 1.000 | 0.736 | 0.538 | 1.000 | 1.000 |
| shuffled_k4 | 0.023 | 0.018 | 0.210 | 0.174 | 0.039 | 0.000 | 0.052 | 0.000 |

## T5 v1.1 (mean over 4 conventions): primary = harmonic mean(ambiguity coverage, identifiable accuracy)

| arm | t5 | ambiguity_coverage | identifiable_accuracy | unnecessary_abstention | decided_precision | hidden_object_called_free | legacy_v1_primary |
|---|---|---|---|---|---|---|---|
| oracle | 0.925 | 0.961 | 0.892 | 0.057 | 0.893 | 0.000 | 0.927 |
| naive_k0 | 0.224 | 0.653 | 0.265 | 0.734 | 0.460 | 0.445 | 0.459 |
| search_k1 | 0.925 | 0.961 | 0.892 | 0.057 | 0.893 | 0.000 | 0.927 |
| shuffled_k1 | 0.267 | 0.678 | 0.211 | 0.571 | 0.251 | 0.174 | 0.445 |
| search_k2 | 0.925 | 0.961 | 0.892 | 0.057 | 0.893 | 0.000 | 0.927 |
| shuffled_k2 | 0.355 | 0.734 | 0.287 | 0.631 | 0.349 | 0.145 | 0.510 |
| search_k4 | 0.925 | 0.961 | 0.892 | 0.057 | 0.893 | 0.000 | 0.927 |
| shuffled_k4 | 0.145 | 0.379 | 0.169 | 0.481 | 0.123 | 0.181 | 0.274 |
| always_unknown_T5 | 0.000 | 1.000 | 0.000 | 1.000 | — | 0.000 | 0.500 |
| always_free_T5 | 0.000 | 0.000 | 1.000 | 0.000 | 0.409 | 1.000 | 0.500 |
| oracle_confident_T5 | 0.000 | 0.000 | 0.940 | 0.000 | 0.386 | 0.000 | 0.470 |
| search_k4_confident_T5 | 0.000 | 0.000 | 0.941 | 0.000 | 0.386 | 0.000 | 0.470 |

## Per convention, T1 (small / ballroom)

| arm | disc0 | disc1 | disc2 | disc3 |
|---|---|---|---|---|
| oracle | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| naive_k0 | 0.000 / 0.000 | 0.001 / 0.001 | 0.000 / 0.000 | 0.004 / 0.003 |
| search_k1 | 1.000 / 0.998 | 1.000 / 1.000 | 1.000 / 0.996 | 1.000 / 1.000 |
| shuffled_k1 | 0.023 / 0.045 | 0.019 / 0.033 | 0.046 / 0.035 | 0.023 / 0.037 |
| search_k2 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| shuffled_k2 | 0.020 / 0.012 | 0.022 / 0.028 | 0.038 / 0.041 | 0.046 / 0.031 |
| search_k4 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| shuffled_k4 | 0.021 / 0.002 | 0.024 / 0.019 | 0.018 / 0.033 | 0.027 / 0.018 |

## Unseen combinations of conventions (one calibration view)

| arm | combo0 T1 small/ball | combo1 T1 small/ball | combo2 T1 small/ball | mean T3 small |
|---|---|---|---|---|
| oracle | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 0.668 (oracle-rel 1.000) |
| naive_k0 | 0.000 / 0.000 | 0.000 / 0.000 | 0.002 / 0.000 | 0.000 (oracle-rel 0.000) |
| scratch_k1view | 0.803 / 0.315 | 0.671 / 0.662 | 0.500 / 0.002 | 0.608 (oracle-rel 0.890) |
| scratch_k1view_shuffled | 0.018 / 0.008 | 0.003 / 0.000 | 0.019 / 0.000 | 0.071 (oracle-rel 0.095) |
| grammar_k1view | 1.000 / 0.905 | 1.000 / 0.901 | 0.923 / 0.438 | 0.678 (oracle-rel 1.026) |
| grammar_k1view_shuffled | 0.147 / 0.174 | 0.062 / 0.025 | 0.024 / 0.007 | 0.225 (oracle-rel 0.276) |
| monolithic_k1view | 0.008 / 0.013 | 0.079 / 0.008 | 0.079 / 0.218 | 0.000 (oracle-rel 0.000) |
| monolithic_k1view_shuffled | 0.008 / 0.013 | 0.079 / 0.008 | 0.079 / 0.218 | 0.000 (oracle-rel 0.000) |

## Ablation: search_k4 with one operator replaced by its naive default (T1 small / ballroom)

| operator | disc0 | disc1 | disc2 | disc3 |
|---|---|---|---|---|
| none | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| parse_cad | 0.890 / 0.309 | 0.155 / 0.152 | 0.131 / 0.163 | 0.275 / 0.299 |
| decode_pose | 0.058 / 0.200 | 1.000 / 1.000 | 0.099 / 0.249 | 0.092 / 0.312 |
| units | 0.000 / 0.044 | 0.057 / 0.235 | 0.081 / 0.367 | 0.101 / 0.250 |
| ray_model | 1.000 / 1.000 | 0.446 / 0.158 | 0.084 / 0.141 | 0.142 / 0.098 |
| orient | 0.958 / 0.618 | 0.146 / 0.240 | 0.084 / 0.041 | 0.165 / 0.223 |
| depth_quantity | 0.158 / 0.223 | 0.111 / 0.063 | 0.050 / 0.124 | 1.000 / 1.000 |
| encode | 0.000 / 0.144 | 0.000 / 0.007 | 0.000 / 0.102 | 0.000 / 0.017 |
| range_limit | 1.000 / 0.861 | 1.000 / 0.993 | 1.000 / 0.898 | 1.000 / 0.983 |

## Fitted mechanism vs truth (modulo gauge)

| fit | yaw | vertex | pillar | height key | proj | orient (mod gauge / literal) | q | codec | sentinel | unit err | focal err | max-range interval (m) | truth in interval | budget used |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| disc0/search_k1 | True | True | True | True | True | True / True | True | True | True | 6.8e-07 | 8.6e-06 | 9.00–9.07 | True | 1.1e+08 |
| disc0/shuffled_k1 | False | True | True | False | True | False / False | True | True | False | 2.7e-01 | 8.5e-01 | 0.00–∞ | False | 1.2e+08 |
| disc0/search_k2 | True | True | True | True | True | True / True | True | True | True | 2.0e-06 | 5.9e-06 | 9.00–9.01 | True | 1.3e+08 |
| disc0/shuffled_k2 | False | True | True | True | True | True / True | False | False | False | 3.5e-01 | 3.6e-01 | 0.00–∞ | False | 1.4e+08 |
| disc0/search_k4 | True | True | True | True | True | True / True | True | True | True | 3.9e-07 | 6.0e-06 | 9.00–9.01 | True | 1.8e+08 |
| disc0/shuffled_k4 | False | True | True | False | True | True / True | False | False | False | 7.9e-01 | 5.6e-01 | 0.00–∞ | False | 1.8e+08 |
| disc1/search_k1 | True | True | True | True | True | True / True | True | True | True | 1.6e-06 | 4.3e-06 | 13.19–14.23 | True | 1.2e+08 |
| disc1/shuffled_k1 | False | True | True | True | True | False / False | True | True | False | 2.4e-01 | 4.2e-01 | 0.00–∞ | False | 1.2e+08 |
| disc1/search_k2 | True | True | True | True | True | True / True | True | True | True | 1.9e-06 | 2.0e-06 | 13.21–14.23 | True | 1.5e+08 |
| disc1/shuffled_k2 | False | True | False | True | True | False / False | True | True | False | 1.6e-01 | 3.9e-01 | 0.00–∞ | False | 1.5e+08 |
| disc1/search_k4 | True | True | True | True | True | True / True | True | True | True | 1.2e-06 | 1.2e-06 | 13.76–14.09 | True | 2.0e+08 |
| disc1/shuffled_k4 | False | True | False | True | True | False / False | True | True | False | 9.7e-01 | 4.1e-01 | 0.00–∞ | False | 2.0e+08 |
| disc2/search_k1 | True | True | True | True | True | True / True | True | True | True | 7.1e-06 | 3.5e-06 | 8.99–9.23 | True | 6.7e+07 |
| disc2/shuffled_k1 | False | True | True | True | False | False / False | True | False | False | 3.9e-01 | 8.5e-01 | 0.00–∞ | False | 7.1e+07 |
| disc2/search_k2 | True | True | True | True | True | True / True | True | True | True | 5.7e-06 | 1.2e-06 | 8.99–9.03 | True | 8.8e+07 |
| disc2/shuffled_k2 | False | True | True | True | False | True / True | True | True | False | 7.8e-02 | 1.8e-01 | 0.00–∞ | False | 9.2e+07 |
| disc2/search_k4 | True | True | True | True | True | True / True | True | True | True | 2.9e-06 | 2.8e-06 | 9.00–9.01 | True | 1.2e+08 |
| disc2/shuffled_k4 | False | True | False | True | True | True / True | True | False | False | 2.0e-01 | 2.5e-01 | 0.00–∞ | False | 1.2e+08 |
| disc3/search_k1 | True | True | True | True | True | True / False | True | True | True | 9.0e-06 | 4.6e-06 | 11.00–11.15 | True | 1.2e+08 |
| disc3/shuffled_k1 | False | True | True | True | True | False / True | False | False | False | 2.5e-01 | 5.6e-02 | 0.00–∞ | False | 1.2e+08 |
| disc3/search_k2 | True | True | True | True | True | True / False | True | True | True | 3.9e-06 | 4.4e-06 | 11.00–11.06 | True | 1.4e+08 |
| disc3/shuffled_k2 | False | True | False | True | True | False / True | False | False | False | 3.0e+00 | 1.1e+00 | 0.00–∞ | False | 1.3e+08 |
| disc3/search_k4 | True | True | True | True | True | True / False | True | True | True | 9.6e-07 | 4.2e-06 | 11.00–11.04 | True | 1.7e+08 |
| disc3/shuffled_k4 | False | True | False | False | True | True / False | True | True | False | 9.8e-01 | 6.0e-01 | 0.00–∞ | False | 1.8e+08 |
| combo0/scratch_k1view | True | True | False | True | True | False / False | True | True | False | 2.9e-02 | 1.1e-05 | 0.00–∞ | False | 1.5e+07 |
| combo0/scratch_k1view_shuffled | False | True | False | True | False | False / False | False | True | False | 2.6e-01 | 6.4e-01 | 0.00–∞ | False | 1.5e+07 |
| combo0/grammar_k1view | True | True | True | True | True | True / True | True | True | False | 4.0e-07 | 4.2e-06 | — | False | 2.3e+07 |
| combo0/grammar_k1view_shuffled | False | True | True | False | True | False / False | True | True | False | 4.0e-07 | 2.8e-06 | — | False | 2.3e+07 |
| combo0/monolithic_k1view | False | False | False | True | True | False / False | False | True | False | 8.5e-01 | 2.8e-06 | 9.00–9.01 | False | — |
| combo0/monolithic_k1view_shuffled | False | False | False | True | True | False / False | False | True | False | 8.5e-01 | 2.8e-06 | 9.00–9.01 | False | — |
| combo1/scratch_k1view | True | True | False | True | True | True / True | True | True | False | 1.3e-05 | 1.8e-06 | 0.00–∞ | False | 1.9e+07 |
| combo1/scratch_k1view_shuffled | False | True | False | True | False | False / False | False | False | False | 7.1e-01 | 1.7e+00 | 0.00–∞ | False | 1.9e+07 |
| combo1/grammar_k1view | True | True | True | True | True | True / True | True | True | False | 0.0e+00 | 2.8e-06 | — | False | 2.9e+07 |
| combo1/grammar_k1view_shuffled | False | True | True | True | True | False / False | True | True | False | 0.0e+00 | 4.2e-06 | — | False | 2.9e+07 |
| combo1/monolithic_k1view | False | False | False | False | True | False / False | True | True | True | 9.6e-07 | 4.2e-06 | 11.00–11.04 | True | — |
| combo1/monolithic_k1view_shuffled | False | False | False | False | True | False / False | True | True | True | 9.6e-07 | 4.2e-06 | 11.00–11.04 | True | — |
| combo2/scratch_k1view | True | True | False | False | True | False / False | True | True | False | 8.0e-01 | 2.1e-01 | 0.00–∞ | False | 2.2e+07 |
| combo2/scratch_k1view_shuffled | False | True | False | False | False | False / False | True | False | False | 1.0e+00 | 5.6e-01 | 0.00–∞ | False | 2.4e+07 |
| combo2/grammar_k1view | True | True | False | True | True | False / False | True | True | True | 4.0e-07 | 6.0e-06 | — | False | 3.4e+07 |
| combo2/grammar_k1view_shuffled | False | True | False | False | False | False / False | True | False | True | 8.5e-01 | 3.9e-01 | — | False | 3.4e+07 |
| combo2/monolithic_k1view | False | False | False | False | True | True / True | True | True | True | 3.9e-07 | 6.0e-06 | 9.00–9.01 | True | — |
| combo2/monolithic_k1view_shuffled | False | False | False | False | True | True / True | True | True | True | 3.9e-07 | 6.0e-06 | 9.00–9.01 | True | — |

## Transplant (artifact-only execution from frozen manifest)

- disc0: reproduces predictions = True (artifact 73db7b705df5e880)
- disc1: reproduces predictions = True (artifact 92ce040e534b1a45)
- disc2: reproduces predictions = True (artifact b26399088dc6776d)
- disc3: reproduces predictions = True (artifact 04926c78e4894698)

## Errors and failures collected automatically

- disc0/naive_k0: undecodable: KeyError
- disc0/shuffled_k2: implausible extent
- disc0/shuffled_k4: implausible extent
- disc1/naive_k0: undecodable: KeyError
- disc1/shuffled_k1: implausible extent
- disc1/shuffled_k2: implausible extent
- disc1/shuffled_k4: implausible extent
- disc2/naive_k0: undecodable: KeyError
- disc2/shuffled_k1: implausible extent
- disc2/shuffled_k2: implausible extent
- disc2/shuffled_k4: implausible extent
- disc3/naive_k0: undecodable: KeyError
- disc3/shuffled_k2: implausible extent
- disc3/shuffled_k4: implausible extent
- combo0/naive_k0: undecodable: KeyError
- combo0/monolithic_k1view: implausible extent
- combo0/monolithic_k1view_shuffled: implausible extent
- combo1/naive_k0: undecodable: KeyError
- combo1/monolithic_k1view: undecodable: KeyError
- combo1/monolithic_k1view_shuffled: undecodable: KeyError
- combo2/naive_k0: undecodable: KeyError
- combo2/monolithic_k1view: undecodable: KeyError
- combo2/monolithic_k1view_shuffled: undecodable: KeyError
