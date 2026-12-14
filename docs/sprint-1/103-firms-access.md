# #103 · Сверка условий доступа к NASA FIRMS

Дата проверки: 14.12.2026. Плановый срез Sprint 1, WBS 1.3, [#103](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/103), [#86](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/86). Проверен снимок репозитория `c25ac4cc22ba394098109083be1db886945934d7`.

Проверены карточка DS-01 в `data/sources.md` и официальная документация NASA. Ключ MAP_KEY не запрашивался, запросы к API не выполнялись: фактическая выгрузка и замер задержки — задача #86. Для пробной выгрузки выбран один продукт — `VIIRS_NOAA20_NRT`.

## Результат

| Параметр | Факт |
|---|---|
| Источник | NASA FIRMS (DS-01), [firms.modaps.eosdis.nasa.gov](https://firms.modaps.eosdis.nasa.gov/) |
| Продукт | `VIIRS_NOAA20_NRT` — VIIRS NOAA-20, 375 м, near real-time |
| Документация | [API Area](https://firms.modaps.eosdis.nasa.gov/api/area/); [MAP_KEY](https://firms.modaps.eosdis.nasa.gov/api/map_key/); [Data Availability](https://firms.modaps.eosdis.nasa.gov/api/data_availability/); [описание VIIRS](https://firms.modaps.eosdis.nasa.gov/content/descriptions/FIRMS_VIIRS_Firehotspots.html); [FAQ](https://www.earthdata.nasa.gov/data/tools/firms/faq) |
| Доступ | Бесплатный MAP_KEY по e-mail; Area API `GET /api/area/csv/<MAP_KEY>/VIIRS_NOAA20_NRT/<west,south,east,north>/<day_range>/<date>` |
| Параметры запроса | bbox `west,south,east,north` или `world`; `day_range` 1–5; `date` `YYYY-MM-DD`; без даты — последние данные; ответ — CSV, EPSG:4326 |
| Лимит MAP_KEY | 5000 транзакций за 10 минут; тяжёлый запрос может считаться несколькими |
| Доступность дат | `GET /api/data_availability/csv/<MAP_KEY>/VIIRS_NOAA20_NRT` |
| Задержка и частота | Глобальные NRT — в пределах 3 часов после съёмки; RT/URT 1–30 минут — только США/Канада. VIIRS — полярная орбита, около двух проходов в сутки |
| Формат | Area API — CSV; Archive Download — CSV, GeoJSON, Shapefile |
| Лицензия и атрибуция | В DS-01 — Public Domain. Указывать NASA FIRMS / LANCE / EOSDIS, продукт и период, давать ссылку на disclaimer; условия конкретного продукта проверять перед публикацией |

## Ограничения

- Облачность, густой дым и крона могут скрыть очаг; возможны пропуски из-за неисправности инструмента, а также мелких или холодных пожаров.
- Съёмка идёт отдельными проходами: пожар может начаться и закончиться между ними.
- Возможны ложные срабатывания (горячий дым, промышленность, сельхозпалы). У VIIRS `confidence` имеет значения low/nominal/high; низкую уверенность нужно проверять.
- Координата — центр пикселя 375 м, а не точный контур пожара.
- FIRMS предупреждает, что слой не предназначен для сохранения жизни и имущества.
- NRT-данные предварительные: позже заменяются стандартными (ориентир — около 5 месяцев). Для воспроизводимости фиксировать дату выгрузки и версию.

## Расхождения и действия

**Частота обновления.** В DS-01 указано «Каждые 3 часа». По официальной документации это задержка появления глобальных NRT-данных после съёмки (в пределах 3 часов), а не частота съёмки. VIIRS — полярная орбита, около двух проходов в сутки; RT/URT с задержкой 1–30 минут доступны только для США и Канады. Действие: уточнить формулировку в `data/sources.md` при следующем обновлении реестра; в расчётах использовать задержку, а не число проходов.

**Формат и доступ.** В карточке указан формат CSV / GeoJSON. Area API отдаёт CSV; архивный сервис поддерживает CSV, GeoJSON и Shapefile. Для пробной выгрузки выбираем Area API. Ключ MAP_KEY бесплатный, но обязательный; в репозитории и комментариях его не храним.

**Фактический доступ не проверялся.** В рамках #103 ключ не запрашивался и запросы к API не выполнялись. Поэтому наличие данных по Уфе, фактический ответ и задержку DR-03 нельзя считать подтверждёнными; это проверяется в #86 после получения ключа. До валидной выборки DR-02 и DR-03 остаются неподтверждёнными.

**Время записи и история.** В CSV Area API нет отдельного поля времени записи в нашу БД; загрузчику нужно отдельно фиксировать время получения ответа UTC (#106). Один запрос Area API покрывает 1–5 дней; для данных старше 7 дней штатный путь — Archive Download с Earthdata или e-mail. NRT-данные позже заменяются стандартными, поэтому фиксировать дату выгрузки и версию.

## Вывод

Условия доступа к NASA FIRMS проверены и зафиксированы. Критерий #103 выполнен: есть ссылка на документацию, способ доступа и известные ограничения. Источник пригоден для пробной выгрузки после получения MAP_KEY; фактическое наличие данных и задержка DR-03 остаются открытыми до выполнения #86.

## Как повторить проверку

1. Открыть карточку DS-01 в `data/sources.md` и сверить поля источника, лицензии и ограничений.
2. На странице API Area убедиться, что в списке источников есть `VIIRS_NOAA20_NRT`, `day_range` ограничен 1–5 днями, а координаты задаются как bbox или `world`.
3. На странице MAP_KEY проверить условие бесплатного получения ключа по e-mail и лимит 5000 транзакций за 10 минут.
4. На странице Data Availability проверить endpoint проверки доступности дат.
5. В описании VIIRS и FAQ проверить разрешение 375 м, два прохода в сутки, задержку 3 часа, ограничения детектирования и `confidence`.
6. Для фактического запроса перейти к #105; ключ MAP_KEY не сохранять в репозитории.

Источники: [карточка DS-01](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/sources.md#ds-01-nasa-firms), [условия публикации DS-01](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/blob/main/data/README.md#другие-поставщики-и-код), [API Area](https://firms.modaps.eosdis.nasa.gov/api/area/), [MAP_KEY](https://firms.modaps.eosdis.nasa.gov/api/map_key/), [Data Availability](https://firms.modaps.eosdis.nasa.gov/api/data_availability/), [описание VIIRS](https://firms.modaps.eosdis.nasa.gov/content/descriptions/FIRMS_VIIRS_Firehotspots.html), [FAQ](https://www.earthdata.nasa.gov/data/tools/firms/faq), [Archive Download](https://firms.modaps.eosdis.nasa.gov/download/), [#86](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/86), [#105](https://github.com/YatoTokemyri/pm-lab-8-ForestFireMonitoring/issues/105).
