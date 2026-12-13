# Release checks · Проверки версии 1.1

[Run evidence / Сведения о запусках](evidence.json) · [Test cases / Испытания](design.md#L44) · [Protocol / Протокол](protocol.md)

## Reproduction on Windows x64

The first study used the [original freeze](freeze.json). After the [report revision](revision.md), predictions were checked against that record and [frozen again](freeze-1.1.json) before comparison. The first and revised runs have identical scores, group cells and numeric results. Each version was also run in a separate local Git clone using a second environment with the pinned dependencies. Each replay matched its reference byte for byte on scores, cells, results and full HTML. This is a same-machine repeat, without external review or timestamp certification.

| Software 1.1 / Этап | Seconds / с | Peak process MiB / Пик МиБ | Minimum free MiB / Минимум свободно МиБ |
|---|---:|---:|---:|
| Check / Проверка | 29.750 | 1020.55 | 4069.91 |
| Rank including checks / Списки с проверкой | 109.063 | 1915.97 | 3947.88 |
| Evaluate / Сравнение | 13.594 | 248.98 | 5149.37 |

Single runs with two threads. Times exclude process startup and imports before run tracking. Free disk change includes other activity. [Measurement notes](decisions.md). These are observations on this host. They give no speed guarantee.

- [Mathematics](../tests/test_math.py) checks hand calculations, 256 completions of the missing outcomes, 24 allowable assignments on a separate fixture, reversal, edge budgets and abstention.
- [Inputs and outputs](../tests/test_checks.py) cover malformed data, tied scores, hidden test fields, altered outputs and interruptions. A temporary copy of the real archive with one byte changed was also rejected. All ten automated test methods passed. The [independent calculation](../voucher_switch/audit.py) reconstructed estimates, variances, bounds, contributions and decisions for the 63 rows using grouped counts.
- Offline Chrome 158 checked the demo, full report and aggregate export in English and Russian. Language switching, filters, disclosure controls and a 375-pixel viewport were exercised. An external reader has not evaluated comprehension.
- Among 168 detailed cells the smallest contained 102 records and the smallest positive count was six. To reduce disclosure risk, the public HTML excludes the detailed table. Individual predictions, identifiers and the original archive are excluded. This is a scope restriction, without a formal anonymity guarantee.

## Повторение на 64-разрядной Windows

В первом исследовании использован [исходный файл фиксации](freeze.json). После [редактирования отчёта](revision.md) прогнозы сверены с первой версией и [зафиксированы повторно](freeze-1.1.json) до сравнения. Прогнозы, группы и числовые итоги обеих версий совпали. Каждая версия повторена в отдельной локальной копии во второй среде с закреплёнными версиями библиотек. Для каждой версии совпали до байта прогнозы, группы, результаты и полная страница отчёта. Это повторение на одном компьютере. Внешней проверки и независимого удостоверения времени не было.

Таблица выше содержит замеры отдельных запусков с двумя потоками. Время не включает запуск процесса и загрузку библиотек до начала измерения. На свободное место влияют другие процессы. Эти замеры не гарантируют скорость на другом оборудовании. [Условия измерения](decisions.md).

- [Проверены](../tests/test_math.py) контрольные расчёты, 256 вариантов неизвестных откликов, 24 возможных назначения в отдельном примере, обмен списков, крайние лимиты и отказ от вывода.
- [Испытания входов и результатов](../tests/test_checks.py) охватили ошибки таблиц, равенство оценок, недоступность проверочных ответов для моделей, повреждение результатов и прерывание. Программа также отклонила временную копию реального архива с изменённым байтом. Все десять автоматических проверок пройдены. [Отдельный расчёт](../voucher_switch/audit.py) по числам для групп подтвердил оценки, разброс, пределы, вклады и выводы для всех 63 строк.
- В Chrome 158 без сети проверены демонстрация, полный и сводный отчёты на двух языках, смена языка, фильтры, раскрытие таблиц и ширина экрана 375 пикселей. Сторонний читатель понятность не проверял.
- В 168 подробных группах минимальный размер составил 102 записи, минимальное число положительных откликов — шесть. Чтобы ограничить раскрытие информации, подробная таблица исключена из публичного примера. Индивидуальные прогнозы, ключи записей и исходный архив остаются локальными. Формальная анонимность не гарантируется.
