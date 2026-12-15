# Сравнение моделей

Сводка по отдельным модулям. Доля успехов учитывает все ответы, включая неверный формат.
Пары сравниваются только по общим ID. Парный bootstrap, 5 000 выборок, 95% интервал в процентных пунктах. Малые выборки и связанные примеры ограничивают выводы.

Архивный пилот. У GigaChat и Qwen различались шаблоны диалога, параметры генерации и оборудование. Интервалы показывают разброс по примерам, а не превосходство при равных условиях.

В T1 заново проверяем сохранённые ответы. Для успеха нужны и верный тип, и точное исправление. Прежняя оценка допускала совпадение структуры или только типа для неоднозначных задач.

## T1

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| gigachat:GigaChat-2-Pro | 29/41 | 70.7% | 1537 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 0/41 | 0.0% | 871 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 0/41 | 0.0% | 1750 |

gigachat:GigaChat-2-Pro · python · 29/41

**gigachat:GigaChat-2-Pro** · ast_match 0.900, exact_match 0.805, fix_similarity 0.915, pass_hard 0.625, type_accuracy 0.829

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · python · 0/41

**Qwen2.5-Coder-0.5B-Instruct-Q4_K_M** · ast_match 0.098, exact_match 0.098, fix_similarity 0.098, pass_hard 0.000, type_accuracy 0.073

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · python · 0/41

**Qwen2.5-Coder-1.5B-Instruct-Q4_K_M** · ast_match 0.098, exact_match 0.098, fix_similarity 0.098, pass_hard 0.000, type_accuracy 0.146

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус Qwen2.5-Coder-1.5B-Instruct-Q4_K_M, n=41 · +0.0 п.п., 95% ДИ [+0.0, +0.0], интервал включает ноль.

Qwen2.5-Coder-0.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=41 · -70.7 п.п., 95% ДИ [-82.9, -56.1], интервал исключает ноль.

Qwen2.5-Coder-1.5B-Instruct-Q4_K_M минус gigachat:GigaChat-2-Pro, n=41 · -70.7 п.п., 95% ДИ [-82.9, -56.1], интервал исключает ноль.

Общие провалы на пересечении выборок · 12 из 41.
E501 (2), TypeError (2), ZeroDivisionError (2), unused-import (2), IndentationError (1), TabError (1), implicit-str-concat (1), IndexError (1)
T1-py-0005, T1-py-0006, T1-py-0009, T1-py-0018, T1-py-0019, T1-py-0021, T1-py-0024, T1-py-0031, T1-py-0032, T1-py-0035, T1-py-0038, T1-py-0039

## T2

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| gigachat:GigaChat-2-Pro | 18/23 | 78.3% | 991 |

**gigachat:GigaChat-2-Pro** · cwe_accuracy 0.783, cwe_macro_f1 0.679, line_f1 0.913, line_precision 0.913, line_recall 0.935

## T3

| Модель | Пройдено | Доля | Среднее, мс |
|---|---:|---:|---:|
| gigachat:GigaChat-2-Pro | 27/31 | 87.1% | 1160 |

CodeBLEU и расстояние между деревьями AST рассчитаны для 31 из 31 ответов gigachat:GigaChat-2-Pro.

**gigachat:GigaChat-2-Pro** · ast_reduction 0.348, ast_ted 11.484, codebleu 0.665, loc_reduction 0.484, pass_hard 0.667, tests_pass 0.903

## Токены и расходы

Только фактический объём измеренной выборки. Пропущенные тарифы или токены обозначены как н/д.

- gigachat:GigaChat-2-Pro · 95 ответов, токены н/д, стоимость н/д.
- Qwen2.5-Coder-0.5B-Instruct-Q4_K_M · 41 ответов, токены 8215 входных и 603 выходных, стоимость н/д.
- Qwen2.5-Coder-1.5B-Instruct-Q4_K_M · 41 ответов, токены 8215 входных и 330 выходных, стоимость н/д.
