# NCVES — Independent Persistence, Event Store & Recovery Audit

**Document:** NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md  
**Audit date:** 2026-12-17  
**Role:** NAGAPLAS Independent Auditor  
**Mode:** Independent review of the specified revision; source/PR review was READ-ONLY  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Target PR:** [#162](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/162)  
**Target commit:** `226357ec3cd4a53c260a920fdece92f929943a63`  
**Target branch:** `feature/ncves-bootstrap-audit-remediation`  
**Base/research branch at publication start:** `research/ncves-bootstrap` at `f928ce956d66e1d6204b98eb799f10f3dada3101`  
**Previous report:** [v0.1](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/research/ncves-bootstrap/ncves/%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md)

---

## 1. Первичная проверка PR #162

 

Получено актуальное состояние GitHub:

| Параметр | Результат |
|---|---|
| PR | #162 |
| Состояние | OPEN |
| Draft | YES |
| Base | `research/ncves-bootstrap` |
| Head branch | `feature/ncves-bootstrap-audit-remediation` |
| Изменённых файлов | 36 |
| Merge | Не выполнен |

Важное обстоятельство: PR содержит не только реализацию SQLite, но также workflow, тесты, runtime, архитектурные документы и предыдущие аудиторские отчёты. Поэтому проверка ограничивается не шестью отдельными методами, а всей цепочкой от производственного входа до записи и восстановления.

## 2. Существенные результаты независимой проверки

Проверка исходников выявила два важных обстоятельства, которые нельзя закрывать зелёным CI.

**Дефект №1. Проверка схемы SQLite недостаточно строгая.**

`event_store.py::_validate_schema` проверяет:
- имена таблиц;
- наличие обязательных колонок;
- имена двух триггеров.

Но не проверяет фактическое содержимое триггеров и обязательные ограничения таблиц.

Я выполнил независимый SQLite adversarial-тест на воспроизведённых проверочных предикатах. Результат:

- некорректная структура принята;
- `integrity_check` вернул `ok`;
- `foreign_key_check` не обнаружил ошибок;
- одна запись events осталась без соответствующего stream;
- проверка через обход streams не обнаружила эту запись;
- одноимённые пустые триггеры не препятствовали UPDATE и DELETE.

 **F-NCVES-PERSIST-007 — новый дефект проверки схемы.**

**Дефект №2. Обход проверки цепочки при повторе lifecycle-события.**

В `lifecycle.py::persist_finding_transition` обнаружен ранний возврат при совпадении идентификатора события и payload.

Этот путь вызывает `get_event()` и возвращает `idempotent=true`, не доходя до проверки цепочки внутри `append_event()`.

Следовательно, защита прямого `append_event()` не гарантирует такую же защиту для lifecycle retry.

**Дополнительная проблема тестов T-103.**

В тестовых фикстурах используется Application ID `1313033797` (`0x4E434E45`), тогда как реализация ожидает `1313035845` (`0x4E435645`).

Из-за этого проверки отсутствующих таблиц, колонок и неправильной версии могут завершаться раньше, на проверке Application ID. Их успешное выполнение не доказывает заявленную проверку структуры.

Это не косметические замечания. Они непосредственно затрагивают достоверность проверки и восстановления.

## 3. Независимая проверка CI и артефактов

  **Run #103**
  108 / 108
  17 декабря 2026 · exact HEAD
  - Run ID: `49992144478`
  - HEAD: `226357ec3cd4a53c260a920fdece92f929943a63`
  - Python: 3.14.10
  - Ubuntu: 26.04.1
  - Job: SUCCESS
  - Skipped: 0
  - Test execution: 5.240 секунды
  - [Открыть CI Run #103](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49992144478)

Я скачал ZIP непосредственно из GitHub, распаковал его и проверил все пять файлов.

| Проверка | Результат |
|---|---|
| Размер ZIP | 3 874 байта |
| SHA-256 GitHub | `7249b310...b0f67` |
| Независимый SHA-256 | Полное совпадение |
| Run ID в архиве | Совпадает |
| Commit SHA в архиве | Совпадает |
| Строки тестовых результатов | 108 |
| Файлы доказательств | 5/5 |

Дополнительно скачан и проверен исходный артефакт Run #95. Его SHA-256 также совпал с GitHub: `e98696265ec37d1ae9a096db489a9b560817820a090f5bcb9d67b27155bad4e5`.

Таким образом, прежнее ограничение по скачиванию артефакта #95 больше не действует.

**Важное разграничение:** CI и артефакты подтверждены независимо, но полный локальный повтор 108 тестов ещё не выполнен.

## 4. Контрольная точка, source inventory и происхождение доказательств

Аудит привязан к точному HEAD: **226357ec3cd4a53c260a920fdece92f929943a63**.

После handoff snapshot 72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55 появились два коммита. GitHub compare подтвердил четыре изменённых файла, все документационные. Исходники, тесты и workflow в этом диапазоне не менялись. От исходного baseline 12232c26bc234883adf2bf314c9693f782617c1f до audited HEAD прошло семь коммитов и изменилось 18 файлов.

**Расхождение base reference:** PR metadata сообщает base SHA ef9ae7f8a6e13702394ac4b6df86fe68ac70457d, но живая ветка research/ncves-bootstrap уже находится на f928ce956d66e1d6204b98eb799f10f3dada3101. Единственный дополнительный base-коммит публикует первоначальный отчёт аудитора v0.1. Живое сравнение веток: feature branch на 95 коммитов впереди и на один позади base. PR head при этом остался ожидаемым SHA. Аудит не переключался на другой HEAD.

Обязательные handoff, engineering report, CI addendum, README и первоначальный independent audit report прочитаны полностью. Первоначальный отчёт имеет blob SHA b31eb5d980f7105925d6c8f120053ebb6057f844. Он не изменён.

Ключевые исходники на audited HEAD:

| Файл | Blob SHA |
|---|---|
| engine/event_store.py | 15577e3e48f6ec31f4ddc39b5cbfb9c2304ad454 |
| engine/cli.py | df5bba1bd619e847ef4bdefb8cf35fb87e57eaad |
| engine/runtime.py | 249a8af43100fad8d32e85799445a62578716d84 |
| engine/lifecycle.py | f00fbe655c600aea9ac7149e8b95d7a642a40afa |
| engine/freshness.py | e5eac37cdba564db642f959fd0225a3cf4bcda0e |
| engine/test_gate.py | b91519266965f9b6c20aacfb01ce2899eee8dda8 |
| tests/test_event_store.py | fd247f05683e0c88dd73bf03a5b5e7a2534d4331 |
| tests/TEST_CATALOG_v0.1.json | d034250ad0f8f4e8bf5de2240194ac20817e0082 |

Проверены все 16 Python-файлов в ncves/, включая authority, CLI, event store, freshness, integrity, lifecycle, registry, runtime, source adapters и три test modules. Поиск call sites показал, что NCVESRuntimeService вызывается из CLI и тестов; низкоуровневые helpers доступны отдельно.

Original report ссылается на N​​CVES_MASTER_TEST_REGISTER_v0.1.json с 36 cases, но сам JSON не найден в дереве baseline или audited HEAD. Его 36 case IDs восстановить нельзя. Стабильные remediation IDs T-103...T-108 из handoff v0.2 сохранены.

## 5. Test matrix и исполнение

**CI Run #103:** команда python -m ncves.engine.test_gate из корня checkout; workflow сохраняет stdout в ncves-test-gate.log. Среда: Ubuntu 26.04.1, hosted runner 2.338.2, Python 3.14.10. Зависимости: attrs 25.4.0, jsonschema 4.23.0, jsonschema-specifications 2023.12.1, referencing 0.36.2, rpds-py 0.27.1. Версия SQLite в CI log не выведена: UNKNOWN. Step завершился SUCCESS, эффективный exit code 0.

Из ZIP извлечено 108 строк test results. Raw output: Ran 108 tests in 5.240s; NCVES_TEST_GATE_PASS discovered=108 executed=108 skipped=0.

| ID | Метод | CI | Аудиторская оценка |
|---|---|---|---|
| T-103 | test_existing_unrecognized_databases_fail_closed_without_mutation | PASS | Schema subcases частично невалидны из-за неверного application_id |
| T-104 | test_append_and_idempotent_retry_reject_corrupt_existing_history | PASS | Прямой append проверен; lifecycle retry bypass не покрыт |
| T-105 | test_independent_raw_sqlite_oracle_detects_common_mode_digest_defect | PASS | Независимый raw-SQLite oracle реализован |
| T-106 | test_process_termination_recovers_sqlite_wal_and_lost_acknowledgement | PASS | Четыре точки process termination; не power loss |
| T-107 | test_independent_process_writers_conflict_and_busy_timeout_is_bounded | PASS | Subprocess race и BUSY; время и оба exit codes не фиксируются |
| T-108 | test_normal_runtime_path_persists_registry_and_finding_state | PASS | CLI path проверен; lifecycle использует тестовый resolver lambda |

Все шесть методов действительно присутствуют в CI log и завершились строкой ok. Это CI execution evidence, не локальный повтор аудитора.

### T-103: дефект тестовых фикстур

Исходник event_store.py ожидает APPLICATION_ID 0x4E435645, десятичное значение 1313035845. Пять фикстур missing-tables, missing-events, missing-streams, wrong-version и malformed-schema используют 1313033797, то есть 0x4E434E45. Ещё одна empty-uninitialized фикстура устанавливает application_id=0.

Шесть из девяти adversarial subcases останавливаются на проверке application_id. Они не достигают проверки отсутствующих таблиц, колонок и неподдерживаемой версии. Метод проходит, но заявленная полнота T-103 не доказана.

### T-104

Тест меняет payload, hash, previous_hash, sequence, type, event ID и stream head через raw SQL, затем проверяет, что прямой append не меняет event и projection rows. Это полезное покрытие event-store API. Но lifecycle helper имеет отдельный ранний idempotent return, описанный ниже.

### T-105

Oracle читает raw SQLite rows, отдельно строит canonical envelope и вычисляет SHA-256 через hashlib. Production _event_digest заменяется ошибочной константой; production verify принимает дефектные записи, независимый oracle отвергает их. Это реальная защита от common-mode digest defect. Oracle не проверяет полноту SQL schema.

### T-106

Используется os._exit(73) в дочернем процессе на четырёх точках: after_event_insert, after_stream_update, before_commit и after_commit. Проверяются return code, reopen в новом процессе, verify, event count, retry committed event и integrity_check. Это подтверждает bounded process-termination behavior, но не OS crash, power loss, host loss или storage-controller failure.

### T-107

Два subprocess синхронизируются файловым barrier и пишут с одним expected_version. Ожидаемые stdout: PASS и CONFLICT; итоговая БД содержит два события. Отдельный процесс пишет при удерживаемом BEGIN IMMEDIATE с busy_timeout_ms=50 и должен получить StoreBusyError. Метод не проверяет elapsed time численно и не assert-ит exit code обоих race processes. Multi-host теста нет.

### T-108

CLI создаёт store явно, запускает validate с обязательным --event-store, повторяет validate и проверяет idempotent=true. Затем finding transition вызывается через NCVESRuntimeService с authority_resolver=lambda *args: True. Это подтверждает интеграционный путь и persistence, но не реальную production identity authority.

### Auditor-controlled execution

Выполнен один локальный независимый adversarial SQLite harness. Среда: CPython 3.13.5, SQLite 3.46.1, Linux 6.18.64. Harness воспроизвёл структурные предикаты _validate_schema, скопированные из просмотренного исходника, и выполнил raw SQLite inspection. Это не запуск production-модуля.

Результат: schema predicates ACCEPTED; integrity_check=ok; foreign_key_check=[]; streams=0; raw events=1; events reachable through stream iteration=0. Одноимённые no-op triggers разрешили UPDATE и DELETE.

Минимальная конструкция использовала таблицы streams и events без PK/FK/UNIQUE, два триггера с телом BEGIN SELECT 1; END, application_id=1313035845, user_version=1 и одну orphan event. Все assertions harness прошли. Это PASS как воспроизводимый контрпример недостаточности проверочных предикатов, но не production integration test.

Полный локальный запуск 108 тестов заблокирован. Команда GIT_TERMINAL_PROMPT=0 git clone --no-checkout https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX.git завершилась exit code 128: Could not resolve host: github.com. GitHub connector предоставляет чтение отдельных файлов, но не checkout в доступной среде.

## 6. Шесть finding verdicts

| Finding | Verdict | Closure eligibility |
|---|---|---|
| F-NCVES-PERSIST-001 | PARTIALLY RESOLVED | NO |
| F-NCVES-PERSIST-002 | PARTIALLY RESOLVED | NO |
| F-NCVES-PERSIST-003 | RESOLVED, BOUNDED | YES, только digest-oracle subcriterion |
| F-NCVES-PERSIST-004 | RESOLVED, BOUNDED | YES, только process termination |
| F-NCVES-PERSIST-005 | PARTIALLY RESOLVED | NO |
| F-NCVES-PERSIST-006 | PARTIALLY RESOLVED | NO |

**F-001.** Claim: существующая неизвестная БД не должна инициализироваться при verify/recover. Source разделяет create_new/open_existing; CLI использует open_existing, verify открывает read-only. Это исправляет исходную проблему автоинициализации. Но _validate_schema принимает схему с правильными именами колонок и поддельными trigger names. T-103 не доказывает missing structures из-за неверных application_id. Expected: malformed schema fail-closed без мутации. Actual: часть схемных дефектов может быть принята. Verdict PARTIALLY RESOLVED. Residual risk: orphan events могут выпадать из verify.

**F-002.** Claim: повреждённая цепочка не должна получать append или idempotent success. Прямой append_event вызывает _check_database и _validate_stream. Но persist_finding_transition сначала вызывает get_event(event_id) и при совпадении stream_id, event_type и payload возвращает idempotent success до append_event. get_event не проверяет hash chain. T-104 тестирует прямой append; lifecycle retry после tampering не тестируется. Expected: corrupted hash/state блокирует retry. Actual: direct path защищён, lifecycle wrapper содержит bypass. Verdict PARTIALLY RESOLVED. Residual risk: повреждённое событие может получить idempotent=true.

**F-003.** Claim: oracle независим от production hash. test_event_store.py::_independent_oracle читает raw rows, строит envelope и считает SHA-256 отдельно. T-105 вводит общий production digest defect; production verify принимает, oracle отвергает. Expected и actual совпали. Verdict RESOLVED в ограниченном смысле hash-chain common-mode oracle. Residual risk: oracle не проверяет SQL schema constraints.

**F-004.** Claim: process termination должна проверяться отдельно от exception injection. T-106 использует os._exit(73) в четырёх транзакционных точках и проверяет reopen/verify/retry/integrity. Метод прошёл в CI. Verdict RESOLVED для bounded process termination. Residual risk: никакой physical power-loss, host-loss или persistent-volume гарантии.

**F-005.** Claim: конкурентные процессы должны получать конфликт и bounded busy behavior. T-107 выполняет два subprocess writers и отдельный lock contention test. Получены PASS/CONFLICT, два события, StoreBusyError при 50 ms. Но elapsed time и exit codes обоих writers не фиксируются. Verdict PARTIALLY RESOLVED. Residual risk: same-host SQLite only, multi-host не проверялся.

**F-006.** Claim: normal state-changing runtime path должен проходить через event store. CLI validate требует --event-store и создаёт NCVESRuntimeService; freshness event сохраняется. Но lifecycle transition не имеет отдельной CLI-команды; service принимает dependency-injected store и caller-supplied authority_resolver; тест использует lambda. Pure validate_registry остаётся non-mutating helper. Verdict PARTIALLY RESOLVED. Residual risk: не доказана обязательность для всех внешних consumers и production identity authority.

## 7. Дополнительные findings

**F-NCVES-PERSIST-007 — HIGH: incomplete schema identity and trigger validation.**

_validate_schema проверяет table names, required column names и trigger names. Не проверяются PRIMARY KEY, UNIQUE, FOREIGN KEY, CHECK, обязательные индексы и SQL definitions triggers. foreign_key_check не доказывает наличие FK: если FK не объявлен, orphan event не является violation. integrity_check проверяет внутреннюю целостность SQLite, а не соответствие канонической схеме.

Локальный контрпример принят проверочными предикатами; orphan event не достижим через обход streams; no-op triggers разрешают UPDATE/DELETE. Finding OPEN / HIGH.

**F-NCVES-PERSIST-008 — HIGH: lifecycle idempotent retry bypasses chain validation.**

persist_finding_transition возвращает существующее событие после get_event, если совпадают stream_id, event_type и payload. Не проверяются event_hash, previous_hash, sequence, state_after и полная цепочка до возврата. Finding OPEN / HIGH. Это препятствует закрытию F-002.

**AUD-TEST-001 — T-103 fixture identity mismatch.** Пять schema/version subcases используют неверный application_id. Требуется исправить фикстуры и повторить тест на новом точном SHA.

## 8. Storage trust boundary

| Область | Доказано | Не доказано |
|---|---|---|
| SQLite transaction | BEGIN IMMEDIATE, event+projection transaction, process-kill tests | физическая долговечность носителя |
| Process restart | reopen из нового процесса | host restart/loss |
| Database lifecycle | explicit create/open, read-only verify | полная schema identity |
| WAL | local CI WAL reopen и integrity check | deployment backup/restore |
| Persistent volume | ничего deployment-specific | provisioning и persistence после замены runner |
| Backup/restore | ничего | backup procedure и restore drill |
| Host/volume loss | ничего | восстановление после потери |
| External trust anchor | внутренний hash chain | signed checkpoint или внешний monotonic head |
| Multi-process | same-host subprocess contention | multi-host coordination |
| Filesystem durability | assumptions о локальной файловой системе | power-loss и storage-controller behavior |
| Corruption detection | hash chain в проверяемых streams | malicious schema, full-chain rewrite, rollback |
| Fail-closed | explicit create/open и identity checks | malformed schema acceptance и lifecycle retry bypass |

SQLite WAL, synchronous FULL и hash chain не превращают временный CI файл в production storage. Полная перепись БД с пересчётом цепочки или rollback к прежней согласованной копии не обнаруживаются без внешнего доверенного checkpoint.

## 9. Governance dispositions

| Область | Состояние |
|---|---|
| Engineering remediation | IMPLEMENTED IN PART; два HIGH findings и T-103 evidence defect |
| Independent verification | PARTIAL / NOT COMPLETE |
| NBR-011 | PROPOSED / NOT APPROVED |
| AD-NCVES-008 | PROPOSED / NOT APPROVED |
| Gate 9 | BLOCKED / NOT PASSED |
| Roadmap alignment | BLOCKED / NOT VERIFIED |
| A–Z completion | BLOCKED / NOT PERSISTED |
| Owner acceptance | NOT GRANTED |

NBR-011 в requirements registry остаётся PROPOSED. AD-NCVES-008 в architecture decisions остаётся proposal only. NCVES Architecture Mandate v2.2 имеет статус RESEARCH / BOOTSTRAP / NOT APPROVED и сохраняет исключительную нормативную власть Owner.

В Documents прочитан NCGS Rev0.3.2. Он требует выводить current approval/lifecycle из внешних metadata и append-only records. Пути contracts/NCGS/NAGAPLAS-CGF-001.meta.json и contracts/NCGS/events/ в Documents main не найдены. Поэтому NCGS approval/activation UNKNOWN.

Отдельный canonical product roadmap не найден в доступных деревьях Documents и Bimob main. NCVES v2.2 является рабочим mandate, а не доказательством согласования с product roadmap.

Канонический A–Z registry содержит 306 IDs. Release-time COMPLETION-STATUS.md недоступен в текущих skill resources, а docs/engineering/assistant-completion-status.md отсутствует в доступном EAX tree. Published baseline counts/states восстановить нельзя. Ни один A–Z item не переведён в DONE или другое состояние.

## 10. Append-only report и persistence

Следующая неиспользованная версия: **v0.2**.

Путь: ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md

v0.1 существует на research/ncves-bootstrap, blob SHA b31eb5d980f7105925d6c8f120053ebb6057f844. v0.2 отсутствует на base и feature branches.

**Persistence: VERIFIED после публикации по прямому указанию Owner.** Отчёт сохранён отдельным documentation-only commit в существующей ветке `research/ncves-bootstrap`, где уже находится v0.1. На момент записи head ветки был `f928ce956d66e1d6204b98eb799f10f3dada3101`. Запись не меняла audited feature branch и его HEAD; она продвинула base/research branch и тем самым обновила base reference PR #162. Исходники, тесты и workflow PR не изменялись. Полный commit SHA и blob SHA приведены в сообщении о доставке; точный read-back выполнен после записи.

## 11. Финальный deliverable

| Поле | Результат |
|---|---|
| Exact audited HEAD | 226357ec3cd4a53c260a920fdece92f929943a63 |
| Report version | v0.2, next unused |
| Report path | ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md |
| Report commit/blob | CREATED; exact identifiers in delivery record |
| Report persistence | VERIFIED / READ-BACK MATCH |
| Original findings | 2 resolved bounded; 4 partially resolved |
| Additional findings | F-007 HIGH OPEN; F-008 HIGH OPEN; AUD-TEST-001 |
| CI #103 | SUCCESS, 108/108 |
| CI artifact #103 | SHA-256 independently matched |
| Auditor local harness | 1 executed, 1 passed |
| Auditor local full suite | BLOCKED, clone exit 128 / DNS |
| T-103...T-108 local independent rerun | 0 of 6 |
| Deployment durability | NOT VERIFIED |
| NBR-011 / AD-NCVES-008 | NOT APPROVED |
| Gate 9 | BLOCKED / NOT PASSED |
| Owner acceptance | NOT GRANTED |

**Раздельные test totals:**
- CI #103: 108 executed, 108 passed, 0 failed, 0 skipped.
- CI #95 baseline: 102 executed, 102 passed, 0 skipped.
- Auditor-controlled local: 1 adversarial harness executed, 1 passed, 0 failed.
- Auditor local production-suite rerun: 1 BLOCKED.
- T-103...T-108: 6 cases observed in CI, 0 independently re-executed locally.
- Deployment/trust-boundary checks not executed: persistent volume, backup/restore, host/volume loss, physical power loss, multi-host and external trust anchor.

## 12. Точная задача Engineering

1. Исправить T-103 application_id literals и добавить проверки missing table, missing column, wrong version и malformed schema с правильным application_id.
2. Усилить schema validation: сверять PK/UNIQUE/FK/CHECK, индексы и SQL definitions triggers; отвергать no-op triggers и orphan events.
3. Устранить lifecycle retry early-return bypass. Любой idempotent return должен предварительно подтвердить целостность полной цепочки и совпадение immutable event fields, включая state_after.
4. Добавить adversarial regression tests для F-007 и F-008, сохранив T-103...T-108 IDs.
5. Усилить T-107 измерением elapsed time и проверкой exit codes обоих writer processes; сохранить точные pre/post database states.
6. Повторить весь test gate и CI на новом exact SHA, сохранить ZIP, логи, run metadata и artifact digest.
7. Передать новый SHA Independent Auditor для повторной READ-ONLY проверки. До этого не менять NBR-011, AD-NCVES-008, Gate 9 или owner acceptance.

**Финальный вердикт:** remediation улучшила persistence implementation и имеет подтверждённые CI результаты. Но текущая версия не доказывает полностью fail-closed schema validation, безопасный lifecycle idempotent retry или deployment durability. Аудит НЕ ЗАВЕРШЁН. Gate 9 остаётся BLOCKED / NOT PASSED.

## Дополнение: точные SHA-256 и состав архивов

Run #103, artifact ID 17087652794, ZIP size 3,874 bytes:
SHA-256: 7249b3107249438bfd4006afcf3611280c028521352501f280eb70f8385b0f67

Все пять членов ZIP проверены:
1. ncves-artifact-verification.log
2. ncves-event-store.log
3. ncves-test-gate.log
4. ncves-validation.log
5. run-metadata.txt

Run metadata связывает архив с repository 2nw8m4zf5y-jpg/NAGAPLAS-EAX, run ID 49992144478, attempt 1, feature branch и точным audited HEAD.

Original baseline Run #95, artifact ID 17082509101, ZIP size 3,518 bytes:
SHA-256: e98696265ec37d1ae9a096db489a9b560817820a090f5bcb9d67b27155bad4e5

Baseline archive также содержит пять файлов. Его metadata связывает архив с SHA 12232c26bc234883adf2bf314c9693f782617c1f. Независимо подсчитано 102 test result lines, итог 102/102, skipped 0.
