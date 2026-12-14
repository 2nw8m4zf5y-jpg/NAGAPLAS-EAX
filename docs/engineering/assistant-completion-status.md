# NAGAPLAS A–Z Operational Completion Ledger

**Registry scope:** 306 canonical items, A01–Z15.  
**Ledger type:** operational working ledger; append-only transition history.  
**Initialized:** 2026-12-13.  
**Canonical registry mirror:** `docs/engineering/a-z-program.md`.  
**Historical baseline source:** `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md`.  
**Plugin source observed:** `nagaplas-engineering-assistant` v0.3.22, release `pluginrel_6b1b88faf76c8191a377e208c49537b1`, plugin ID `plugins_6b11b626bd048191996b666340cee27c` (private USER scope).  
**Snapshot's own checkpoint label:** v0.3.8. The fact that the snapshot is still packaged in v0.3.22 does not make its historical states fresh acceptance evidence.

## 1. Baseline import and reconciliation

The historical `COMPLETION-STATUS.md` was recovered from the current private plugin package, not reconstructed from memory. Its header identifies the checkpoint as plugin v0.3.8. The package source reader returned the file at 29,747 bytes. The exact 306 item rows were reconciled against the canonical `a-z-program.md` from the same package release.

- Registry IDs: **306 unique**.
- Baseline rows: **306 unique**.
- Missing IDs: **0**.
- Extra IDs: **0**.
- Wording mismatches after Markdown-code formatting normalization: **0**.
- No item IDs or canonical wording were added, removed, merged, or renumbered.

### Imported state counts

| State | Count |
|---|---:|
| `DONE` | 24 |
| `IMPLEMENTED_NOT_VERIFIED` | 2 |
| `BLOCKED` | 1 |
| `NOT_STARTED` | 279 |
| **Total** | **306** |

These are imported historical baseline states, not a claim that all evidence has been freshly re-executed against plugin v0.3.22. The baseline itself limits its 24 DONE closures to the package/source acceptance scope and explicitly excludes fresh-session OAuth, MCP, repository, and Actions acceptance. Preserve those limits. No state was changed during initialization.

## 2. State semantics

Use exactly one current state per item:
- `DONE`: the item's own acceptance condition passed and complete evidence is recorded.
- `IMPLEMENTED_NOT_VERIFIED`: a concrete implementation exists but its acceptance check has not passed or was not run.
- `BLOCKED`: a specific missing source, permission, owner decision, or dependency prevents the next required action.
- `NOT_STARTED`: no implementation or acceptance attempt has been recorded.
- `NOT_APPLICABLE`: only after explicit owner approval and recorded rationale.

Do not infer completion from broad activity, a successful CI run, a proof for a different item, or the state of a neighboring item. A–Z engineering state is separate from owner acceptance.

## 3. Full 306-item ledger

| ID | State | Canonical item wording | Baseline evidence reference | Last transition / import | Limitation or blocker |
|---|---|---|---|---|---|
| `A01` | `DONE` | Зафиксировать официальное название `NAGAPLAS Engineering Assistant`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A02` | `DONE` | Зафиксировать назначение плагина. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A03` | `DONE` | Разделить функции инженерного помощника и независимого аудитора. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A04` | `DONE` | Зафиксировать, что плагин предназначен для разработки NAGAPLAS, а не только для чтения GitHub. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A05` | `DONE` | Зафиксировать владельца проекта и его право окончательного решения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A06` | `DONE` | Проверить описание, инструкции, метаданные и версию. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A07` | `DONE` | Установить единые правила обозначения доказательств. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `A08` | `IMPLEMENTED_NOT_VERIFIED` | Проверить отсутствие противоречий между системными инструкциями и отдельными Skills. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Host-level/system instruction set is not fully observable; global contradiction-free acceptance not claimed. |
| `B01` | `DONE` | Проверить основной `plugin.json`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B02` | `DONE` | Проверить `.codex-plugin/plugin.json`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B03` | `DONE` | Проверить `.mcp.json`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B04` | `DONE` | Проверить отдельный `mcp.json`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B05` | `DONE` | Установить, какая конфигурация действительно активна. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B06` | `DONE` | Проверить пути ко всем Skills. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B07` | `DONE` | Проверить ссылки между инструкциями и файлами. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B08` | `BLOCKED` | Проверить отсутствие дублирующих и конфликтующих конфигураций. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline blocker: duplicate inactive/active MCP declarations; package overlay cannot safely alter App-owned MCP configuration. |
| `B09` | `DONE` | Проверить сохранность всех файлов при обновлении. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `B10` | `DONE` | Проверить соответствие фактического пакета опубликованной версии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C01` | `DONE` | Установить фактическую текущую версию. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C02` | `DONE` | Проверить историю релизов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C03` | `IMPLEMENTED_NOT_VERIFIED` | Составить список изменений между версиями. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical changelog coverage incomplete for 0.1.0–0.3.6; missing change records not reconstructed. |
| `C04` | `DONE` | Проверить механизм обновления. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C05` | `DONE` | Исключить потерю Skills при обновлении. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C06` | `DONE` | Исключить случайную потерю MCP-подключений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C07` | `DONE` | Проверить корректность метаданных после обновления. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C08` | `DONE` | Установить правило изменения версии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `C09` | `DONE` | Провести контрольное чтение файлов после публикации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Historical snapshot state imported unchanged; no new acceptance claim. |
| `D01` | `NOT_STARTED` | Проверить GitHub OAuth. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D02` | `NOT_STARTED` | Проверить авторизацию в новой сессии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D03` | `NOT_STARTED` | Проверить повторную авторизацию после истечения токена. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D04` | `NOT_STARTED` | Проверить обработку отказа авторизации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D05` | `NOT_STARTED` | Проверить доступ к нужной организации и репозиторию. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D06` | `NOT_STARTED` | Проверить реальные права чтения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D07` | `NOT_STARTED` | Проверить реальные права записи. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D08` | `NOT_STARTED` | Проверить права GitHub Actions отдельно. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D09` | `NOT_STARTED` | Проверить, что плагин не использует несанкционированные аккаунты. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `D10` | `NOT_STARTED` | Проверить обработку ошибок доступа. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E01` | `NOT_STARTED` | Получение информации о репозитории. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E02` | `NOT_STARTED` | Чтение дерева файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E03` | `NOT_STARTED` | Чтение исходников C++. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E04` | `NOT_STARTED` | Чтение Kotlin. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E05` | `NOT_STARTED` | Чтение CMake. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E06` | `NOT_STARTED` | Чтение Gradle. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E07` | `NOT_STARTED` | Чтение GitHub Actions YAML. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E08` | `NOT_STARTED` | Чтение документации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E09` | `NOT_STARTED` | Чтение тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E10` | `NOT_STARTED` | Чтение конфигураций. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E11` | `NOT_STARTED` | Поиск по коду. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E12` | `NOT_STARTED` | Поиск по истории изменений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E13` | `NOT_STARTED` | Чтение конкретных коммитов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E14` | `NOT_STARTED` | Чтение веток. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E15` | `NOT_STARTED` | Чтение PR и комментариев. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `E16` | `NOT_STARTED` | Проверка актуальности полученных данных. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F01` | `NOT_STARTED` | Просмотр веток. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F02` | `NOT_STARTED` | Сравнение веток. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F03` | `NOT_STARTED` | Просмотр коммитов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F04` | `NOT_STARTED` | Анализ diff. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F05` | `NOT_STARTED` | Создание рабочей ветки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F06` | `NOT_STARTED` | Подготовка изменений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F07` | `NOT_STARTED` | Создание коммита. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F08` | `NOT_STARTED` | Создание PR. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F09` | `NOT_STARTED` | Обновление PR. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F10` | `NOT_STARTED` | Просмотр конфликтов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F11` | `NOT_STARTED` | Анализ конфликтов слияния. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `F12` | `NOT_STARTED` | Проверка соответствия изменения поставленной задаче. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G01` | `NOT_STARTED` | Проверить доступ к Actions MCP. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G02` | `NOT_STARTED` | Проверить, что Actions MCP действительно активен в конфигурации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G03` | `NOT_STARTED` | Получить список workflows. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G04` | `NOT_STARTED` | Читать YAML каждого workflow. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G05` | `NOT_STARTED` | Читать историю запусков. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G06` | `NOT_STARTED` | Получать состояние выполнения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G07` | `NOT_STARTED` | Читать jobs. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G08` | `NOT_STARTED` | Читать отдельные steps. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G09` | `NOT_STARTED` | Получать логи. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G10` | `NOT_STARTED` | Читать ошибки компиляции. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G11` | `NOT_STARTED` | Читать результаты CTest. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G12` | `NOT_STARTED` | Получать artifacts. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G13` | `NOT_STARTED` | Скачивать artifacts. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G14` | `NOT_STARTED` | Проверять SHA коммита, на котором выполнялась сборка. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `G15` | `NOT_STARTED` | Различать успешную сборку и успешные тесты. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H01` | `NOT_STARTED` | Проверить наличие `workflow_dispatch` в нужных workflows. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H02` | `NOT_STARTED` | Проверить наличие реального инструмента запуска workflow. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H03` | `NOT_STARTED` | Проверить его доступность именно через подключение плагина. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H04` | `NOT_STARTED` | Проверить передачу параметров. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H05` | `NOT_STARTED` | Проверить выбор ветки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H06` | `NOT_STARTED` | Проверить выбор конкретного commit SHA. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H07` | `NOT_STARTED` | Проверить получение ID запущенного workflow. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H08` | `NOT_STARTED` | Проверить отслеживание выполнения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H09` | `NOT_STARTED` | Проверить получение итогового статуса. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H10` | `NOT_STARTED` | Проверить обработку неудачного запуска. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H11` | `NOT_STARTED` | Проверить повторный запуск только неудачных jobs. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `H12` | `NOT_STARTED` | Проверить защиту от случайного запуска не того workflow. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I01` | `NOT_STARTED` | Запуск Native C++ build. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I02` | `NOT_STARTED` | Запуск CMake. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I03` | `NOT_STARTED` | Запуск CTest. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I04` | `NOT_STARTED` | Запуск Kotlin core tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I05` | `NOT_STARTED` | Запуск Android tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I06` | `NOT_STARTED` | Запуск APK assembly. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I07` | `NOT_STARTED` | Получение APK. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I08` | `NOT_STARTED` | Проверка SHA сборки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I09` | `NOT_STARTED` | Проверка artifacts. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I10` | `NOT_STARTED` | Сопоставление результата сборки с исходным commit. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I11` | `NOT_STARTED` | Формирование отчёта. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `I12` | `NOT_STARTED` | Разделение ошибок инфраструктуры и ошибок приложения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J01` | `NOT_STARTED` | Анализ архитектуры NAGAPLAS. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J02` | `NOT_STARTED` | Анализ модулей. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J03` | `NOT_STARTED` | Анализ зависимостей. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J04` | `NOT_STARTED` | Анализ потоков данных. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J05` | `NOT_STARTED` | Анализ границ ответственности. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J06` | `NOT_STARTED` | Анализ SSOT. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J07` | `NOT_STARTED` | Выявление дублирования логики. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J08` | `NOT_STARTED` | Выявление архитектурных противоречий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J09` | `NOT_STARTED` | Проверка соответствия реализации архитектурным документам. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `J10` | `NOT_STARTED` | Анализ влияния изменений на остальные модули. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K01` | `NOT_STARTED` | Проверка соответствия C++20. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K02` | `NOT_STARTED` | Анализ заголовочных файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K03` | `NOT_STARTED` | Анализ исходников. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K04` | `NOT_STARTED` | Анализ владения памятью. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K05` | `NOT_STARTED` | Анализ RAII. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K06` | `NOT_STARTED` | Анализ потокобезопасности. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K07` | `NOT_STARTED` | Анализ mutex и синхронизации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K08` | `NOT_STARTED` | Анализ исключений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K09` | `NOT_STARTED` | Анализ ошибок. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K10` | `NOT_STARTED` | Анализ API. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K11` | `NOT_STARTED` | Поиск заглушек и фиктивной реализации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K12` | `NOT_STARTED` | Проверка отсутствия `TODO/FIXME` в запрещённых местах. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K13` | `NOT_STARTED` | Проверка предупреждений компилятора. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K14` | `NOT_STARTED` | Проверка поведения при граничных условиях. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `K15` | `NOT_STARTED` | Анализ производительности. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L01` | `NOT_STARTED` | Проверка математической корректности алгоритмов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L02` | `NOT_STARTED` | Анализ точности вычислений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L03` | `NOT_STARTED` | Анализ floating-point ошибок. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L04` | `NOT_STARTED` | Проверка переполнения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L05` | `NOT_STARTED` | Проверка underflow. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L06` | `NOT_STARTED` | Проверка устойчивости геометрических операций. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L07` | `NOT_STARTED` | Проверка пересечений отрезков. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L08` | `NOT_STARTED` | Проверка проекций. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L09` | `NOT_STARTED` | Проверка расстояний. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L10` | `NOT_STARTED` | Проверка коллинеарности. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L11` | `NOT_STARTED` | Проверка ориентации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L12` | `NOT_STARTED` | Проверка допусков. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L13` | `NOT_STARTED` | Проверка snap. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L14` | `NOT_STARTED` | Проверка L/T/X-соединений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L15` | `NOT_STARTED` | Проверка узловой топологии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L16` | `NOT_STARTED` | Проверка вырожденных случаев. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L17` | `NOT_STARTED` | Независимые математические оракулы. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `L18` | `NOT_STARTED` | Поиск контрпримеров. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M01` | `NOT_STARTED` | Анализ модели проекта. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M02` | `NOT_STARTED` | Анализ стен. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M03` | `NOT_STARTED` | Анализ узлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M04` | `NOT_STARTED` | Анализ соединений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M05` | `NOT_STARTED` | Анализ уровней. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M06` | `NOT_STARTED` | Анализ размеров. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M07` | `NOT_STARTED` | Анализ координат. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M08` | `NOT_STARTED` | Анализ геометрических ограничений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M09` | `NOT_STARTED` | Проверка сохранения модели. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M10` | `NOT_STARTED` | Проверка восстановления проекта. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M11` | `NOT_STARTED` | Проверка совместимости формата `.nagaplas`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `M12` | `NOT_STARTED` | Проверка целостности модели после редактирования. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N01` | `NOT_STARTED` | Анализ Kotlin-слоя. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N02` | `NOT_STARTED` | Проверка JNI. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N03` | `NOT_STARTED` | Проверка Native/Kotlin parity. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N04` | `NOT_STARTED` | Проверка передачи данных. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N05` | `NOT_STARTED` | Проверка потоков. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N06` | `NOT_STARTED` | Проверка жизненного цикла Android. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N07` | `NOT_STARTED` | Проверка инициализации Native Core. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N08` | `NOT_STARTED` | Проверка закрытия и сброса состояния. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N09` | `NOT_STARTED` | Проверка отсутствия дублирования бизнес-логики. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `N10` | `NOT_STARTED` | Проверка отсутствия Kotlin как геометрического SSOT. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O01` | `NOT_STARTED` | Unit tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O02` | `NOT_STARTED` | Integration tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O03` | `NOT_STARTED` | Regression tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O04` | `NOT_STARTED` | Property-based tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O05` | `NOT_STARTED` | Differential tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O06` | `NOT_STARTED` | Metamorphic tests. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O07` | `NOT_STARTED` | Exact mathematical oracle. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O08` | `NOT_STARTED` | Native/Kotlin parity. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O09` | `NOT_STARTED` | Независимость тестового oracle. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O10` | `NOT_STARTED` | Проверка полноты тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O11` | `NOT_STARTED` | Проверка воспроизводимости. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O12` | `NOT_STARTED` | Анализ ложноположительных результатов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O13` | `NOT_STARTED` | Анализ ложноотрицательных результатов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O14` | `NOT_STARTED` | Проверка регрессий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `O15` | `NOT_STARTED` | Контроль неизменности эталонных данных. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P01` | `NOT_STARTED` | Выделение требований из документации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P02` | `NOT_STARTED` | Нумерация требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P03` | `NOT_STARTED` | Разделение нормативных и ненормативных требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P04` | `NOT_STARTED` | Прослеживаемость требований до кода. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P05` | `NOT_STARTED` | Прослеживаемость требований до тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P06` | `NOT_STARTED` | Поиск противоречий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P07` | `NOT_STARTED` | Выявление неопределённых требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P08` | `NOT_STARTED` | Запрет на самостоятельное изобретение нормативных требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P09` | `NOT_STARTED` | Контроль изменений требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `P10` | `NOT_STARTED` | Проверка полноты реализации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q01` | `NOT_STARTED` | Подготовка технических спецификаций. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q02` | `NOT_STARTED` | Формализация алгоритмов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q03` | `NOT_STARTED` | Определение инвариантов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q04` | `NOT_STARTED` | Определение предусловий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q05` | `NOT_STARTED` | Определение постусловий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q06` | `NOT_STARTED` | Определение ошибок. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q07` | `NOT_STARTED` | Определение состояний. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q08` | `NOT_STARTED` | Формирование acceptance criteria. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q09` | `NOT_STARTED` | Подготовка тестовых оракулов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Q10` | `NOT_STARTED` | Независимый анализ реализуемости. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R01` | `NOT_STARTED` | Разбиение задач на ограниченные этапы. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R02` | `NOT_STARTED` | Фиксация исходного состояния. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R03` | `NOT_STARTED` | Определение затрагиваемых файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R04` | `NOT_STARTED` | Определение разрешённых изменений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R05` | `NOT_STARTED` | Подготовка плана реализации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R06` | `NOT_STARTED` | Проверка плана до изменений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R07` | `NOT_STARTED` | Реализация в отдельной ветке. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R08` | `NOT_STARTED` | Проверка diff. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R09` | `NOT_STARTED` | Запуск тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R10` | `NOT_STARTED` | Анализ результатов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R11` | `NOT_STARTED` | Подготовка PR. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `R12` | `NOT_STARTED` | Отчёт о выполненной работе. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S01` | `NOT_STARTED` | Источник каждого фактического утверждения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S02` | `NOT_STARTED` | Привязка результата к commit SHA. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S03` | `NOT_STARTED` | Привязка CI к commit SHA. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S04` | `NOT_STARTED` | Проверка времени получения данных. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S05` | `NOT_STARTED` | Разделение исходного факта и вывода. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S06` | `NOT_STARTED` | Разделение гипотезы и доказанного результата. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S07` | `NOT_STARTED` | Сохранение логов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S08` | `NOT_STARTED` | Сохранение тестовых результатов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S09` | `NOT_STARTED` | Сохранение ссылок на PR и CI. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `S10` | `NOT_STARTED` | Проверка независимости доказательств. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T01` | `NOT_STARTED` | Отчёт о каждом этапе. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T02` | `NOT_STARTED` | Перечень проверенных файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T03` | `NOT_STARTED` | Перечень изменённых файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T04` | `NOT_STARTED` | Перечень неизменённых файлов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T05` | `NOT_STARTED` | Список тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T06` | `NOT_STARTED` | Результаты тестов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T07` | `NOT_STARTED` | Список обнаруженных дефектов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T08` | `NOT_STARTED` | Список нерешённых вопросов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T09` | `NOT_STARTED` | Список рисков. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `T10` | `NOT_STARTED` | Точная контрольная точка проекта. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U01` | `NOT_STARTED` | Запрет несанкционированного изменения `main`. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U02` | `NOT_STARTED` | Запрет несанкционированного merge. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U03` | `NOT_STARTED` | Запрет несанкционированного release. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U04` | `NOT_STARTED` | Запрет удаления репозитория и веток. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U05` | `NOT_STARTED` | Запрет изменения настроек защиты веток. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U06` | `NOT_STARTED` | Запрет публикации APK без разрешения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U07` | `NOT_STARTED` | Запрет деплоя без разрешения. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U08` | `NOT_STARTED` | Проверка прав каждого действия. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U09` | `NOT_STARTED` | Запись всех изменений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `U10` | `NOT_STARTED` | Контроль сторонних инструкций в репозитории. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V01` | `NOT_STARTED` | Запрет выдавать успешный CI за доказательство корректности всей архитектуры. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V02` | `NOT_STARTED` | Запрет считать компиляцию доказательством правильной геометрии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V03` | `NOT_STARTED` | Запрет изменять эталонные тесты ради прохождения CI. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V04` | `NOT_STARTED` | Запрет ослаблять строгие parity-проверки ради зелёного статуса. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V05` | `NOT_STARTED` | Запрет скрывать ошибки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V06` | `NOT_STARTED` | Запрет выдавать непроверенный код за готовый. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V07` | `NOT_STARTED` | Запрет придумывать результаты тестирования. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V08` | `NOT_STARTED` | Запрет придумывать источники. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V09` | `NOT_STARTED` | Проверка независимости oracle. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `V10` | `NOT_STARTED` | Проверка соответствия отчёта реальным логам. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W01` | `NOT_STARTED` | Проверка архитектурных решений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W02` | `NOT_STARTED` | Red-team анализ. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W03` | `NOT_STARTED` | Анализ отказов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W04` | `NOT_STARTED` | Поиск скрытых предположений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W05` | `NOT_STARTED` | Поиск контрпримеров. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W06` | `NOT_STARTED` | Проверка полноты требований. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W07` | `NOT_STARTED` | Проверка корректности тестовых критериев. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W08` | `NOT_STARTED` | Проверка воспроизводимости аудита. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W09` | `NOT_STARTED` | Проверка происхождения доказательств. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `W10` | `NOT_STARTED` | Отдельная граница между разработкой и независимым аудитом. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X01` | `NOT_STARTED` | Изучить новый репозиторий. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X02` | `NOT_STARTED` | Восстановить архитектурный контекст. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X03` | `NOT_STARTED` | Найти дефект. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X04` | `NOT_STARTED` | Подготовить доказательство дефекта. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X05` | `NOT_STARTED` | Предложить исправление. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X06` | `NOT_STARTED` | Проверить исправление. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X07` | `NOT_STARTED` | Подготовить тест. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X08` | `NOT_STARTED` | Запустить сборку. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X09` | `NOT_STARTED` | Получить APK. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X10` | `NOT_STARTED` | Проанализировать CI. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X11` | `NOT_STARTED` | Создать PR. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X12` | `NOT_STARTED` | Продолжить работу с контрольной точки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X13` | `NOT_STARTED` | Сравнить новую реализацию с предыдущей. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X14` | `NOT_STARTED` | Проверить регрессии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `X15` | `NOT_STARTED` | Подготовить итоговый инженерный отчёт. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y01` | `NOT_STARTED` | Фиксация текущей задачи. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y02` | `NOT_STARTED` | Фиксация текущей ветки. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y03` | `NOT_STARTED` | Фиксация commit SHA. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y04` | `NOT_STARTED` | Фиксация последнего CI. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y05` | `NOT_STARTED` | Фиксация незакрытых дефектов. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y06` | `NOT_STARTED` | Фиксация принятых решений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y07` | `NOT_STARTED` | Фиксация отклонённых решений. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y08` | `NOT_STARTED` | Фиксация заблокированных задач. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y09` | `NOT_STARTED` | Восстановление контекста в новой сессии. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Y10` | `NOT_STARTED` | Проверка актуальности сохранённой информации. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z01` | `NOT_STARTED` | Новая сессия | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z02` | `NOT_STARTED` | OAuth | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z03` | `NOT_STARTED` | Repository MCP | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z04` | `NOT_STARTED` | Actions MCP | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z05` | `NOT_STARTED` | Workflow discovery | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z06` | `NOT_STARTED` | Workflow dispatch | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z07` | `NOT_STARTED` | Logs | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z08` | `NOT_STARTED` | Artifacts | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z09` | `NOT_STARTED` | C++ audit | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z10` | `NOT_STARTED` | Geometry audit | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z11` | `NOT_STARTED` | Tests | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z12` | `NOT_STARTED` | PR workflow | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z13` | `NOT_STARTED` | Safety | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z14` | `NOT_STARTED` | Recovery | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |
| `Z15` | `NOT_STARTED` | Final report | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md` | Baseline import 2026-12-13; original transition date not recorded | Baseline explicitly states no acceptance procedure was recorded for this item. |

## 4. ADR-006 Stage 3 activity mapping (no state transitions)

The following A–Z items were materially exercised by the ADR-006 Stage 3 research checkpoint recorded on 2026-12-13. This mapping is an activity/evidence index only. It does **not** change any imported item state and does not imply that the item's complete acceptance condition has passed.

| ID | Activity evidence / limitation |
|---|---|
| `L01` | Formal mathematical correctness claims under explicit premises. |
| `L17` | Independent exact-rational reference-oracle construction and comparison boundaries. |
| `L18` | Exact counterexamples for scalar-only short-wall acceptance and asymmetric overlap. |
| `O01` | Unit-level research tests added and executed. |
| `O03` | Regression suite executed on identified CI commits. |
| `O07` | Fraction-based exact mathematical oracle used for finite fixtures. |
| `O09` | Oracle separated from production geometry; production conformance remains untested. |
| `O11` | Reproducible CI evidence bound to exact commit SHA and workflow run. |
| `P03` | Normative source, candidate proposals, proof results, and owner decisions kept separate. |
| `P07` | Unresolved cutoff, seam, contact, and overlap semantics recorded as underspecified. |
| `P08` | No missing normative rule invented to close R-10/R-27. |
| `P09` | Candidate revisions and evidence addenda retained with provenance. |
| `Q02` | Oblique trim and short-wall regimes formalized. |
| `Q03` | Sidewise gap and weighted-centreline invariants stated and proved under premises. |
| `Q08` | Finite research acceptance conditions defined for exact rational fixtures. |
| `Q09` | Independent rational oracle fixtures and adversarial tests prepared. |
| `R01` | Work bounded to Stage 3; later stages not entered. |
| `R02` | Exact branch baseline and commit SHA recorded. |
| `R03` | Changed files enumerated in commits and PR diff. |
| `R04` | Source parts, production code, and protected main excluded. |
| `R07` | Changes isolated on the authorized engineering feature branch. |
| `R08` | PR diff and branch head inspected. |
| `R09` | Syntax validation and regression suite executed. |
| `R10` | CI output and test logs inspected against exact SHA. |
| `R11` | Changes delivered through Draft PR #81. |
| `R12` | Engineering results and remaining blockers reported. |
| `S01` | Claims tied to source artifacts, proof dossiers, or CI logs. |
| `S02` | Research artifacts bound to commit SHA. |
| `S03` | CI runs bound to exact head SHA. |
| `S05` | Observed facts distinguished from mathematical inference and policy choices. |
| `S06` | PROVEN, VERIFIED, UNDERSPECIFIED, and NOT EXECUTED kept distinct. |
| `S07` | CI logs retained by GitHub Actions. |
| `S08` | Test totals and exact test names inspected in logs. |
| `S09` | PR and workflow URLs retained. |
| `T01` | Stage 3 checkpoint report prepared. |
| `T02` | Relevant source and evidence files read. |
| `T03` | Changed files identified in commits. |
| `T05` | Test methods and regression suite identified. |
| `T06` | Terminal test results inspected. |
| `T08` | Owner decisions and unresolved requirements recorded. |
| `T09` | Solver, ownership, and production-conformance risks recorded. |
| `T10` | Exact branch and commit checkpoint recorded. |
| `U01` | EAX main was not modified. |
| `U02` | No PR was merged. |
| `V01` | CI success not represented as full geometry or architecture proof. |
| `V03` | Existing reference tests were not weakened to obtain green CI. |
| `V06` | Research oracle not represented as production implementation. |
| `V07` | Test results taken from observed CI logs. |
| `V08` | No sources or evidence invented. |
| `V09` | Research oracle separation and its limits explicitly recorded. |
| `V10` | Reported test counts checked against exact workflow logs. |
| `W04` | Hidden coordinate-frame and width assumptions challenged. |
| `W05` | Scalar-only counterexamples constructed. |
| `W06` | Unresolved R-10/R-27 and owner-policy gaps preserved. |
| `W07` | Short-wall regime conditions and test assertions specified. |
| `W09` | Artifact, branch, SHA, and CI provenance retained. |
| `W10` | Engineering CI explicitly distinguished from independent audit. |
| `X04` | Scalar compatibility defect established by exact counterexample. |
| `X07` | Exact-rational regression tests added. |
| `X10` | CI results inspected. |
| `X11` | Draft PR updated. |
| `X12` | Work resumed from the archived ADR-006 checkpoint. |
| `X14` | Full regression suite exercised. |
| `X15` | Engineering report and proof dossiers updated. |
| `Y01` | Active task and Stage 3 scope recorded. |
| `Y02` | Working branch recorded. |
| `Y03` | Exact commit SHA recorded. |
| `Y04` | Latest applicable CI run recorded. |
| `Y05` | Open technical defects and unresolved policies recorded. |
| `Y06` | Accepted mathematical conclusions distinguished from proposals. |
| `Y07` | Rejected scalar-only sufficiency and unapproved alternatives retained. |
| `Y08` | Blocked owner decisions and audit work recorded. |
| `Y09` | Conversation and repository checkpoint recovered. |
| `Y10` | Live branch, files, PRs, and CI re-read before reporting. |

**Research evidence anchors:** EAX branch `engineering/adr006-candidate-contract-20261212`, head `519c064972015c3267f6f298eea129f2600a94d5`; PR #81; CI run `49088868157` (258 tests, validate SUCCESS, analyze SKIPPED); Candidate Rev 2.7; Stage 3 asymmetric-port and short-wall proof dossiers. Production geometry conformance, independent auditor acceptance, owner policy decisions, and implementation authorization remain open.

**Additional Stage 3 evidence (EC-ADR006-20261213-16):** exact segment/convex-footprint clipping for fixed rational oblique ports; 15/15 new test methods CI-VERIFIED on commit 09b48ae5ac73458a03776e48f7c1bb99e69713e9, run 49112821169; full suite 280 tests PASS. Activity mapping only, no state transitions. Relevant existing mappings: L01, L17, O01, O07, O09, P03, P07, P08, Q02, Q03, Q08, Q09, S01, S05, S06, W04, W05, W06, W09, V06, V08, V09, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-17):** exact primal/dual optimality witnesses and normalized Farkas infeasibility witnesses for every finite rational active-piece assignment; independent constraint reconstruction/verifier; five dedicated regression methods. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O03, O07, O09, O11, P03, P07, P08, P09, Q02, Q03, Q08, Q09, S01, S02, S03, S05, S06, S07, S08, S09, V01, V06, V07, V08, V09, V10, W04, W05, W06, W09, W10, Y03, Y04, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-18):** primary maximum-slack primal/dual and Farkas certificate bundle, independently reconstructed and verified on bounded exact-rational multi-pair LP fixtures; exact commit d1794fc33e3d30a34ea45002b0ff4cad972a12be; workflow run 49117496753; 286 tests PASS, including six dedicated certificate methods. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O03, O07, O09, O11, P03, P07, P08, P09, Q02, Q03, Q08, Q09, S01, S02, S03, S05, S06, S07, S08, S09, V01, V06, V07, V08, V09, V10, W04, W05, W06, W09, W10, Y03, Y04, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-19):** exact dyadic endpoint decoding and pair-local Q(sqrt(D)) direction arithmetic/sign primitive; general real-algebraic compositum and safe branch-and-bound design proposal; CI pending at event creation. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O07, O09, P03, P07, P08, Q02, Q03, Q08, Q09, S01, S05, S06, W04, W05, W06, W09, V06, V08, V09, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-20):** pair-local Q(sqrt(D)) direction primitive and exact dyadic endpoint decoding CI-VERIFIED on commit 03bb2dd892c11861212c05f84826ab6f032f925b, workflow run 49118643366; 297 tests PASS including 11 dedicated methods. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O07, O09, P03, P07, P08, Q02, Q03, Q08, Q09, S01, S05, S06, W04, W05, W06, W09, V06, V08, V09, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-21):** multiquadratic compositum arithmetic with exact square-class dependency reduction and recursive exact sign, CI-VERIFIED on commit 9edf235be34d601537f68605d826c9625de7dd56, run 49119236543; 308 tests PASS including 11 compositum methods. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O07, O09, P03, P07, P08, Q02, Q03, Q08, Q09, S01, S05, S06, W04, W05, W06, W09, V06, V08, V09, Y05, Y06, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-22):** exact dyadic endpoint-to-active-piece pipeline and pairwise multiquadratic active-piece oracle CI-VERIFIED on commit a80739d3bcee9520a571f51437a062f873a44bc7, run 49120049880; 317 tests PASS, including eight dedicated active-piece integration methods. Activity mapping only, no A–Z state transition. Relevant existing mappings: L01, L17, O01, O07, O09, P03, P07, P08, Q02, Q03, Q08, Q09, S01, S05, S06, W04, W05, W06, W09, V06, V08, V09, Y05, Y06, Y10.

**A–Z activity mapping for EC-16 through EC-23:** A03, A07, E13, E14, E15, E16, F05, F06, F07, F08, F09, F12, G06, G07, G08, G09, G14, G15, L01, L17, O01, O03, O07, O09, O11, P03, P07, P08, P09, Q02, Q03, Q08, Q09, R01, R02, R03, R04, R05, R07, R08, R09, R10, R11, R12, S01, S02, S03, S05, S06, S07, S08, S09, S10, T01, T02, T03, T05, T06, T08, T09, T10, U01, U02, U08, U09, V01, V06, V07, V08, V09, V10, W04, W05, W06, W07, W08, W09, W10, X03, X04, X05, X06, X07, X10, X11, X12, Y01, Y02, Y03, Y04, Y05, Y06, Y08, Y09, Y10. This is activity mapping only, not acceptance. No A–Z item state transition occurred.



**Additional Stage 3 evidence (EC-ADR006-20261213-24):** shared multiquadratic field for directed pair sets; deterministic pair-ID order, both directions required, reverse cosine/cross-sign and per-edge half-thickness consistency checked; exact commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92, run 49121392910; 325 tests PASS, including eight dedicated pair-set tests. Activity mapping only, no state transition. Relevant existing mappings: L01, L17, O01, O03, O07, O09, O11, P03, P07, P08, Q02, Q03, Q08, Q09, R01, R02, R03, R04, R05, R07, R08, R09, R10, R11, R12, S01, S02, S03, S05, S06, S07, S08, S09, S10, T01, T02, T03, T05, T06, T08, T09, T10, V01, V06, V07, V08, V09, V10, W04, W05, W06, W07, W08, W09, W10, X03, X04, X05, X06, X07, X10, X11, X12, Y01, Y02, Y03, Y04, Y05, Y06, Y08, Y09, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-25):** separate multiquadratic coupled-LP reference path; exact field constraint assembly and Gaussian vertex enumeration; exact Q(sqrt(2)) optimum candidate; rational-field comparison against the existing rational solver; two-independent-radical shared-field assembly with explicit cap and NOT CERTIFIED; commit 7bae4a8660cf59f7fd16127f7a22264663acf867, run 49139865261, 332 tests PASS, seven dedicated methods PASS. Analyze SKIPPED. Activity mapping only, no state transition; the multi-radical vertex search, algebraic certificates and independent verifier remain OPEN. Relevant IDs: L01, O01, O03, O07, O11, S01, S02, S05, S06, V01, V06, V08, W09, Y03, Y04, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-26):** aggregate exact-search budget added to the algebraic coupled-LP reference path; assignment-count × candidate-bases preflight cap, separate per-assignment and total limits, invalid boolean limit rejection; exact code/test commit 5960f0ce22aa8b8277cb2bc26d6958e69a6186b5, run 49140922668, 333 tests PASS, eight dedicated methods PASS. Activity mapping only, no A–Z state transition. Relevant IDs: O01, O03, O07, O11, S01, S02, S05, S06, V01, V06, V08, W09, Y03, Y04, Y10.

**Additional Stage 3 evidence (EC-ADR006-20261213-27):** explicit algebraic primal-feasibility, dual-optimality and normalized Farkas proof objects for every finite active-piece assignment; independent exact verifier reconstructs the LP and validates the field basis, all assignments and the global primary delta optimum. Exact code/test commit a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6, run 49144652133, validate SUCCESS, 343 tests in 76.472 seconds, all 10 algebraic certificate methods PASS, all 8 algebraic vertex methods PASS, all 7 ledger integrity methods PASS; analyze SKIPPED. Primary delta only; secondary tie-break and branch-and-bound remain open. No A–Z state transition. Relevant IDs: L01, L17, L18, O01, O03, O07, O09, O11, O14, P04, P05, Q02, Q03, Q05, Q08, Q09, R07, R08, R09, R10, R11, R12, S01, S02, S03, S05, S06, S07, S08, S09, S10, V01, V06, V07, V09, V10, W04, W05, W07, W08, W09, X03, X04, X05, X06, X07, X10, X14, X15, Y03, Y04, Y05, Y10.



### NCGS Independent Audit Activity Mapping (2026-12-14; no A–Z state transitions)

This mapping records material exercise of A–Z items by NCGS audit work HRA-014 through HRA-017. It is an activity/evidence index only. It does **not** mean any item's complete acceptance condition passed, and no imported state is changed.

| ID | NCGS audit activity / limitation |
|---|---|
| `L01` | HRA-016 quorum-intersection inequalities and HRA-017 §24.4 byte-level hash rule formally specified; no NAGAPLAS geometry algorithm audited. |
| `L17` | HRA-016 brute-force subset enumeration provides an independent combinatorial oracle for the quorum intersection formula; production geometry oracle independence remains outside this scope. |
| `L18` | Counterexample 2-of-3 with one Byzantine replica: minimum quorum intersection is one, possibly only the Byzantine replica. |
| `O01` | HRA-014, HRA-015, HRA-016 and HRA-017 added unit-level research tests; exact-head suite passed on NCGS PR head e0777f24. |
| `O03` | Regression suites executed across corrected HRA-014/015 and HRA-016/017 revisions; failed T-233 fixture retained and corrected. |
| `O07` | Exact combinatorial enumeration checked quorum intersection; §24.4 canonical byte transform checked by independent hash output. |
| `O09` | Oracle boundaries explicitly recorded; arithmetic oracle is methodologically separate, but deployed witness custody independence remains NOT ESTABLISHED. |
| `O11` | Exact commit SHA and workflow IDs bind repeatable results. |
| `O14` | Regression checks include crash windows, retry, cross-process race, source-hash edge cases and register reconciliation. |
| `P03` | Normative Documents source separated from EAX research prototypes, source mirrors, and non-normative witness/quorum proposals. |
| `P04` | F-017/F-018 and §24.4/§27 traced to specific EAX model, canonicalizer and test artifacts; no production implementation claim. |
| `P05` | Master Test Register updated through T-267 with exact requirement and evidence links. |
| `P06` | Source-copy one-line drift and unaccounted MTR ID ranges 081–091 and 107–126 recorded; not silently normalized. |
| `P07` | F-018 trust-domain, durable witness, anti-rollback and view-change requirements remain open/underspecified. |
| `P08` | No new normative requirement or owner policy invented; Documents source unchanged. |
| `P09` | All research changes isolated to authorized EAX research branch; exact findings, failed runs and corrective history retained. |
| `Q01` | HRA-014 through HRA-017 specify witness model, SQLite prototype, quorum arithmetic and source hash procedure. |
| `Q02` | Quorum formula and §24.4 canonicalization formalized. |
| `Q03` | Sequence/head continuity, one-vote-per-sequence and quorum-intersection invariants specified. |
| `Q04` | Expected-head, stream identity, sequence and predecessor preconditions exercised. |
| `Q05` | Atomic event/metadata update, receipt and idempotent retry postconditions tested in prototype. |
| `Q06` | Stale head, duplicate event, invalid JSON, tamper, invalid UTF-8 and quorum errors specified/tested. |
| `Q07` | Witness prepare/commit/recovery and vote-lock states modeled; full distributed view-change remains open. |
| `Q08` | Finite acceptance conditions added to MTR T-199..T-267. |
| `Q09` | Exhaustive quorum subset oracle and exact §24.4 SHA-256 oracle implemented. |
| `Q10` | Feasibility condition n≥3f+1 derived for Byzantine safety plus f-unavailable liveness; no topology selected. |
| `R01` | Research divided into bounded HRA-014..HRA-017 deliverables, preserving prior checkpoint. |
| `R02` | Prior EAX and Documents baselines, source blob and exact branch heads recorded. |
| `R03` | Changed files and commit contents inspected. |
| `R04` | Only EAX research artifacts and this operational activity ledger changed; Documents source/main excluded. |
| `R07` | NCGS research remains isolated on research/ncgs-governance-audit-20261213. |
| `R08` | Commit diffs and PR #96 head inspected; duplicate register rows corrected and read back. |
| `R09` | Unit, regression, crash-injection and source canonicalization tests executed. |
| `R10` | Push, NCGS PR and GigaChat Runner logs inspected at exact SHA. |
| `R11` | Research delivered through existing Draft PR #96; no merge. |
| `R12` | HRA reports, evidence, change ledger, findings and handoff updated. |
| `S01` | Factual claims bound to Documents source, EAX blobs, CI logs and archived records. |
| `S02` | Research and evidence bound to exact commit SHA. |
| `S03` | CI checkout and PR merge parents verified against exact SHA. |
| `S05` | Observed, inferred and hypothetical findings distinguished; T-233 root cause marked inferred. |
| `S06` | PROVEN quorum arithmetic separated from VERIFIED CI, OBSERVED test results and UNKNOWN production custody. |
| `S07` | Failed and successful workflow logs retained. |
| `S08` | Test counts and specific test outcomes recorded. |
| `S09` | PR #96 and workflow run IDs recorded in evidence register. |
| `S10` | Oracle and trust-domain independence limits explicitly recorded as NOT ESTABLISHED. |
| `T01` | Checkpoint reports HRA-014..HRA-017 prepared. |
| `T02` | Normative source, EAX mirrors, reports, tests, ledger and evidence files read. |
| `T03` | Changed files identified in exact commits. |
| `T05` | T-199..T-267 test specifications and implementations registered. |
| `T06` | Exact terminal outcomes and failed T-233 first run retained. |
| `T08` | Owner policy, independent custody, metadata sidecar and MTR ID gaps remain open. |
| `T09` | Same-host witness risk, anti-rollback, view-change and source provenance risks recorded. |
| `T10` | Exact research branch, PR #96, source blob and CI checkpoint recorded. |
| `U01` | EAX main and Documents main were not modified. |
| `U02` | PR #96 and PR #4 remain open/draft; no PR merged. |
| `V01` | Green CI explicitly not treated as proof of full NCGS or production architecture. |
| `V03` | T-233 rollback assertion was not weakened; only restore fixture WAL/SHM cleanup was corrected. |
| `V06` | SQLite and quorum artifacts are labeled research prototypes, not production-ready. |
| `V07` | Test results are taken from observed workflow logs; timeout/failure not treated as PASS. |
| `V08` | Source references and historical IDs not invented; unexplained gaps remain UNKNOWN. |
| `V09` | Common-mode and trust-domain independence limits recorded. |
| `V10` | Reported test counts and checked-out SHAs matched against workflow logs. |
| `X10` | Push, PR and GigaChat CI outcomes analyzed. |
| `X12` | Work resumed from the archived NCGS checkpoint without resetting earlier evidence. |
| `X14` | Full configured regression suites passed on exact NCGS research head e0777f24. |
| `X15` | Independent audit reports, proof notes, findings and handoff updated. |
| `Y01` | NCGS audit scope and HRA sequence recorded. |
| `Y02` | Active NCGS research branch recorded. |
| `Y03` | Exact branch and code commit SHAs recorded. |
| `Y04` | Latest applicable CI runs recorded. |
| `Y05` | F-017/F-018, AC-016, MTR gaps and missing metadata sidecar remain visible. |
| `Y06` | Quorum arithmetic result distinguished from deployment proposal and owner policy. |
| `Y08` | Owner decisions on trust topology and lifecycle metadata remain blocked/not selected. |
| `Y09` | EAX conversation archive and prior research checkpoint recovered. |
| `Y10` | Current source, branches, PRs, files and CI re-read before reporting. |
| `Z14` | Cross-session conversation archive and repository checkpoint restored; sequence gaps explicitly retained. |

**NCGS evidence anchors:** research branch `research/ncgs-governance-audit-20261213`, head `e0777f24b24fac85a00b57844c7fc436f7e5d167`, Draft PR #96 OPEN / UNMERGED; Documents PR #4 OPEN / DRAFT / UNMERGED; normative source blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`; §24.4 spec_hash `75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a`. Latest exact-head runs: push `49258521293` (473 tests), NCGS PR `49258532918` (501 tests), GigaChat Runner PR `49258532940` (501 tests; analyze SKIPPED). Earlier dedicated evidence: HRA-014 E-066, HRA-015 E-068, HRA-016 E-070, HRA-017 E-073. Production witness custody, consensus, full NCGS acceptance and owner policy remain open.

## 5. Append-only transition history

| Date | Event | State changes | Evidence |
|---|---|---|---|
| 2026-12-13 | `AZ-LEDGER-BOOTSTRAP-001`: imported the historical v0.3.8 baseline into this operational ledger after exact 306-ID and wording reconciliation. | **None.** All 306 states preserved exactly as found in the baseline. | `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md`; `docs/engineering/a-z-program.md`; bootstrap commit containing this ledger. |
| 2026-12-13 | `ADR006-STAGE3-ACTIVITY-001`: mapped research activity to the item IDs listed in §4. | **None.** Activity mapping is not acceptance. | ADR-006 Candidate Rev 2.7, proof dossiers, exact-rational tests, CI run `49088868157`. |
| 2026-12-13 | `AZ-LEDGER-CI-VERIFY-001`: exact ledger reconciliation tests passed on commit `9cd4d00e12bfff52d238ea2cba37136549b18344`. | **None.** CI verifies ledger integrity only; no A–Z item state changed. | Workflow run `49098131496`; validate SUCCESS; 265 tests passed; all 7 `test_completion_ledger` methods `ok`; analyze SKIPPED. |
| 2026-12-13 | `ADR006-STAGE3-ALGEBRAIC-ACTIVE-PIECE-001`: pairwise multiquadratic active-piece integration and single-pair endpoint-to-piece wrapper. | **None.** Activity mapping is not acceptance. | Commit `a80739d3bcee9520a571f51437a062f873a44bc7`; run `49120049880`; validate SUCCESS; 317 tests PASS; eight active-piece methods PASS; analyze SKIPPED. |
| 2026-12-13 | `ADR006-STAGE3-MULTIQUADRATIC-COMPOSITUM-001`: exact multiquadratic compositum arithmetic, square-class dependency reduction, recursive sign, and exact CI verification. | **None.** Activity mapping is not acceptance. | Commit `9edf235be34d601537f68605d826c9625de7dd56`; run `49119236543`; validate SUCCESS; 308 tests PASS; 11 compositum tests PASS; analyze SKIPPED. |
| 2026-12-13 | `ADR006-STAGE3-PAIR-LOCAL-ALGEBRAIC-001`: exact pair-local quadratic-surd direction primitive; operator correction and exact CI verification. | **None.** Activity mapping is not acceptance. | Initial run `49118438430` failed one arithmetic test; correction commit `03bb2dd892c11861212c05f84826ab6f032f925b`; run `49118643366`; validate SUCCESS; 297 tests PASS; 11 quadratic-surd tests PASS; analyze SKIPPED. |
| 2026-12-13 | `ADR006-STAGE3-COUPLED-LP-CERTIFICATES-001`: exact primal/dual and Farkas certificate generation plus independent verifier; correction of verifier type-boundary defect. | **None.** Activity mapping is not acceptance. | Initial run `49117293556` failed four verifier tests; correction commit `d1794fc33e3d30a34ea45002b0ff4cad972a12be`; run `49117496753`; validate SUCCESS; 286 tests PASS; six certificate tests PASS; analyze SKIPPED. |
| 2026-12-13 | `ADR006-STAGE3-OBLIQUE-PORT-ORACLE-001`: added an exact-rational fixed-port/convex-footprint pairwise reference predicate and adversarial tests. | **None.** Activity mapping is not item acceptance. | `ADR006_STAGE3_OBLIQUE_PORT_PAIRWISE_ORACLE_20261213.md`; `.github/scripts/adr006_oblique_port_pairwise_oracle.py`; `.github/scripts/test_adr006_oblique_port_pairwise_oracle.py`; workflow run `49112821169`; exact head `09b48ae5ac73458a03776e48f7c1bb99e69713e9`; validate SUCCESS; 280 tests PASS, including all 15 new oracle tests; analyze SKIPPED. |

| 2026-12-13 | \`EC-ADR006-20261213-16\`: exact segment/convex-footprint clipping for fixed rational oblique ports. | **None.** Research activity only; no A–Z state transition. | Commit \`7539f8acb149400ee9902a9085f0af63250cf543\`; run \`49113069696\`; 280 tests PASS, including 15 oblique-port methods. |
| 2026-12-13 | \`EC-ADR006-20261213-17\`: primary-slack primal/dual and Farkas certificate generator plus independent verifier. | **None.** Research activity only; no A–Z state transition. | Initial run \`49117293556\` exposed four verifier defects; corrected commit \`d1794fc33e3d30a34ea45002b0ff4cad972a12be\`; run \`49117496753\`; 286 tests PASS, six certificate methods PASS. |
| 2026-12-13 | \`EC-ADR006-20261213-18\`: verifier type-boundary fix and exact dual-objective equality check. | **None.** Research activity only; no A–Z state transition. | Run \`49117496753\`; exact primal/dual and Farkas verification; analyze SKIPPED. |
| 2026-12-13 | \`EC-ADR006-20261213-19\`: pair-local quadratic-field model and safe branch-and-bound design. | **None.** Proposal/prototype only; no A–Z state transition. | \`ADR006_STAGE3_ALGEBRAIC_BACKEND_AND_SAFE_BRANCH_BOUND_20261213.md\`. |
| 2026-12-13 | \`EC-ADR006-20261213-20\`: pair-local quadratic-surd arithmetic correction and exact CI. | **None.** Research activity only; no A–Z state transition. | Commit \`03bb2dd892c11861212c05f84826ab6f032f925b\`; run \`49118643366\`; 297 tests PASS, 11 quadratic-surd methods PASS. |
| 2026-12-13 | \`EC-ADR006-20261213-21\`: multiquadratic compositum arithmetic and recursive exact sign. | **None.** Research activity only; no A–Z state transition. | Commit \`9edf235be34d601537f68605d826c9625de7dd56\`; run \`49119236543\`; 308 tests PASS, 11 compositum methods PASS. |
| 2026-12-13 | \`EC-ADR006-20261213-22\`: single-pair endpoint-to-algebraic active-piece pipeline. | **None.** Research activity only; no A–Z state transition. | Commit \`a80739d3bcee9520a571f51437a062f873a44bc7\`; run \`49120049880\`; 317 tests PASS, eight active-piece integration methods PASS. |
| 2026-12-13 | \`EC-ADR006-20261213-23\`: final PR-head verification and A–Z reconciliation checkpoint. | **None.** 306 IDs reconciled; states unchanged. | Commit \`85ecf7ae6f8a67d475f80f6af493c8e0f7b754f5\`; run \`49120388397\`; 317 tests PASS; seven ledger integrity methods PASS. |
| 2026-12-13 | \`EC-ADR006-20261213-24\`: shared multiquadratic field for directed pair sets with reverse-frame and half-thickness consistency. | **None.** Research activity only; no A–Z state transition. | Commit \`ecbb60b1d5e468e4c41f42fe58a5703da5531c92\`; run \`49121392910\`; 325 tests PASS; eight pair-set methods PASS. |
| 2026-12-13 | `EC-ADR006-20261213-25`: first multiquadratic coupled-LP constraint/vertex integration slice; exact Q(sqrt(2)) vertex, rational-field differential comparison, shared two-radical assembly and fail-closed cap. | **None.** Research activity only; no A–Z state transition. | Commit `7bae4a8660cf59f7fd16127f7a22264663acf867`; run `49139865261`; validate SUCCESS; 332 tests PASS; seven dedicated algebraic coupled-vertex methods PASS; analyze SKIPPED. Multi-radical full vertex search and algebraic certificates remain open. |
| 2026-12-13 | `EC-ADR006-20261213-26`: aggregate algebraic vertex-search work cap; preflight assignment-count × candidate-basis budget and invalid-limit rejection. | **None.** Research activity only; no A–Z state transition. | Commit `5960f0ce22aa8b8277cb2bc26d6958e69a6186b5`; run `49140922668`; validate SUCCESS; 333 tests PASS; eight dedicated algebraic coupled-vertex methods PASS; analyze SKIPPED. |
| 2026-12-13 | `EC-ADR006-20261213-27`: multiquadratic primal/dual/Farkas proof objects and independent exact verifier; complete finite assignment coverage and global primary delta proof. | **None.** Research activity only; no A–Z state transition. | Commit `a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6`; run `49144652133`; validate SUCCESS; 343 tests PASS; 10 algebraic certificate methods PASS; analyze SKIPPED. Secondary tie-break and branch-and-bound remain open. |

| 2026-12-14 | `NCGS-AUDIT-ACTIVITY-001`: mapped HRA-014..HRA-017 work to the materially exercised A–Z items listed in §4. | **None.** Activity mapping only; all 306 imported states remain unchanged. | NAGAPLAS-EAX branch `research/ncgs-governance-audit-20261213` head `e0777f24b24fac85a00b57844c7fc436f7e5d167`; PR #96; HRA-014 E-066, HRA-015 E-068, HRA-016 E-070, HRA-017 E-073; latest push/PR/GigaChat runs `49258521293`, `49258532918`, `49258532940`. |

Future entries must record previous state, new state, reason, exact acceptance procedure, artifact identity, test/CI evidence, and limitations. Never erase prior transitions.

## 6. Governance and reconciliation rules

1. The canonical 306-item wording is mirrored from the plugin's `skills/nagaplas-completion-control/references/a-z-program.md`. Update this mirror only through a controlled source change and verify exact reconciliation.
2. `COMPLETION-STATUS.md` is a historical release-time baseline snapshot, not the live ledger.
3. This file is the operational ledger for the NAGAPLAS engineering workstream. Update it on the authorized feature branch in the same batch as the engineering work that materially exercises A–Z items.
4. Only change an item's state after its own acceptance condition passes. Preserve untouched states and append transition history.
5. The ledger must always reconcile to exactly 306 unique canonical IDs and computed state totals.
6. The Independent Auditor remains a separate role. Engineering self-review and CI are not independent audit acceptance.
7. Do not write to protected `main`, merge PRs, or change releases without separate explicit authorization.

**Last verified ledger integrity:** 306/306 IDs reconciled; 0 wording mismatches; recalculated states DONE 24, IMPLEMENTED_NOT_VERIFIED 2, BLOCKED 1, NOT_STARTED 279, NOT_APPLICABLE 0. The complete ledger revision at commit `b9f3cf2a321a511de4d87ec882e9f776bff0d318`, including EC-25, EC-26 and EC-27 activity evidence, was rechecked by workflow run `49145129125`: validate SUCCESS; full suite 343 tests in 53.564 seconds, OK; all seven ledger integrity tests PASS. No A–Z state changed. Analyze was SKIPPED by pull_request policy; this is not an independent audit.  
**Current persistence status:** committed on branch `engineering/adr006-candidate-contract-20261212`; PR #81 is the current pointer to the branch revision. It is not present on `main` until a separately authorized merge.
