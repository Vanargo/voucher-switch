"""Self-contained, bilingual view generated only from audited summary tables."""
from .core import summary

STYLE = """
*{box-sizing:border-box}body{margin:auto;max-width:1120px;padding:24px;color:#162c38;
background:#f4f6f4;font:16px/1.5 system-ui,sans-serif}
header,.row{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header{border-bottom:1px solid #bdcbc6;padding-bottom:15px;letter-spacing:1px}
h1{font-size:clamp(24px,4vw,36px);line-height:1.15;max-width:850px}
article{background:#123a42;color:white;padding:22px;border-radius:12px}
article b{display:block;color:#9be2c4;font-size:26px;font-variant-numeric:tabular-nums}
aside,details{padding:16px;background:white;border-radius:10px;margin:16px 0}
summary{font-weight:bold;cursor:pointer}select,button{background:white;border:1px solid #96ada7;
padding:8px 14px;border-radius:6px;color:#123a42;font:inherit;cursor:pointer}
.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;font-size:14px;text-align:right;
font-variant-numeric:tabular-nums}th,td{padding:9px;white-space:nowrap;border-bottom:1px solid #dfe6e2}
th{background:#dfebe5}tr.focus{background:#cdf6e4;font-weight:600}small{color:#405e68}
@media print{select,button{display:none}body{padding:0}article,article b{color:#123a42}tr[hidden]{display:table-row}}
"""


def render(rows, cells, mode):
    def page(ru):
        def tr(en, russian):
            return russian if ru else en

        def num(x):
            if x is None:
                return "—"
            s = format(x,",.3f" if isinstance(x,float) else ",")
            return s.replace(","," ").replace(".",",") if ru else s

        def label(x):
            return {
                "rare": tr("Too few informative responses","Мало откликов для вывода"),
                "same": tr("Identical lists","Списки совпадают"),
                "bounds": tr("Possible range only","Только пределы возможного"),
                "missing_arm": tr("Missing comparison group","Нет группы сравнения"),
                "small_arm": tr("Too few observations","Мало наблюдений"),
                "zero_variance": tr("No observed variation","Нет наблюдаемого разброса"),
                "unclear": tr("Inconclusive","Недостаточно данных"),
                "main": tr("Main","Основной"),"demo":tr("Example","Пример"),
                "simple":tr("Simpler models","Простые модели"),
                "distinct":tr("No train matches","Без совпадений"),
            }.get(x,tr("Favors ","В пользу ")+x)

        def yes(x):
            return "—" if x is None else tr("Yes","Да") if x else tr("No","Нет")

        def grid(headers, data):
            return ('<div class="scroll"><table><thead><tr>'+
                    ''.join('<th>'+v+'</th>' for v in headers.split('|'))+
                    '</tr></thead><tbody>'+data+'</tbody></table></div>')

        def line(content, r, focus=False):
            return (f'<tr class="{"focus" if focus else ""}" data-id="{r["case"]}{r["k"]}">'+
                    ''.join(f'<td>{x}</td>' for x in content)+'</tr>')

        a = next((r for r in rows if r["primary"] and r["pair"]=="U-P" and r["scenario"]=="S1"),rows[0])
        title = {"demo":tr("Synthetic example · 8 records","Искусственный пример · 8 записей"),
                 "custom":tr("Exploratory calculation","Дополнительный расчёт"),
                 "plan":tr("Lazada · primary comparison at 10%","Lazada · основное сравнение при 10%")}[mode]
        intro = tr("U ranks by predicted change with a voucher. P ranks by expected response with a voucher. R is the average over random lists of the same size.",
                   "U выбирает по прогнозируемому изменению отклика благодаря купону. P выбирает по вероятности отклика с купоном. R показывает среднее для случайных списков той же длины.")
        metrics = [(tr("Coupons","Купоны"),a["k"]),(tr("Replacements","Замены"),a["replacements"]),
                   (tr("Change · U − P","Изменение · U − P"),a["estimate"])]
        cards = "".join(f'<div>{k}<b>{num(v)}</b></div>' for k,v in metrics)
        unit = tr("Responses per 10,000 records, including people outside both lists.",
                  "Отклики на 10 000 всех записей, включая тех, кто не вошёл ни в один список.")
        text = f'<p>{title}</p><h1>'+tr("Should the recipients change?","Стоит ли менять получателей?")+'</h1>'
        text += f'<p>{intro}</p><article><div class="row">{cards}</div><p>{unit}</p>'
        limits = "" if a["low"] is None else f' · [{num(a["low"])}, {num(a["high"])}]'
        text += f'<strong>{a["scenario"]} · {label(a["status"])}{limits}</strong></article>'
        text += '<aside>'+tr("Replacing one recipient changes two decisions. The added and removed groups contribute separately to U − P.",
                            "Одна замена меняет два решения. Вклад вошедших в список и вклад выбывших вместе дают разницу U − P.")
        if mode=="demo":
            text += " "+tr("Scaling eight observations to 10,000 does not create evidence. Both scenarios use one group.",
                           "Пересчёт восьми наблюдений на 10 000 не увеличивает объём данных. В обоих расчётах одна группа.")
        else:
            text += " "+tr("Assignment details, feature timing and the meaning of response are uncertain. No conclusion about purchases, profit or a live rollout.",
                          "Порядок выдачи, время измерения характеристик и смысл отклика известны не полностью. Выводы о покупках, прибыли и реальной рассылке невозможны.")
        text += '</aside>'
        ans = summary(rows)
        if ans:
            text += '<p>'+tr("Conditional support for U over P","Условная поддержка U против P")+' · '+yes(ans["h1"])
            text += '<br>'+tr("Decision changes across S0 and S1","Вывод меняется между S0 и S1")+' · '+yes(ans["h2"])
            text += '<br>'+tr("Sign reversal","Смена знака")+' · '+yes(ans["sign_change"])
            text += '<br>'+tr("Width change, S1 minus S0","Изменение ширины интервала, S1 минус S0")+' · '+num(ans["width_change"])+'</p>'
            if ans["failed"]:
                text += tr("No case for a new trial under the plan. Unmet conditions","Оснований для нового опыта по плану недостаточно. Не выполнены условия")+' · '+', '.join(ans["failed"])
            else:
                text += tr("Candidate for a new experiment subject to completed checks and pre-assignment features.",
                           "Кандидат для нового опыта при завершённых проверках и доступности характеристик до выдачи.")
        text += '<h2>'+tr("Comparisons","Сравнения")+'</h2>'
        text += '<p>'+tr("S0 assumes random assignment overall. S1 assumes random assignment within groups. S2 shows all possible differences without assuming random assignment.",
                         "S0 предполагает случайную выдачу в целом. S1 предполагает её внутри групп. S2 показывает пределы возможной разницы без предположения о случайной выдаче.")+'</p>'
        text += '<p>'+tr("Approximate 95% intervals cover three primary comparisons together within each scenario. Other intervals are descriptive. S2 is not a confidence interval. A dash means unavailable or inapplicable.",
                        "Приближённые интервалы 95% рассчитаны совместно для трёх основных сравнений внутри каждого сценария. Остальные интервалы описательные. S2 не задаёт вероятность. Прочерк означает, что показатель недоступен или неприменим.")+'</p>'
        text += '<label>'+tr("Filter tables","Фильтр таблиц")+' <select onchange="filterRows(this)"><option value="">'+tr("All","Все")+'</option>'
        for r in rows[::9]:
            text += f'<option value="{r["case"]}{r["k"]}">{label(r["case"])} · {num(r["k"])}</option>'
        text += '</select></label>'
        data = ''
        for r in rows:
            data += line([label(r["case"]),num(r["k"]),r["scenario"],r["pair"],
                          *[num(r[k]) for k in ("estimate","low","high","added","removed")],
                          label(r["status"])],r,r is a)
        text += grid(tr("Model|Coupons|Assumption|Pair|Change|Lower|Upper|Added|Removed|Finding",
                       "Вариант|Купоны|Условие|Пара|Разница|От|До|Вошли|Выбыли|Вывод"),data)
        text += '<details open><summary>'+tr("Who changes status","Кто меняет статус")+'</summary>'
        text += grid(tr("Model|Records|Coupons|Both|Only U|Only P|Neither|Tie U|Tie P",
                        "Вариант|Записи|Купоны|Оба|Только U|Только P|Ни один|Равенство U|Равенство P"),
                     ''.join(line([label(r["case"]),*[num(r[k]) for k in ("n","k","both","replacements","replacements","neither","tie_u","tie_p")]],r) for r in rows[::9]))
        text += '<small>'+tr("Tie counts include the whole tied set crossing the cutoff.","При равенстве на границе показан размер всей группы с одинаковой оценкой.")+'</small></details>'
        text += '<details><summary>'+tr("Recalculation table","Таблица для пересчёта")+'</summary>'
        text += '<p>'+tr("T = actual assignment. U and P = list membership. 1 means yes. Groups 0, 1, 2 correspond to (f43, f44) = (0,0), (1,0), (0,1).",
                         "T — фактическое назначение. U и P — включение в список. 1 означает да. Группы 0, 1, 2 соответствуют (f43, f44) = (0,0), (1,0), (0,1).")+'</p>'
        return text + grid(tr("Model|Coupons|Group|T|U|P|Records|Responses","Вариант|Купоны|Группа|T|U|P|Записи|Отклики"),
                           ''.join(line([label(r["case"]),*[num(r[k]) for k in ("k","group","t","u","p","count","events")]],r) for r in cells))+'</details>'

    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voucher Switch</title><style>{STYLE}</style><body>
<header><strong>VOUCHER SWITCH</strong><button onclick="swap()">English / Русский</button></header>
<main lang="en">{page(False)}</main><main lang="ru" hidden>{page(True)}</main>
<script>
function swap(){{document.querySelectorAll('main').forEach(m=>m.hidden=!m.hidden);
document.documentElement.lang=document.querySelector('main:not([hidden])').lang}}
function filterRows(s){{document.querySelectorAll('select').forEach(x=>x.value=s.value);
document.querySelectorAll('[data-id]').forEach(r=>r.hidden=!!s.value&&r.dataset.id!==s.value)}}
</script></body></html>"""
