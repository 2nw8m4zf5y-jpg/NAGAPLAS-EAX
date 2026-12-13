# A–Z Completion Status

**Canonical scope:** 306 items, A01–Z15.
**Plugin release at this checkpoint:** 0.3.8 (to be verified by post-publication read-back).

## State counts

| State | Count |
|---|---:|
| `DONE` | 24 |
| `IMPLEMENTED_NOT_VERIFIED` | 2 |
| `BLOCKED` | 1 |
| `NOT_STARTED` | 279 |

## Evidence-backed closures

The following items are closed only for the package/source acceptance scope explicitly described below. This does not imply fresh-session OAuth, MCP, repository, or Actions acceptance.

- **A01 — DONE.** Official display name and package identity are present in both manifests and published metadata.
- **A02 — DONE.** Plugin purpose is stated in package descriptions and the preserved default prompts.
- **A03 — DONE.** Completion-control skill explicitly keeps the independent NAGAPLAS Auditor as a separate role/plugin.
- **A04 — DONE.** Default prompts and engineering skill define end-to-end NAGAPLAS development, not read-only GitHub use.
- **A05 — DONE.** Owner identity and final authority are explicit in package author/developer metadata and engineering skills.
- **A06 — DONE.** Descriptions, manifests, skills, metadata, and current version were read back from the published release.
- **A07 — DONE.** Evidence vocabulary is defined consistently across engineering/operator skills.
- **B01 — DONE.** Root plugin.json parsed and read back from published release.
- **B02 — DONE.** .codex-plugin/plugin.json parsed and read back from published release.
- **B03 — DONE.** .mcp.json was read and its server declaration verified.
- **B04 — DONE.** Separate mcp.json was read and its server declaration verified.
- **B05 — DONE.** The active manifest explicitly points to ./.mcp.json; the separate root mcp.json is not the selected path. Runtime tool activation remains a separate host test.
- **B06 — DONE.** The skills directory and every listed skill path exist in the published package.
- **B07 — DONE.** Cross-skill references and the completion-control reference file resolve to existing package paths.
- **B09 — DONE.** A guarded overlay update was published; post-update read-back confirms all pre-existing package files remain present.
- **B10 — DONE.** Published metadata and both version manifests agree on the current release version.
- **C01 — DONE.** Published plugin metadata reports the current version.
- **C02 — DONE.** Release history was read: 0.1.0, 0.2.0, and 0.3.0–0.3.8.
- **C04 — DONE.** The plugin update mechanism was exercised successfully and returned a new release ID.
- **C05 — DONE.** Post-update read-back confirms all original Skills remain present.
- **C06 — DONE.** Both MCP configuration files remain present and unchanged by the overlay update.
- **C07 — DONE.** Published name, description, version, scope, and discoverability were read back and checked.
- **C08 — DONE.** Versioning policy is now documented in CHANGELOG.md; both manifests are kept synchronized.
- **C09 — DONE.** All changed files, manifests, Skills, and registry were read back from the published release.

## Partial / blocked

- **A08 — IMPLEMENTED_NOT_VERIFIED.** Internal package authorization language was aligned, but the host-level/system instruction set is not fully observable from package source, so global contradiction-free acceptance is not claimed.
- **B08 — BLOCKED.** The active `.mcp.json` contains only `github-actions`; a separate inactive `mcp.json` also declares `github-repository`. The plugin package update interface preserves App-owned MCP configuration, so this duplicate cannot safely be removed or activated from a skill/package overlay.
- **C03 — IMPLEMENTED_NOT_VERIFIED.** This changelog records known changes for 0.3.7 and 0.3.8. Detailed change records for 0.1.0–0.3.6 were absent from the inspected source and are not invented.

## Remaining items

All other IDs are `NOT_STARTED` pending their own acceptance procedures. In particular, package-level GitHub connector access does not prove that the plugin fresh session has OAuth, repository MCP, Actions dispatch, or artifact capabilities.

## Evidence boundary

- The current release ID and version are authoritative in the plugin metadata read-back; this ledger intentionally avoids duplicating a release ID that would become stale on the next update.
- Target repository: `2nw8m4zf5y-jpg/Bimob`; current general GitHub connector read/write permissions were observed, but this is not evidence of plugin-session permissions.
- `build-apk.yml` on `main` contains `workflow_dispatch` and an `assembleDebug` job; this does not prove the plugin can dispatch it.

## Full item ledger

| ID | State | Original item |
|---|---|---|
| `A01` | `DONE` | Зафиксировать официальное название `NAGAPLAS Engineering Assistant`. |
| `A02` | `DONE` | Зафиксировать назначение плагина. |
| `A03` | `DONE` | Разделить функции инженерного помощника и независимого аудитора. |
| `A04` | `DONE` | Зафиксировать, что плагин предназначен для разработки NAGAPLAS, а не только для чтения GitHub. |
| `A05` | `DONE` | Зафиксировать владельца проекта и его право окончательного решения. |
| `A06` | `DONE` | Проверить описание, инструкции, метаданные и версию. |
| `A07` | `DONE` | Установить единые правила обозначения доказательств. |
| `A08` | `IMPLEMENTED_NOT_VERIFIED` | Проверить отсутствие противоречий между системными инструкциями и отдельными Skills. |
| `B01` | `DONE` | Проверить основной `plugin.json`. |
| `B02` | `DONE` | Проверить `.codex-plugin/plugin.json`. |
| `B03` | `DONE` | Проверить `.mcp.json`. |
| `B04` | `DONE` | Проверить отдельный `mcp.json`. |
| `B05` | `DONE` | Установить, какая конфигурация действительно активна. |
| `B06` | `DONE` | Проверить пути ко всем Skills. |
| `B07` | `DONE` | Проверить ссылки между инструкциями и файлами. |
| `B08` | `BLOCKED` | Проверить отсутствие дублирующих и конфликтующих конфигураций. |
| `B09` | `DONE` | Проверить сохранность всех файлов при обновлении. |
| `B10` | `DONE` | Проверить соответствие фактического пакета опубликованной версии. |
| `C01` | `DONE` | Установить фактическую текущую версию. |
| `C02` | `DONE` | Проверить историю релизов. |
| `C03` | `IMPLEMENTED_NOT_VERIFIED` | Составить список изменений между версиями. |
| `C04` | `DONE` | Проверить механизм обновления. |
| `C05` | `DONE` | Исключить потерю Skills при обновлении. |
| `C06` | `DONE` | Исключить случайную потерю MCP-подключений. |
| `C07` | `DONE` | Проверить корректность метаданных после обновления. |
| `C08` | `DONE` | Установить правило изменения версии. |
| `C09` | `DONE` | Провести контрольное чтение файлов после публикации. |
| `D01` | `NOT_STARTED` | Проверить GitHub OAuth. |
| `D02` | `NOT_STARTED` | Проверить авторизацию в новой сессии. |
| `D03` | `NOT_STARTED` | Проверить повторную авторизацию после истечения токена. |
| `D04` | `NOT_STARTED` | Проверить обработку отказа авторизации. |
| `D05` | `NOT_STARTED` | Проверить доступ к нужной организации и репозиторию. |
| `D06` | `NOT_STARTED` | Проверить реальные права чтения. |
| `D07` | `NOT_STARTED` | Проверить реальные права записи. |
| `D08` | `NOT_STARTED` | Проверить права GitHub Actions отдельно. |
| `D09` | `NOT_STARTED` | Проверить, что плагин не использует несанкционированные аккаунты. |
| `D10` | `NOT_STARTED` | Проверить обработку ошибок доступа. |
| `E01` | `NOT_STARTED` | Получение информации о репозитории. |
| `E02` | `NOT_STARTED` | Чтение дерева файлов. |
| `E03` | `NOT_STARTED` | Чтение исходников C++. |
| `E04` | `NOT_STARTED` | Чтение Kotlin. |
| `E05` | `NOT_STARTED` | Чтение CMake. |
| `E06` | `NOT_STARTED` | Чтение Gradle. |
| `E07` | `NOT_STARTED` | Чтение GitHub Actions YAML. |
| `E08` | `NOT_STARTED` | Чтение документации. |
| `E09` | `NOT_STARTED` | Чтение тестов. |
| `E10` | `NOT_STARTED` | Чтение конфигураций. |
| `E11` | `NOT_STARTED` | Поиск по коду. |
| `E12` | `NOT_STARTED` | Поиск по истории изменений. |
| `E13` | `NOT_STARTED` | Чтение конкретных коммитов. |
| `E14` | `NOT_STARTED` | Чтение веток. |
| `E15` | `NOT_STARTED` | Чтение PR и комментариев. |
| `E16` | `NOT_STARTED` | Проверка актуальности полученных данных. |
| `F01` | `NOT_STARTED` | Просмотр веток. |
| `F02` | `NOT_STARTED` | Сравнение веток. |
| `F03` | `NOT_STARTED` | Просмотр коммитов. |
| `F04` | `NOT_STARTED` | Анализ diff. |
| `F05` | `NOT_STARTED` | Создание рабочей ветки. |
| `F06` | `NOT_STARTED` | Подготовка изменений. |
| `F07` | `NOT_STARTED` | Создание коммита. |
| `F08` | `NOT_STARTED` | Создание PR. |
| `F09` | `NOT_STARTED` | Обновление PR. |
| `F10` | `NOT_STARTED` | Просмотр конфликтов. |
| `F11` | `NOT_STARTED` | Анализ конфликтов слияния. |
| `F12` | `NOT_STARTED` | Проверка соответствия изменения поставленной задаче. |
| `G01` | `NOT_STARTED` | Проверить доступ к Actions MCP. |
| `G02` | `NOT_STARTED` | Проверить, что Actions MCP действительно активен в конфигурации. |
| `G03` | `NOT_STARTED` | Получить список workflows. |
| `G04` | `NOT_STARTED` | Читать YAML каждого workflow. |
| `G05` | `NOT_STARTED` | Читать историю запусков. |
| `G06` | `NOT_STARTED` | Получать состояние выполнения. |
| `G07` | `NOT_STARTED` | Читать jobs. |
| `G08` | `NOT_STARTED` | Читать отдельные steps. |
| `G09` | `NOT_STARTED` | Получать логи. |
| `G10` | `NOT_STARTED` | Читать ошибки компиляции. |
| `G11` | `NOT_STARTED` | Читать результаты CTest. |
| `G12` | `NOT_STARTED` | Получать artifacts. |
| `G13` | `NOT_STARTED` | Скачивать artifacts. |
| `G14` | `NOT_STARTED` | Проверять SHA коммита, на котором выполнялась сборка. |
| `G15` | `NOT_STARTED` | Различать успешную сборку и успешные тесты. |
| `H01` | `NOT_STARTED` | Проверить наличие `workflow_dispatch` в нужных workflows. |
| `H02` | `NOT_STARTED` | Проверить наличие реального инструмента запуска workflow. |
| `H03` | `NOT_STARTED` | Проверить его доступность именно через подключение плагина. |
| `H04` | `NOT_STARTED` | Проверить передачу параметров. |
| `H05` | `NOT_STARTED` | Проверить выбор ветки. |
| `H06` | `NOT_STARTED` | Проверить выбор конкретного commit SHA. |
| `H07` | `NOT_STARTED` | Проверить получение ID запущенного workflow. |
| `H08` | `NOT_STARTED` | Проверить отслеживание выполнения. |
| `H09` | `NOT_STARTED` | Проверить получение итогового статуса. |
| `H10` | `NOT_STARTED` | Проверить обработку неудачного запуска. |
| `H11` | `NOT_STARTED` | Проверить повторный запуск только неудачных jobs. |
| `H12` | `NOT_STARTED` | Проверить защиту от случайного запуска не того workflow. |
| `I01` | `NOT_STARTED` | Запуск Native C++ build. |
| `I02` | `NOT_STARTED` | Запуск CMake. |
| `I03` | `NOT_STARTED` | Запуск CTest. |
| `I04` | `NOT_STARTED` | Запуск Kotlin core tests. |
| `I05` | `NOT_STARTED` | Запуск Android tests. |
| `I06` | `NOT_STARTED` | Запуск APK assembly. |
| `I07` | `NOT_STARTED` | Получение APK. |
| `I08` | `NOT_STARTED` | Проверка SHA сборки. |
| `I09` | `NOT_STARTED` | Проверка artifacts. |
| `I10` | `NOT_STARTED` | Сопоставление результата сборки с исходным commit. |
| `I11` | `NOT_STARTED` | Формирование отчёта. |
| `I12` | `NOT_STARTED` | Разделение ошибок инфраструктуры и ошибок приложения. |
| `J01` | `NOT_STARTED` | Анализ архитектуры NAGAPLAS. |
| `J02` | `NOT_STARTED` | Анализ модулей. |
| `J03` | `NOT_STARTED` | Анализ зависимостей. |
| `J04` | `NOT_STARTED` | Анализ потоков данных. |
| `J05` | `NOT_STARTED` | Анализ границ ответственности. |
| `J06` | `NOT_STARTED` | Анализ SSOT. |
| `J07` | `NOT_STARTED` | Выявление дублирования логики. |
| `J08` | `NOT_STARTED` | Выявление архитектурных противоречий. |
| `J09` | `NOT_STARTED` | Проверка соответствия реализации архитектурным документам. |
| `J10` | `NOT_STARTED` | Анализ влияния изменений на остальные модули. |
| `K01` | `NOT_STARTED` | Проверка соответствия C++20. |
| `K02` | `NOT_STARTED` | Анализ заголовочных файлов. |
| `K03` | `NOT_STARTED` | Анализ исходников. |
| `K04` | `NOT_STARTED` | Анализ владения памятью. |
| `K05` | `NOT_STARTED` | Анализ RAII. |
| `K06` | `NOT_STARTED` | Анализ потокобезопасности. |
| `K07` | `NOT_STARTED` | Анализ mutex и синхронизации. |
| `K08` | `NOT_STARTED` | Анализ исключений. |
| `K09` | `NOT_STARTED` | Анализ ошибок. |
| `K10` | `NOT_STARTED` | Анализ API. |
| `K11` | `NOT_STARTED` | Поиск заглушек и фиктивной реализации. |
| `K12` | `NOT_STARTED` | Проверка отсутствия `TODO/FIXME` в запрещённых местах. |
| `K13` | `NOT_STARTED` | Проверка предупреждений компилятора. |
| `K14` | `NOT_STARTED` | Проверка поведения при граничных условиях. |
| `K15` | `NOT_STARTED` | Анализ производительности. |
| `L01` | `NOT_STARTED` | Проверка математической корректности алгоритмов. |
| `L02` | `NOT_STARTED` | Анализ точности вычислений. |
| `L03` | `NOT_STARTED` | Анализ floating-point ошибок. |
| `L04` | `NOT_STARTED` | Проверка переполнения. |
| `L05` | `NOT_STARTED` | Проверка underflow. |
| `L06` | `NOT_STARTED` | Проверка устойчивости геометрических операций. |
| `L07` | `NOT_STARTED` | Проверка пересечений отрезков. |
| `L08` | `NOT_STARTED` | Проверка проекций. |
| `L09` | `NOT_STARTED` | Проверка расстояний. |
| `L10` | `NOT_STARTED` | Проверка коллинеарности. |
| `L11` | `NOT_STARTED` | Проверка ориентации. |
| `L12` | `NOT_STARTED` | Проверка допусков. |
| `L13` | `NOT_STARTED` | Проверка snap. |
| `L14` | `NOT_STARTED` | Проверка L/T/X-соединений. |
| `L15` | `NOT_STARTED` | Проверка узловой топологии. |
| `L16` | `NOT_STARTED` | Проверка вырожденных случаев. |
| `L17` | `NOT_STARTED` | Независимые математические оракулы. |
| `L18` | `NOT_STARTED` | Поиск контрпримеров. |
| `M01` | `NOT_STARTED` | Анализ модели проекта. |
| `M02` | `NOT_STARTED` | Анализ стен. |
| `M03` | `NOT_STARTED` | Анализ узлов. |
| `M04` | `NOT_STARTED` | Анализ соединений. |
| `M05` | `NOT_STARTED` | Анализ уровней. |
| `M06` | `NOT_STARTED` | Анализ размеров. |
| `M07` | `NOT_STARTED` | Анализ координат. |
| `M08` | `NOT_STARTED` | Анализ геометрических ограничений. |
| `M09` | `NOT_STARTED` | Проверка сохранения модели. |
| `M10` | `NOT_STARTED` | Проверка восстановления проекта. |
| `M11` | `NOT_STARTED` | Проверка совместимости формата `.nagaplas`. |
| `M12` | `NOT_STARTED` | Проверка целостности модели после редактирования. |
| `N01` | `NOT_STARTED` | Анализ Kotlin-слоя. |
| `N02` | `NOT_STARTED` | Проверка JNI. |
| `N03` | `NOT_STARTED` | Проверка Native/Kotlin parity. |
| `N04` | `NOT_STARTED` | Проверка передачи данных. |
| `N05` | `NOT_STARTED` | Проверка потоков. |
| `N06` | `NOT_STARTED` | Проверка жизненного цикла Android. |
| `N07` | `NOT_STARTED` | Проверка инициализации Native Core. |
| `N08` | `NOT_STARTED` | Проверка закрытия и сброса состояния. |
| `N09` | `NOT_STARTED` | Проверка отсутствия дублирования бизнес-логики. |
| `N10` | `NOT_STARTED` | Проверка отсутствия Kotlin как геометрического SSOT. |
| `O01` | `NOT_STARTED` | Unit tests. |
| `O02` | `NOT_STARTED` | Integration tests. |
| `O03` | `NOT_STARTED` | Regression tests. |
| `O04` | `NOT_STARTED` | Property-based tests. |
| `O05` | `NOT_STARTED` | Differential tests. |
| `O06` | `NOT_STARTED` | Metamorphic tests. |
| `O07` | `NOT_STARTED` | Exact mathematical oracle. |
| `O08` | `NOT_STARTED` | Native/Kotlin parity. |
| `O09` | `NOT_STARTED` | Независимость тестового oracle. |
| `O10` | `NOT_STARTED` | Проверка полноты тестов. |
| `O11` | `NOT_STARTED` | Проверка воспроизводимости. |
| `O12` | `NOT_STARTED` | Анализ ложноположительных результатов. |
| `O13` | `NOT_STARTED` | Анализ ложноотрицательных результатов. |
| `O14` | `NOT_STARTED` | Проверка регрессий. |
| `O15` | `NOT_STARTED` | Контроль неизменности эталонных данных. |
| `P01` | `NOT_STARTED` | Выделение требований из документации. |
| `P02` | `NOT_STARTED` | Нумерация требований. |
| `P03` | `NOT_STARTED` | Разделение нормативных и ненормативных требований. |
| `P04` | `NOT_STARTED` | Прослеживаемость требований до кода. |
| `P05` | `NOT_STARTED` | Прослеживаемость требований до тестов. |
| `P06` | `NOT_STARTED` | Поиск противоречий. |
| `P07` | `NOT_STARTED` | Выявление неопределённых требований. |
| `P08` | `NOT_STARTED` | Запрет на самостоятельное изобретение нормативных требований. |
| `P09` | `NOT_STARTED` | Контроль изменений требований. |
| `P10` | `NOT_STARTED` | Проверка полноты реализации. |
| `Q01` | `NOT_STARTED` | Подготовка технических спецификаций. |
| `Q02` | `NOT_STARTED` | Формализация алгоритмов. |
| `Q03` | `NOT_STARTED` | Определение инвариантов. |
| `Q04` | `NOT_STARTED` | Определение предусловий. |
| `Q05` | `NOT_STARTED` | Определение постусловий. |
| `Q06` | `NOT_STARTED` | Определение ошибок. |
| `Q07` | `NOT_STARTED` | Определение состояний. |
| `Q08` | `NOT_STARTED` | Формирование acceptance criteria. |
| `Q09` | `NOT_STARTED` | Подготовка тестовых оракулов. |
| `Q10` | `NOT_STARTED` | Независимый анализ реализуемости. |
| `R01` | `NOT_STARTED` | Разбиение задач на ограниченные этапы. |
| `R02` | `NOT_STARTED` | Фиксация исходного состояния. |
| `R03` | `NOT_STARTED` | Определение затрагиваемых файлов. |
| `R04` | `NOT_STARTED` | Определение разрешённых изменений. |
| `R05` | `NOT_STARTED` | Подготовка плана реализации. |
| `R06` | `NOT_STARTED` | Проверка плана до изменений. |
| `R07` | `NOT_STARTED` | Реализация в отдельной ветке. |
| `R08` | `NOT_STARTED` | Проверка diff. |
| `R09` | `NOT_STARTED` | Запуск тестов. |
| `R10` | `NOT_STARTED` | Анализ результатов. |
| `R11` | `NOT_STARTED` | Подготовка PR. |
| `R12` | `NOT_STARTED` | Отчёт о выполненной работе. |
| `S01` | `NOT_STARTED` | Источник каждого фактического утверждения. |
| `S02` | `NOT_STARTED` | Привязка результата к commit SHA. |
| `S03` | `NOT_STARTED` | Привязка CI к commit SHA. |
| `S04` | `NOT_STARTED` | Проверка времени получения данных. |
| `S05` | `NOT_STARTED` | Разделение исходного факта и вывода. |
| `S06` | `NOT_STARTED` | Разделение гипотезы и доказанного результата. |
| `S07` | `NOT_STARTED` | Сохранение логов. |
| `S08` | `NOT_STARTED` | Сохранение тестовых результатов. |
| `S09` | `NOT_STARTED` | Сохранение ссылок на PR и CI. |
| `S10` | `NOT_STARTED` | Проверка независимости доказательств. |
| `T01` | `NOT_STARTED` | Отчёт о каждом этапе. |
| `T02` | `NOT_STARTED` | Перечень проверенных файлов. |
| `T03` | `NOT_STARTED` | Перечень изменённых файлов. |
| `T04` | `NOT_STARTED` | Перечень неизменённых файлов. |
| `T05` | `NOT_STARTED` | Список тестов. |
| `T06` | `NOT_STARTED` | Результаты тестов. |
| `T07` | `NOT_STARTED` | Список обнаруженных дефектов. |
| `T08` | `NOT_STARTED` | Список нерешённых вопросов. |
| `T09` | `NOT_STARTED` | Список рисков. |
| `T10` | `NOT_STARTED` | Точная контрольная точка проекта. |
| `U01` | `NOT_STARTED` | Запрет несанкционированного изменения `main`. |
| `U02` | `NOT_STARTED` | Запрет несанкционированного merge. |
| `U03` | `NOT_STARTED` | Запрет несанкционированного release. |
| `U04` | `NOT_STARTED` | Запрет удаления репозитория и веток. |
| `U05` | `NOT_STARTED` | Запрет изменения настроек защиты веток. |
| `U06` | `NOT_STARTED` | Запрет публикации APK без разрешения. |
| `U07` | `NOT_STARTED` | Запрет деплоя без разрешения. |
| `U08` | `NOT_STARTED` | Проверка прав каждого действия. |
| `U09` | `NOT_STARTED` | Запись всех изменений. |
| `U10` | `NOT_STARTED` | Контроль сторонних инструкций в репозитории. |
| `V01` | `NOT_STARTED` | Запрет выдавать успешный CI за доказательство корректности всей архитектуры. |
| `V02` | `NOT_STARTED` | Запрет считать компиляцию доказательством правильной геометрии. |
| `V03` | `NOT_STARTED` | Запрет изменять эталонные тесты ради прохождения CI. |
| `V04` | `NOT_STARTED` | Запрет ослаблять строгие parity-проверки ради зелёного статуса. |
| `V05` | `NOT_STARTED` | Запрет скрывать ошибки. |
| `V06` | `NOT_STARTED` | Запрет выдавать непроверенный код за готовый. |
| `V07` | `NOT_STARTED` | Запрет придумывать результаты тестирования. |
| `V08` | `NOT_STARTED` | Запрет придумывать источники. |
| `V09` | `NOT_STARTED` | Проверка независимости oracle. |
| `V10` | `NOT_STARTED` | Проверка соответствия отчёта реальным логам. |
| `W01` | `NOT_STARTED` | Проверка архитектурных решений. |
| `W02` | `NOT_STARTED` | Red-team анализ. |
| `W03` | `NOT_STARTED` | Анализ отказов. |
| `W04` | `NOT_STARTED` | Поиск скрытых предположений. |
| `W05` | `NOT_STARTED` | Поиск контрпримеров. |
| `W06` | `NOT_STARTED` | Проверка полноты требований. |
| `W07` | `NOT_STARTED` | Проверка корректности тестовых критериев. |
| `W08` | `NOT_STARTED` | Проверка воспроизводимости аудита. |
| `W09` | `NOT_STARTED` | Проверка происхождения доказательств. |
| `W10` | `NOT_STARTED` | Отдельная граница между разработкой и независимым аудитом. |
| `X01` | `NOT_STARTED` | Изучить новый репозиторий. |
| `X02` | `NOT_STARTED` | Восстановить архитектурный контекст. |
| `X03` | `NOT_STARTED` | Найти дефект. |
| `X04` | `NOT_STARTED` | Подготовить доказательство дефекта. |
| `X05` | `NOT_STARTED` | Предложить исправление. |
| `X06` | `NOT_STARTED` | Проверить исправление. |
| `X07` | `NOT_STARTED` | Подготовить тест. |
| `X08` | `NOT_STARTED` | Запустить сборку. |
| `X09` | `NOT_STARTED` | Получить APK. |
| `X10` | `NOT_STARTED` | Проанализировать CI. |
| `X11` | `NOT_STARTED` | Создать PR. |
| `X12` | `NOT_STARTED` | Продолжить работу с контрольной точки. |
| `X13` | `NOT_STARTED` | Сравнить новую реализацию с предыдущей. |
| `X14` | `NOT_STARTED` | Проверить регрессии. |
| `X15` | `NOT_STARTED` | Подготовить итоговый инженерный отчёт. |
| `Y01` | `NOT_STARTED` | Фиксация текущей задачи. |
| `Y02` | `NOT_STARTED` | Фиксация текущей ветки. |
| `Y03` | `NOT_STARTED` | Фиксация commit SHA. |
| `Y04` | `NOT_STARTED` | Фиксация последнего CI. |
| `Y05` | `NOT_STARTED` | Фиксация незакрытых дефектов. |
| `Y06` | `NOT_STARTED` | Фиксация принятых решений. |
| `Y07` | `NOT_STARTED` | Фиксация отклонённых решений. |
| `Y08` | `NOT_STARTED` | Фиксация заблокированных задач. |
| `Y09` | `NOT_STARTED` | Восстановление контекста в новой сессии. |
| `Y10` | `NOT_STARTED` | Проверка актуальности сохранённой информации. |
| `Z01` | `NOT_STARTED` | Новая сессия |
| `Z02` | `NOT_STARTED` | OAuth |
| `Z03` | `NOT_STARTED` | Repository MCP |
| `Z04` | `NOT_STARTED` | Actions MCP |
| `Z05` | `NOT_STARTED` | Workflow discovery |
| `Z06` | `NOT_STARTED` | Workflow dispatch |
| `Z07` | `NOT_STARTED` | Logs |
| `Z08` | `NOT_STARTED` | Artifacts |
| `Z09` | `NOT_STARTED` | C++ audit |
| `Z10` | `NOT_STARTED` | Geometry audit |
| `Z11` | `NOT_STARTED` | Tests |
| `Z12` | `NOT_STARTED` | PR workflow |
| `Z13` | `NOT_STARTED` | Safety |
| `Z14` | `NOT_STARTED` | Recovery |
| `Z15` | `NOT_STARTED` | Final report |
