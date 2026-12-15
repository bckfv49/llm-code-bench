# Сравнение моделей

Сводка по отдельным модулям. Доля успехов учитывает все ответы, включая неверный формат.
Пары сравниваются только по общим ID. Парный bootstrap, 5 000 выборок, 95% интервал в процентных пунктах. Малые выборки и связанные примеры ограничивают выводы.

В T1 заново проверяем сохранённые ответы. Для успеха нужны и верный тип, и точное исправление. Прежняя оценка допускала совпадение структуры или только типа для неоднозначных задач.

## T1

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| openai:gpt-6-luna | 329/341 | 96.5% | 1059 |
| openai:gpt-5.4-mini | 321/341 | 94.1% | 822 |
| openai:gpt-5.4-nano | 289/341 | 84.8% | 756 |
| gigachat:GigaChat-2-Pro | 195/341 | 57.2% | 898 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 11/341 | 3.2% | 62698 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 2/341 | 0.6% | 31970 |

openai:gpt-5.4-mini · cpp · 58/60

openai:gpt-5.4-mini · java · 57/60

openai:gpt-5.4-mini · python · 206/221

**openai:gpt-5.4-mini** · ast_match 0.967, exact_match 0.953, fix_similarity 0.971, pass_hard 0.750, type_accuracy 0.985

gigachat:GigaChat-2-Pro · cpp · 49/60

gigachat:GigaChat-2-Pro · java · 50/60

gigachat:GigaChat-2-Pro · python · 96/221

**gigachat:GigaChat-2-Pro** · ast_match 0.907, exact_match 0.859, fix_similarity 0.931, pass_hard 0.625, type_accuracy 0.666

openai:gpt-5.4-nano · cpp · 52/60

openai:gpt-5.4-nano · java · 53/60

openai:gpt-5.4-nano · python · 184/221

**openai:gpt-5.4-nano** · ast_match 0.898, exact_match 0.880, fix_similarity 0.933, pass_hard 0.750, type_accuracy 0.935

openai:gpt-6-luna · cpp · 60/60

openai:gpt-6-luna · java · 60/60

openai:gpt-6-luna · python · 209/221

**openai:gpt-6-luna** · ast_match 0.971, exact_match 0.968, fix_similarity 0.980, pass_hard 0.875, type_accuracy 0.997

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · cpp · 0/60

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · java · 0/60

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · python · 2/221

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · ast_match 0.053, exact_match 0.023, fix_similarity 0.285, pass_hard 0.000, type_accuracy 0.337

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · cpp · 0/60

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · java · 0/60

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · python · 11/221

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · ast_match 0.082, exact_match 0.059, fix_similarity 0.231, pass_hard 0.000, type_accuracy 0.408

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=341 · -2.6 п.п., 95% ДИ [-5.0, -0.6], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=341 · -56.6 п.п., 95% ДИ [-62.2, -51.0], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=341 · -93.5 п.п., 95% ДИ [-96.2, -90.6], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=341 · -84.2 п.п., 95% ДИ [-88.0, -80.4], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=341 · -95.9 п.п., 95% ДИ [-97.9, -93.5], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=341 · -54.0 п.п., 95% ДИ [-59.8, -47.8], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=341 · -90.9 п.п., 95% ДИ [-93.8, -87.7], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=341 · -81.5 п.п., 95% ДИ [-85.6, -77.4], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=341 · -93.3 п.п., 95% ДИ [-95.9, -90.6], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-mini, n=341 · -37.0 п.п., 95% ДИ [-42.5, -31.7], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-nano, n=341 · -27.6 п.п., 95% ДИ [-34.0, -21.1], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-6-luna, n=341 · -39.3 п.п., 95% ДИ [-44.9, -34.0], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-5.4-nano, n=341 · +9.4 п.п., 95% ДИ [+5.6, +13.2], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-6-luna, n=341 · -2.3 п.п., 95% ДИ [-5.0, +0.0], интервал включает ноль.

openai:gpt-5.4-nano минус openai:gpt-6-luna, n=341 · -11.7 п.п., 95% ДИ [-15.5, -8.2], интервал исключает ноль.

Общие провалы на пересечении выборок · 7 из 341.
E501 (2), ZeroDivisionError (2), TypeError (1), bare-except (1), TabError (1)
T1-py-0005, T1-py-0009, T1-py-0022, T1-py-0025, T1-py-0031, T1-py-0032, T1-py-0035

## T2

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| openai:gpt-6-luna | 23/23 | 100.0% | 913 |
| openai:gpt-5.4-mini | 19/23 | 82.6% | 965 |
| gigachat:GigaChat-2-Pro | 16/23 | 69.6% | 1146 |
| openai:gpt-5.4-nano | 16/23 | 69.6% | 808 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 2/23 | 8.7% | 28403 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 0/23 | 0.0% | 24842 |

**openai:gpt-5.4-mini** · cwe_accuracy 1.000, cwe_macro_f1 1.000, line_f1 0.812, line_precision 0.743, line_recall 1.000

**gigachat:GigaChat-2-Pro** · cwe_accuracy 0.739, cwe_macro_f1 0.561, line_f1 0.913, line_precision 0.913, line_recall 0.935

**openai:gpt-5.4-nano** · cwe_accuracy 0.913, cwe_macro_f1 0.873, line_f1 0.781, line_precision 0.725, line_recall 0.913

**openai:gpt-6-luna** · cwe_accuracy 1.000, cwe_macro_f1 1.000, line_f1 0.942, line_precision 0.913, line_recall 1.000

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · cwe_accuracy 0.087, cwe_macro_f1 0.009, line_f1 0.224, line_precision 0.141, line_recall 0.674

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · cwe_accuracy 0.087, cwe_macro_f1 0.008, line_f1 0.395, line_precision 0.297, line_recall 0.652

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=23 · -8.7 п.п., 95% ДИ [-21.7, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=23 · -69.6 п.п., 95% ДИ [-87.0, -47.8], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=23 · -82.6 п.п., 95% ДИ [-95.7, -65.2], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=23 · -69.6 п.п., 95% ДИ [-87.0, -52.2], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=23 · -100.0 п.п., 95% ДИ [-100.0, -100.0], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=23 · -60.9 п.п., 95% ДИ [-82.6, -39.1], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=23 · -73.9 п.п., 95% ДИ [-91.3, -56.5], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=23 · -60.9 п.п., 95% ДИ [-78.3, -39.1], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=23 · -91.3 п.п., 95% ДИ [-100.0, -78.3], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-mini, n=23 · -13.0 п.п., 95% ДИ [-39.1, +13.0], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-nano, n=23 · +0.0 п.п., 95% ДИ [-26.1, +26.1], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-6-luna, n=23 · -30.4 п.п., 95% ДИ [-52.2, -13.0], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-5.4-nano, n=23 · +13.0 п.п., 95% ДИ [-4.3, +30.4], интервал включает ноль.

openai:gpt-5.4-mini минус openai:gpt-6-luna, n=23 · -17.4 п.п., 95% ДИ [-34.8, -4.3], интервал исключает ноль.

openai:gpt-5.4-nano минус openai:gpt-6-luna, n=23 · -30.4 п.п., 95% ДИ [-47.8, -13.0], интервал исключает ноль.

Общие провалы на пересечении выборок · 0 из 23.



## T3

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| openai:gpt-5.4-mini | 28/31 | 90.3% | 856 |
| openai:gpt-6-luna | 28/31 | 90.3% | 917 |
| gigachat:GigaChat-2-Pro | 27/31 | 87.1% | 1229 |
| openai:gpt-5.4-nano | 24/31 | 77.4% | 748 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 23/31 | 74.2% | 24514 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 20/31 | 64.5% | 18482 |

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов openai:gpt-5.4-mini.

**openai:gpt-5.4-mini** · ast_reduction 0.386, ast_ted 7.097, codebleu 0.758, loc_reduction 0.528, pass_hard 0.889, tests_pass 0.935

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов gigachat:GigaChat-2-Pro.

**gigachat:GigaChat-2-Pro** · ast_reduction 0.345, ast_ted 12.258, codebleu 0.642, loc_reduction 0.480, pass_hard 0.778, tests_pass 0.935

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов openai:gpt-5.4-nano.

**openai:gpt-5.4-nano** · ast_reduction 0.265, ast_ted 13.065, codebleu 0.703, loc_reduction 0.459, pass_hard 0.667, tests_pass 0.968

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов openai:gpt-6-luna.

**openai:gpt-6-luna** · ast_reduction 0.346, ast_ted 10.194, codebleu 0.716, loc_reduction 0.493, pass_hard 0.889, tests_pass 1.000

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов Qwen2.5-Coder-0.5B-Instruct-Q4_K_M.

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · ast_reduction 0.326, ast_ted 14.484, codebleu 0.580, loc_reduction 0.444, pass_hard 0.556, tests_pass 0.871

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · ast_reduction 0.285, ast_ted 14.774, codebleu 0.639, loc_reduction 0.458, pass_hard 0.556, tests_pass 0.871

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=31 · -9.7 п.п., 95% ДИ [-25.8, +6.5], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=31 · -22.6 п.п., 95% ДИ [-38.7, -6.5], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=31 · -25.8 п.п., 95% ДИ [-41.9, -12.9], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=31 · -12.9 п.п., 95% ДИ [-29.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=31 · -25.8 п.п., 95% ДИ [-41.9, -12.9], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=31 · -12.9 п.п., 95% ДИ [-25.8, -3.2], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=31 · -16.1 п.п., 95% ДИ [-29.0, -3.2], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=31 · -3.2 п.п., 95% ДИ [-16.1, +9.7], интервал включает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=31 · -16.1 п.п., 95% ДИ [-29.0, -3.2], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-mini, n=31 · -3.2 п.п., 95% ДИ [-9.7, +0.0], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-nano, n=31 · +9.7 п.п., 95% ДИ [-3.2, +22.6], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-6-luna, n=31 · -3.2 п.п., 95% ДИ [-16.1, +6.5], интервал включает ноль.

openai:gpt-5.4-mini минус openai:gpt-5.4-nano, n=31 · +12.9 п.п., 95% ДИ [+3.2, +25.8], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-6-luna, n=31 · +0.0 п.п., 95% ДИ [-9.7, +9.7], интервал включает ноль.

openai:gpt-5.4-nano минус openai:gpt-6-luna, n=31 · -12.9 п.п., 95% ДИ [-25.8, -3.2], интервал исключает ноль.

Общие провалы на пересечении выборок · 2 из 31.
boilerplate class -> dataclass (1), loop with >= -> max over reversed (ties) (1)
T3-py-0018, T3-py-0023

## T4

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| openai:gpt-5.4-mini | 10/80 | 12.5% | 943 |
| openai:gpt-5.4-nano | 5/80 | 6.2% | 957 |
| gigachat:GigaChat-2-Pro | 0/80 | 0.0% | 1900 |
| openai:gpt-6-luna | 0/80 | 0.0% | 937 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 0/80 | 0.0% | 60502 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 0/80 | 0.0% | 79385 |

**openai:gpt-5.4-mini** · edge_precision 0.996, edge_recall 0.766, file_precision 0.953, file_recall 0.642

**gigachat:GigaChat-2-Pro** · edge_precision 0.986, edge_recall 0.762, file_precision 0.967, file_recall 0.452

**openai:gpt-5.4-nano** · edge_precision 1.000, edge_recall 0.953, file_precision 0.882, file_recall 0.588

**openai:gpt-6-luna** · edge_precision 0.925, edge_recall 0.305, file_precision 0.954, file_recall 0.782

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · edge_precision 0.113, edge_recall 0.123, file_precision 0.250, file_recall 0.608

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · edge_precision 0.341, edge_recall 0.502, file_precision 0.351, file_recall 0.850

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=80 · -12.5 п.п., 95% ДИ [-20.0, -6.2], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=80 · -6.2 п.п., 95% ДИ [-12.5, -1.2], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=80 · -12.5 п.п., 95% ДИ [-20.0, -6.2], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=80 · -6.2 п.п., 95% ДИ [-12.5, -1.2], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-mini, n=80 · -12.5 п.п., 95% ДИ [-20.0, -6.2], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-nano, n=80 · -6.2 п.п., 95% ДИ [-12.5, -1.2], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-6-luna, n=80 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

openai:gpt-5.4-mini минус openai:gpt-5.4-nano, n=80 · +6.2 п.п., 95% ДИ [-2.5, +15.0], интервал включает ноль.

openai:gpt-5.4-mini минус openai:gpt-6-luna, n=80 · +12.5 п.п., 95% ДИ [+6.2, +20.0], интервал исключает ноль.

openai:gpt-5.4-nano минус openai:gpt-6-luna, n=80 · +6.2 п.п., 95% ДИ [+1.2, +12.5], интервал исключает ноль.

Общие провалы на пересечении выборок · 65 из 80.
aliases (65)
T4-002, T4-003, T4-004, T4-005, T4-006, T4-008, T4-009, T4-010, T4-011, T4-012, T4-013, T4-014, T4-015, T4-016, T4-017, T4-018, T4-019, T4-020, T4-021, T4-023, T4-025, T4-027, T4-028, T4-029, T4-031, T4-032, T4-033, T4-035, T4-036, T4-037, T4-038, T4-039, T4-040, T4-041, T4-046, T4-047, T4-048, T4-049, T4-051, T4-052, T4-053, T4-054, T4-055, T4-057, T4-058, T4-059, T4-060, T4-061, T4-062, T4-063, T4-064, T4-065, T4-066, T4-067, T4-068, T4-069, T4-070, T4-071, T4-072, T4-073, T4-074, T4-075, T4-077, T4-078, T4-080

## T5

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| openai:gpt-5.4-mini | 14/25 | 56.0% | 1123 |
| gigachat:GigaChat-2-Pro | 14/25 | 56.0% | 1547 |
| openai:gpt-6-luna | 6/25 | 24.0% | 1201 |
| openai:gpt-5.4-nano | 0/25 | 0.0% | 1035 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 0/25 | 0.0% | 379265 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 0/25 | 0.0% | 20786 |

**openai:gpt-5.4-mini** · rouge_l 0.279, space_accuracy 0.920, time_accuracy 1.000

**gigachat:GigaChat-2-Pro** · rouge_l 0.288, space_accuracy 0.800, time_accuracy 0.920

**openai:gpt-5.4-nano** · rouge_l 0.235, space_accuracy 0.040, time_accuracy 0.120

**openai:gpt-6-luna** · rouge_l 0.360, space_accuracy 0.320, time_accuracy 0.920

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · rouge_l 0.000, space_accuracy 0.000, time_accuracy 0.000

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · rouge_l 0.115, space_accuracy 0.080, time_accuracy 0.040

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=25 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=25 · -56.0 п.п., 95% ДИ [-76.0, -36.0], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=25 · -56.0 п.п., 95% ДИ [-76.0, -36.0], интервал исключает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=25 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=25 · -24.0 п.п., 95% ДИ [-40.0, -8.0], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=25 · -56.0 п.п., 95% ДИ [-76.0, -36.0], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-mini, n=25 · -56.0 п.п., 95% ДИ [-76.0, -36.0], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-5.4-nano, n=25 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус openai:gpt-6-luna, n=25 · -24.0 п.п., 95% ДИ [-40.0, -8.0], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-mini, n=25 · +0.0 п.п., 95% ДИ [-24.0, +28.0], интервал включает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-5.4-nano, n=25 · +56.0 п.п., 95% ДИ [+36.0, +76.0], интервал исключает ноль.

gigachat:GigaChat-2-Pro минус openai:gpt-6-luna, n=25 · +32.0 п.п., 95% ДИ [+8.0, +56.0], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-5.4-nano, n=25 · +56.0 п.п., 95% ДИ [+36.0, +76.0], интервал исключает ноль.

openai:gpt-5.4-mini минус openai:gpt-6-luna, n=25 · +32.0 п.п., 95% ДИ [+4.0, +60.0], интервал исключает ноль.

openai:gpt-5.4-nano минус openai:gpt-6-luna, n=25 · -24.0 п.п., 95% ДИ [-40.0, -8.0], интервал исключает ноль.

Общие провалы на пересечении выборок · 5 из 25.
algorithms (5)
T5-005, T5-006, T5-008, T5-012, T5-013

## Токены и расходы

Только фактический объём измеренной выборки. Пропущенные тарифы или токены обозначены как н/д.

- openai:gpt-5.4-mini · 500 ответов, токены 100740 входных и 16494 выходных, стоимость USD 0.149778, за млн токенов [вход, выход, при наличии кеш] [0.75, 4.5, 0.075].
- gigachat:GigaChat-2-Pro · 500 ответов, токены 104484 входных и 18902 выходных, стоимость н/д.
- openai:gpt-5.4-nano · 500 ответов, токены 100740 входных и 17546 выходных, стоимость USD 0.042080, за млн токенов [вход, выход, при наличии кеш] [0.2, 1.25, 0.02].
- openai:gpt-6-luna · 500 ответов, токены 100740 входных и 13177 выходных, стоимость USD 0.016663, за млн токенов [вход, выход, при наличии кеш] [0.1, 0.5, 0.01].
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · 500 ответов, токены 102878 входных и 51881 выходных, стоимость н/д.
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · 500 ответов, токены 102878 входных и 65859 выходных, стоимость н/д.

## Итог на полном наборе

Зачёт считается отдельно для каждого задания. Среднее по пяти модулям даёт им одинаковый вес. В общей доле каждое задание имеет один голос.

| Модель | Пройдено | Доля | Среднее по модулям |
|---|---:|---:|---:|
| openai:gpt-5.4-mini | 392/500 | 78.40% | 67.11% |
| openai:gpt-6-luna | 386/500 | 77.20% | 62.16% |
| openai:gpt-5.4-nano | 334/500 | 66.80% | 47.60% |
| gigachat:GigaChat-2-Pro | 252/500 | 50.40% | 53.97% |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 36/500 | 7.20% | 17.22% |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 22/500 | 4.40% | 13.02% |

### Парные различия

Интервалы относятся к отдельным парам. Поправка за множественные сравнения не применялась. Повторяющиеся шаблоны могут занижать разброс.

- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M − Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · -2.80 п.п. · 95% ДИ [-4.80, -1.00] · интервал не содержит ноль
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M − gigachat:GigaChat-2-Pro · -46.00 п.п. · 95% ДИ [-50.60, -41.60] · интервал не содержит ноль
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M − openai:gpt-5.4-mini · -74.00 п.п. · 95% ДИ [-77.80, -70.20] · интервал не содержит ноль
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M − openai:gpt-5.4-nano · -62.40 п.п. · 95% ДИ [-66.60, -58.00] · интервал не содержит ноль
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M − openai:gpt-6-luna · -72.80 п.п. · 95% ДИ [-76.80, -69.00] · интервал не содержит ноль
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M − gigachat:GigaChat-2-Pro · -43.20 п.п. · 95% ДИ [-48.00, -38.40] · интервал не содержит ноль
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M − openai:gpt-5.4-mini · -71.20 п.п. · 95% ДИ [-75.00, -67.20] · интервал не содержит ноль
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M − openai:gpt-5.4-nano · -59.60 п.п. · 95% ДИ [-64.00, -55.20] · интервал не содержит ноль
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M − openai:gpt-6-luna · -70.00 п.п. · 95% ДИ [-74.00, -66.00] · интервал не содержит ноль
- gigachat:GigaChat-2-Pro − openai:gpt-5.4-mini · -28.00 п.п. · 95% ДИ [-32.20, -23.60] · интервал не содержит ноль
- gigachat:GigaChat-2-Pro − openai:gpt-5.4-nano · -16.40 п.п. · 95% ДИ [-21.60, -11.20] · интервал не содержит ноль
- gigachat:GigaChat-2-Pro − openai:gpt-6-luna · -26.80 п.п. · 95% ДИ [-31.20, -22.40] · интервал не содержит ноль
- openai:gpt-5.4-mini − openai:gpt-5.4-nano · +11.60 п.п. · 95% ДИ [+8.20, +15.20] · интервал не содержит ноль
- openai:gpt-5.4-mini − openai:gpt-6-luna · +1.20 п.п. · 95% ДИ [-1.60, +4.00] · различие не подтверждено
- openai:gpt-5.4-nano − openai:gpt-6-luna · -10.40 п.п. · 95% ДИ [-13.60, -7.60] · интервал не содержит ноль

### Общие ошибки

Подсчёт относится только к перечисленным моделям. Ошибка формата тоже может привести к незачёту.

| Модуль и категория | Общих ошибок | Всего | Доля |
|---|---:|---:|---:|
| T4 · aliases | 65 | 78 | 83.3% |
| T5 · algorithms | 5 | 25 | 20.0% |
| T1 · E501 | 2 | 2 | 100.0% |
| T1 · ZeroDivisionError | 2 | 2 | 100.0% |
| T1 · TypeError | 1 | 6 | 16.7% |
| T1 · bare-except | 1 | 3 | 33.3% |
| T1 · TabError | 1 | 1 | 100.0% |
| T3 · boilerplate class -> dataclass | 1 | 1 | 100.0% |
| T3 · loop with >= -> max over reversed (ties) | 1 | 1 | 100.0% |

У локальных моделей измерено время от начала обработки группы до завершения каждого ответа. У облачных учитывается одиночный запрос. Эти времена нельзя ранжировать вместе.
