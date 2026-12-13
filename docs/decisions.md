# Implementation decisions · Решения до сравнения

13 Dec 2026 · [Protocol §§2–6](protocol.md#L15) · [Acceptance criteria](design.md#L44).

- The three primary comparisons at 10% use simultaneous intervals separately in S0 and S1. Both extra 10% runs and individual requests are descriptive. No tuning on test outcomes.
- The precondition for considering another trial includes all four U wins, no negative U−P estimate in either extra 10% run under S0 or S1, and completed checks. An unavailable comparison prevents a recommendation. A zero estimate is not a reversal. S2 reports bounds only, including [0,0] for equal lists.
- Training uses two threads. The smaller pilot reads train and fits on its first 50,000 rows. Scores contain a separate order for the reduced population. A local Git commit records the rank manifest and score digests before comparison. No external timestamp or independent registration is claimed.
- Compute diagnostics use process peak working set and 0.2 s samples of available RAM and free disk space. Disk changes include other processes. The guard requests an interrupt below 2 GiB and cannot preempt every native allocation.

13 декабря 2026 года. [Протокол, §§ 2–6](protocol.md#L15). [Критерии проверки](design.md#L44).

- Для трёх основных сравнений при 10% интервалы рассчитываются совместно внутри каждого сценария S0 и S1. Оба дополнительных опыта при 10% и отдельные запросы описательные. Подбора по откликам проверочной части нет.
- Для предложения нового опыта нужны четыре выигрыша U, отсутствие отрицательной оценки U−P в обоих дополнительных опытах при 10% в S0 и S1 и завершённые проверки. Недоступное сравнение исключает рекомендацию. Ноль не считается обратным знаком. S2 даёт только пределы, при совпадении списков [0,0].
- Обучение использует два потока. Пробный запуск читает обучающую таблицу и обучает на первых 50 000 строках. Для сокращённой совокупности сохраняется отдельный порядок. До сравнения в локальной истории сохраняются контрольные суммы прогнозов и описания запуска. Внешней регистрации времени нет.
- Измеряем максимум памяти процесса и с шагом 0,2 с свободную память и место на диске. На диск влияют другие процессы. При запасе менее 2 ГиБ запрашивается прерывание. Некоторые операции библиотек нельзя прервать немедленно.
