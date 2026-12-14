# #104 · Граница Уфы и тестовый интервал UTC

Дата проверки: 14.12.2026. Плановый срез Sprint 1, WBS 1.3, [#104](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/104), [#86](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/86). 

Задача — выбрать границу пилотной территории Уфы по имеющемуся слою и один тестовый интервал UTC для будущей выгрузки. Геометрия, CRS и происхождение границы проверены в [#107](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/107); здесь зафиксированы выбор территории и периода для #86.

## Результат

| Параметр | Факт |
|---|---|
| Пилотная территория | Уфа, 7 городских районов, Республика Башкортостан, Россия. Пилот первой карты, не вся республика |
| Файл и слой | [`data/processed/boundary.gpkg`](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/processed/boundary.gpkg), слой `boundary`, 1 Polygon |
| Происхождение | Объединение 7 районов Уфы из OSM (DS-02), загруженных через Overpass API в ноутбуке 01 и объединённых в ноутбуке 02; `admin_level=9`. Атрибуция: © участники OpenStreetMap, ODbL 1.0 |
| CRS | EPSG:4326 (WGS 84) для хранения и запросов. Для измерений — EPSG:32640 (по #107) |
| Bbox (WGS 84) | `55.778613,54.5007524,56.2985557,54.9600475` |
| Проверка границы | 0 пустых/невалидных геометрий; топологически равна объединению `districts.gpkg`; площадь 715,50 км²; bbox внутри bbox `data/validation.json` (по #107) |
| Продукт NASA FIRMS | `VIIRS_NOAA20_NRT` (выбран в #103) |
| Тестовый интервал (UTC) | `2026-12-13 00:00:00` — `2026-12-13 23:59:59` |
| Параметры Area API | `date=2026-12-13`, `day_range=1`; bbox для запроса: `55.778613,54.5007524,56.2985557,54.9600475` |

Районы: Советский, Октябрьский, Дёмский, Ленинский, Кировский, Орджоникидзевский, Калининский. Ноутбук 01 переопределяет `PLACE` на Уфу перед загрузкой районов, ноутбук 02 формирует границу объединением районов.

Интервал задан в UTC; местное время Уфы (UTC+5) — 13.12.2026 05:00 — 14.12.2026 04:59:59. Это последние полные сутки UTC на дату проверки.

## Расхождения и действия

**Источник слоя в `data/README.md`.** В таблице «Слои в processed/» у `boundary` и `districts` указан DS-01, но DS-01 — NASA FIRMS. По реестру, разделу лицензий и ноутбукам эти слои относятся к DS-02 OpenStreetMap. В этом комментарии источник — DS-02. Действие: исправить таблицу и пустые поля в #110 или отдельным PR; на выбор пилотной границы ошибка не влияет.

**Официальная граница.** Слой собран из OSM и не является утверждённой административной границей. В #107 зафиксировано расхождение площади с предварительным ориентиром 708 км² на 1,06%; официальная граница и точное определение территории в архиве не подтверждены. Действие: согласовать пилотную территорию и эталонную границу с заказчиком; до этого не публиковать площадь как официальную.

**Интервал и свежесть.** 13.12.2026 — тестовый интервал, а не подтверждённая проверка DR-03. Фактическая задержка «съёмка → запись» зависит от времени выполнения #86: при более позднем запуске она может превысить 24 часа. Действие: фиксировать фактическое время получения ответа, не подгонять его под порог; при превышении зафиксировать, что DR-03 не подтверждён.

## Вывод

Пилотная территория и тестовый интервал зафиксированы: Уфа, 7 городских районов, 13.12.2026 00:00–23:59:59 UTC (`date=2026-12-13`, `day_range=1`). Критерий #104 выполнен: источник границы, территория, начало и конец интервала записаны. Граница пригодна для пилотной карты; официальное подтверждение территории и проверка DR-03 остаются открытыми.

## Как повторить проверку

Из корня репозитория:

```python
import geopandas as gpd
from datetime import datetime, timezone

b = gpd.read_file('data/processed/boundary.gpkg')
d = gpd.read_file('data/processed/districts.gpkg')
print(len(b), b.crs, b.geom_type.tolist(), b.total_bounds)
print(b.geometry.iloc[0].equals(d.to_crs(b.crs).union_all()))
print(b.to_crs(b.estimate_utm_crs()).area.sum() / 1e6)

start = datetime(2026, 12, 13, 0, 0, tzinfo=timezone.utc)
end = datetime(2026, 12, 13, 23, 59, 59, tzinfo=timezone.utc)
print(start.isoformat(), end.isoformat())
```

Источники: [`boundary.gpkg`](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/processed/boundary.gpkg), [`districts.gpkg`](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/processed/districts.gpkg), [ноутбук 01](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/notebooks/01_data_collection.ipynb), [ноутбук 02](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/notebooks/02_data_profiling.ipynb), [DS-02](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/sources.md#ds-02-openstreetmap), [отчёт #107](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/docs/sprint-1/107-boundary.md), [лицензии OSM](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/README.md#лицензии-и-указание-авторства), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
