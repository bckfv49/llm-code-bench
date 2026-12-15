# Сравнение моделей по метрикам задания

У каждого модуля свои показатели. Одна строка содержит результаты одной модели. Метрики приведены по шкале от 0 до 1. Время указано в миллисекундах.

## T1 · Исправление ошибок

| Модель | Ответы | Exact Match | Classification Accuracy | Среднее время, мс |
|---|---:|---:|---:|---:|
| openai:gpt-6-luna | 341/341 | 0,9677 | 0,9971 | 1059.1 |
| openai:gpt-5.4-mini | 341/341 | 0,9531 | 0,9853 | 822.0 |
| openai:gpt-5.4-nano | 341/341 | 0,8798 | 0,9355 | 756.3 |
| gigachat:GigaChat-2-Pro | 341/341 | 0,8592 | 0,6657 | 897.6 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 341/341 | 0,0587 | 0,4076 | 62697.7 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 341/341 | 0,0235 | 0,3372 | 31970.1 |

### Парный bootstrap

Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.

| Метрика | A | B | Общих заданий | Разность | 95% интервал |
|---|---|---|---:|---:|---:|
| Exact Match | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 341 | -0,0352 | [-0,0616, -0,0117] |
| Exact Match | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 341 | -0,8358 | [-0,8768, -0,7947] |
| Exact Match | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 341 | -0,9296 | [-0,9560, -0,9003] |
| Exact Match | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 341 | -0,8563 | [-0,8915, -0,8182] |
| Exact Match | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 341 | -0,9443 | [-0,9677, -0,9208] |
| Exact Match | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 341 | -0,8006 | [-0,8446, -0,7537] |
| Exact Match | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 341 | -0,8944 | [-0,9267, -0,8622] |
| Exact Match | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 341 | -0,8211 | [-0,8592, -0,7801] |
| Exact Match | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 341 | -0,9091 | [-0,9384, -0,8768] |
| Exact Match | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 341 | -0,0938 | [-0,1290, -0,0587] |
| Exact Match | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 341 | -0,0205 | [-0,0674, 0,0235] |
| Exact Match | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 341 | -0,1085 | [-0,1496, -0,0704] |
| Exact Match | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 341 | 0,0733 | [0,0381, 0,1085] |
| Exact Match | openai:gpt-5.4-mini | openai:gpt-6-luna | 341 | -0,0147 | [-0,0381, 0,0059] |
| Exact Match | openai:gpt-5.4-nano | openai:gpt-6-luna | 341 | -0,0880 | [-0,1202, -0,0587] |
| Classification Accuracy | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 341 | -0,0704 | [-0,1349, -0,0029] |
| Classification Accuracy | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 341 | -0,3284 | [-0,4194, -0,2287] |
| Classification Accuracy | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 341 | -0,6481 | [-0,7009, -0,5953] |
| Classification Accuracy | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 341 | -0,5982 | [-0,6510, -0,5425] |
| Classification Accuracy | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 341 | -0,6598 | [-0,7097, -0,6070] |
| Classification Accuracy | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 341 | -0,2581 | [-0,3343, -0,1818] |
| Classification Accuracy | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 341 | -0,5777 | [-0,6305, -0,5279] |
| Classification Accuracy | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 341 | -0,5279 | [-0,5836, -0,4751] |
| Classification Accuracy | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 341 | -0,5894 | [-0,6422, -0,5396] |
| Classification Accuracy | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 341 | -0,3196 | [-0,3724, -0,2698] |
| Classification Accuracy | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 341 | -0,2698 | [-0,3284, -0,2141] |
| Classification Accuracy | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 341 | -0,3314 | [-0,3812, -0,2815] |
| Classification Accuracy | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 341 | 0,0499 | [0,0235, 0,0762] |
| Classification Accuracy | openai:gpt-5.4-mini | openai:gpt-6-luna | 341 | -0,0117 | [-0,0235, -0,0029] |
| Classification Accuracy | openai:gpt-5.4-nano | openai:gpt-6-luna | 341 | -0,0616 | [-0,0880, -0,0381] |

## T2 · Поиск дефектов

| Модель | Ответы | Precision строк | Recall строк | Macro-F1 по CWE | Среднее время, мс |
|---|---:|---:|---:|---:|---:|
| gigachat:GigaChat-2-Pro | 23/23 | 0,9130 | 0,9348 | 0,5611 | 1145.9 |
| openai:gpt-6-luna | 23/23 | 0,9130 | 1,0000 | 1,0000 | 913.0 |
| openai:gpt-5.4-mini | 23/23 | 0,7428 | 1,0000 | 1,0000 | 965.5 |
| openai:gpt-5.4-nano | 23/23 | 0,7246 | 0,9130 | 0,8733 | 808.2 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 23/23 | 0,2971 | 0,6522 | 0,0084 | 28403.0 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 23/23 | 0,1411 | 0,6739 | 0,0091 | 24842.4 |

Precision и Recall усреднены по заданиям. Для классификации сначала считается F1 для каждого класса CWE, затем среднее по классам. Причины дефектов сохранены в ответах для разбора.

### Парный bootstrap

Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.

| Метрика | A | B | Общих заданий | Разность | 95% интервал |
|---|---|---|---:|---:|---:|
| Precision строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 23 | -0,1560 | [-0,2636, -0,0535] |
| Precision строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,7719 | [-0,8731, -0,6484] |
| Precision строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,6016 | [-0,7339, -0,4758] |
| Precision строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,5835 | [-0,7321, -0,4264] |
| Precision строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,7719 | [-0,8596, -0,6703] |
| Precision строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,6159 | [-0,7536, -0,4710] |
| Precision строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,4457 | [-0,5797, -0,3116] |
| Precision строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,4275 | [-0,5797, -0,2826] |
| Precision строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,6159 | [-0,7319, -0,5000] |
| Precision строк | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 23 | 0,1703 | [0,0471, 0,3007] |
| Precision строк | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 23 | 0,1884 | [0,0507, 0,3406] |
| Precision строк | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 23 | 0,0000 | [-0,1304, 0,1087] |
| Precision строк | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 23 | 0,0181 | [-0,0616, 0,1014] |
| Precision строк | openai:gpt-5.4-mini | openai:gpt-6-luna | 23 | -0,1703 | [-0,3080, -0,0399] |
| Precision строк | openai:gpt-5.4-nano | openai:gpt-6-luna | 23 | -0,1884 | [-0,3116, -0,0652] |
| Recall строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 23 | 0,0217 | [-0,2391, 0,2826] |
| Recall строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,2609 | [-0,4783, -0,0435] |
| Recall строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,3261 | [-0,5217, -0,1522] |
| Recall строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,2391 | [-0,4783, 0,0000] |
| Recall строк | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,3261 | [-0,5217, -0,1522] |
| Recall строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,2826 | [-0,5217, -0,0435] |
| Recall строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,3478 | [-0,5652, -0,1739] |
| Recall строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,2609 | [-0,4783, -0,0435] |
| Recall строк | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,3478 | [-0,5652, -0,1739] |
| Recall строк | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 23 | -0,0652 | [-0,1739, 0,0000] |
| Recall строк | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 23 | 0,0217 | [-0,1304, 0,1739] |
| Recall строк | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 23 | -0,0652 | [-0,1739, 0,0000] |
| Recall строк | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 23 | 0,0870 | [0,0000, 0,2174] |
| Recall строк | openai:gpt-5.4-mini | openai:gpt-6-luna | 23 | 0,0000 | [0,0000, 0,0000] |
| Recall строк | openai:gpt-5.4-nano | openai:gpt-6-luna | 23 | -0,0870 | [-0,2174, 0,0000] |
| Macro-F1 по CWE | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 23 | 0,0007 | [-0,0008, 0,0034] |
| Macro-F1 по CWE | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,5520 | [-0,7714, -0,3979] |
| Macro-F1 по CWE | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,9909 | [-1,0000, -0,9684] |
| Macro-F1 по CWE | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,8642 | [-0,9933, -0,7220] |
| Macro-F1 по CWE | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,9909 | [-1,0000, -0,9684] |
| Macro-F1 по CWE | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 23 | -0,5527 | [-0,7718, -0,3984] |
| Macro-F1 по CWE | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 23 | -0,9916 | [-1,0000, -0,9702] |
| Macro-F1 по CWE | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 23 | -0,8649 | [-0,9936, -0,7222] |
| Macro-F1 по CWE | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 23 | -0,9916 | [-1,0000, -0,9702] |
| Macro-F1 по CWE | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 23 | -0,4389 | [-0,5882, -0,2188] |
| Macro-F1 по CWE | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 23 | -0,3122 | [-0,4912, -0,0505] |
| Macro-F1 по CWE | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 23 | -0,4389 | [-0,5882, -0,2188] |
| Macro-F1 по CWE | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 23 | 0,1267 | [0,0000, 0,2619] |
| Macro-F1 по CWE | openai:gpt-5.4-mini | openai:gpt-6-luna | 23 | 0,0000 | [0,0000, 0,0000] |
| Macro-F1 по CWE | openai:gpt-5.4-nano | openai:gpt-6-luna | 23 | -0,1267 | [-0,2619, 0,0000] |

## T3 · Рефакторинг

| Модель | Ответы | Тесты и упрощение | Среднее время, мс |
|---|---:|---:|---:|
| gigachat:GigaChat-2-Pro | 31/31 | 0,9355 | 1228.6 |
| openai:gpt-5.4-mini | 31/31 | 0,9032 | 856.2 |
| openai:gpt-6-luna | 31/31 | 0,9032 | 916.8 |
| openai:gpt-5.4-nano | 31/31 | 0,8710 | 747.5 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 31/31 | 0,7419 | 24514.4 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 31/31 | 0,6452 | 18482.2 |

Зачёт требует прохождения тестов и уменьшения числа строк или числа узлов AST. CodeBLEU и расстояние редактирования дерева рассчитаны отдельно по разбираемым решениям.

| Модель | Тесты | Зачёт | CodeBLEU | Tree Edit Distance | Сравнено |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 27 | 20 | 0,5797 | 14,4839 | 31/31 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 27 | 23 | 0,6391 | 14,7742 | 31/31 |
| gigachat:GigaChat-2-Pro | 29 | 29 | 0,6419 | 12,2581 | 31/31 |
| openai:gpt-5.4-mini | 29 | 28 | 0,7585 | 7,0968 | 31/31 |
| openai:gpt-5.4-nano | 30 | 27 | 0,7028 | 13,0645 | 31/31 |
| openai:gpt-6-luna | 31 | 28 | 0,7157 | 10,1935 | 31/31 |

### Парный bootstrap

Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.

| Метрика | A | B | Общих заданий | Разность | 95% интервал |
|---|---|---|---:|---:|---:|
| Тесты и упрощение | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 31 | -0,0968 | [-0,2581, 0,0645] |
| Тесты и упрощение | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 31 | -0,2903 | [-0,4516, -0,1290] |
| Тесты и упрощение | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 31 | -0,2581 | [-0,4194, -0,1290] |
| Тесты и упрощение | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 31 | -0,2258 | [-0,3871, -0,0968] |
| Тесты и упрощение | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 31 | -0,2581 | [-0,4194, -0,1290] |
| Тесты и упрощение | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 31 | -0,1935 | [-0,3548, -0,0645] |
| Тесты и упрощение | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 31 | -0,1613 | [-0,2903, -0,0323] |
| Тесты и упрощение | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 31 | -0,1290 | [-0,2581, -0,0323] |
| Тесты и упрощение | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 31 | -0,1613 | [-0,2903, -0,0323] |
| Тесты и упрощение | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 31 | 0,0323 | [0,0000, 0,0968] |
| Тесты и упрощение | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 31 | 0,0645 | [0,0000, 0,1613] |
| Тесты и упрощение | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 31 | 0,0323 | [-0,0645, 0,1290] |
| Тесты и упрощение | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 31 | 0,0323 | [0,0000, 0,0968] |
| Тесты и упрощение | openai:gpt-5.4-mini | openai:gpt-6-luna | 31 | 0,0000 | [-0,0968, 0,0968] |
| Тесты и упрощение | openai:gpt-5.4-nano | openai:gpt-6-luna | 31 | -0,0323 | [-0,1290, 0,0645] |

## T4 · Зависимости

| Модель | Ответы | Recall файлов | Среднее время, мс |
|---|---:|---:|---:|
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 80/80 | 0,9667 | 79385.0 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 80/80 | 0,9402 | 60502.3 |
| openai:gpt-6-luna | 80/80 | 0,7817 | 936.8 |
| openai:gpt-5.4-mini | 80/80 | 0,6417 | 943.0 |
| openai:gpt-5.4-nano | 80/80 | 0,5883 | 957.4 |
| gigachat:GigaChat-2-Pro | 80/80 | 0,4519 | 1900.2 |

Для каждого примера делим число найденных затронутых файлов на число затронутых файлов в эталоне. Затем берём среднее по примерам. Лишние названия файлов не уменьшают Recall. Полностью записанный список файлов учитывается и при обрыве графа.

| Модель | Названы все файлы проекта | Полный список и оборванный граф |
|---|---:|---:|
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 53/80 | 28/80 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 71/80 | 6/80 |
| gigachat:GigaChat-2-Pro | 2/80 | 0/80 |
| openai:gpt-5.4-mini | 0/80 | 0/80 |
| openai:gpt-5.4-nano | 4/80 | 0/80 |
| openai:gpt-6-luna | 0/80 | 0/80 |

### Парный bootstrap

Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.

| Метрика | A | B | Общих заданий | Разность | 95% интервал |
|---|---|---|---:|---:|---:|
| Recall файлов | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 80 | -0,0265 | [-0,0573, 0,0017] |
| Recall файлов | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 80 | 0,4883 | [0,4338, 0,5394] |
| Recall файлов | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 80 | 0,2985 | [0,2238, 0,3683] |
| Recall файлов | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 80 | 0,3519 | [0,2762, 0,4260] |
| Recall файлов | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 80 | 0,1585 | [0,0846, 0,2352] |
| Recall файлов | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 80 | 0,5148 | [0,4642, 0,5637] |
| Recall файлов | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 80 | 0,3250 | [0,2500, 0,3969] |
| Recall файлов | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 80 | 0,3783 | [0,3037, 0,4508] |
| Recall файлов | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 80 | 0,1850 | [0,1167, 0,2562] |
| Recall файлов | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 80 | -0,1898 | [-0,2642, -0,1169] |
| Recall файлов | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 80 | -0,1365 | [-0,2188, -0,0521] |
| Recall файлов | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 80 | -0,3298 | [-0,4121, -0,2433] |
| Recall файлов | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 80 | 0,0533 | [-0,0473, 0,1540] |
| Recall файлов | openai:gpt-5.4-mini | openai:gpt-6-luna | 80 | -0,1400 | [-0,2313, -0,0404] |
| Recall файлов | openai:gpt-5.4-nano | openai:gpt-6-luna | 80 | -0,1933 | [-0,2802, -0,1042] |

## T5 · Объяснение алгоритмов

| Модель | Ответы | ROUGE-L | Среднее время, мс |
|---|---:|---:|---:|
| openai:gpt-6-luna | 25/25 | 0,3604 | 1201.3 |
| gigachat:GigaChat-2-Pro | 25/25 | 0,2881 | 1547.1 |
| openai:gpt-5.4-mini | 25/25 | 0,2789 | 1123.4 |
| openai:gpt-5.4-nano | 25/25 | 0,2395 | 1034.9 |
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 25/25 | 0,1332 | 379264.8 |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 25/25 | 0,1269 | 20786.0 |

ROUGE-L сравнивает раздел SUMMARY с эталоном. Разметка Markdown и переносы между полями допустимы. Оценки времени и памяти сохранены для сопоставления с эталоном. Бинарный порог отсутствует.

### Парный bootstrap

Сравниваем A − B на одних и тех же заданиях. Для каждого показателя выполнено 5 000 повторов с возвращением. Интервал от 2,5-го до 97,5-го процентиля приведён без поправки за множественные сравнения. Если он содержит ноль, различие не подтверждено. Повторяющиеся шаблоны могут сужать интервал.

| Метрика | A | B | Общих заданий | Разность | 95% интервал |
|---|---|---|---:|---:|---:|
| ROUGE-L | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 25 | 0,0063 | [-0,0216, 0,0346] |
| ROUGE-L | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 25 | -0,1549 | [-0,1895, -0,1200] |
| ROUGE-L | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 25 | -0,1457 | [-0,1866, -0,1047] |
| ROUGE-L | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 25 | -0,1063 | [-0,1525, -0,0614] |
| ROUGE-L | Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 25 | -0,2272 | [-0,2860, -0,1682] |
| ROUGE-L | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | gigachat:GigaChat-2-Pro | 25 | -0,1612 | [-0,1909, -0,1332] |
| ROUGE-L | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-mini | 25 | -0,1520 | [-0,1847, -0,1180] |
| ROUGE-L | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-5.4-nano | 25 | -0,1126 | [-0,1518, -0,0730] |
| ROUGE-L | Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | openai:gpt-6-luna | 25 | -0,2335 | [-0,2826, -0,1824] |
| ROUGE-L | gigachat:GigaChat-2-Pro | openai:gpt-5.4-mini | 25 | 0,0092 | [-0,0256, 0,0488] |
| ROUGE-L | gigachat:GigaChat-2-Pro | openai:gpt-5.4-nano | 25 | 0,0487 | [0,0080, 0,0896] |
| ROUGE-L | gigachat:GigaChat-2-Pro | openai:gpt-6-luna | 25 | -0,0723 | [-0,1206, -0,0185] |
| ROUGE-L | openai:gpt-5.4-mini | openai:gpt-5.4-nano | 25 | 0,0395 | [0,0049, 0,0738] |
| ROUGE-L | openai:gpt-5.4-mini | openai:gpt-6-luna | 25 | -0,0815 | [-0,1260, -0,0341] |
| ROUGE-L | openai:gpt-5.4-nano | openai:gpt-6-luna | 25 | -0,1209 | [-0,1778, -0,0670] |

## Общие ошибки

Отмечены конкретные расхождения с эталоном у всех сравниваемых моделей модуля. Один пример может входить в несколько категорий. Расхождение в написании ответа также может повлиять на результат.

### T1 · Правка отличается от эталона · 6 из 341

E501 (2), ZeroDivisionError (2), TypeError (1), bare-except (1)

T1-py-0005, T1-py-0009, T1-py-0022, T1-py-0025, T1-py-0031, T1-py-0032

### T1 · Неверный тип ошибки · 1 из 341

TabError (1)

T1-py-0035

### T3 · Не выполнено условие рефакторинга · 1 из 31

loop with >= -> max over reversed (ties) (1)

T3-py-0023

## Токены и расходы

Ставки приведены в USD за 1 млн токенов. У GigaChat показан сценарий бесплатной квоты при её наличии. Фактический тариф аккаунта неизвестен. Для локальных моделей стоимость оборудования не учитывается. Задержка Qwen включает обработку группы заданий и несопоставима с временем одного запроса к API.

| Модель | Ответы | Вход | Выход | USD за млн, вход / выход / кеш | USD по токенам |
|---|---:|---:|---:|---|---:|
| Qwen2.5-Coder-0.5B-Instruct-Q4_K_M | 500 | 102878 | 51881 | Локально | Локально |
| Qwen2.5-Coder-1.5B-Instruct-Q4_K_M | 500 | 102878 | 65859 | Локально | Локально |
| gigachat:GigaChat-2-Pro | 500 | 104484 | 18902 | 0 в квоте | 0 в квоте |
| openai:gpt-5.4-mini | 500 | 100740 | 16494 | 0.75 / 4.5 / 0.075 | 0.1497780 |
| openai:gpt-5.4-nano | 500 | 100740 | 17546 | 0.2 / 1.25 / 0.02 | 0.0420805 |
| openai:gpt-6-luna | 500 | 100740 | 13177 | 0.1 / 0.5 / 0.01 | 0.0166625 |
