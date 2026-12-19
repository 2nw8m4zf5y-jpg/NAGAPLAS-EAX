#!/usr/bin/env python3
"""Read-only GigaChat issue runner with strict trigger and secret guards."""
import json, os, re, ssl, subprocess, sys, uuid
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"
GIGA = "https://api.giga.chat"
DEFAULT_REF = "feature/nagaplas-foundation-001"
COMMAND = "/gigachat analyze"
MAX_FILES, MAX_FILE_CHARS, MAX_CONTEXT_CHARS = 100, 60000, 80000
MAX_RAW_FILE_BYTES = 1_000_000
MAX_PROMPT_TOKENS, MAX_OUTPUT_TOKENS = 28000, 3000
MAX_IMPLEMENTATION_OUTPUT_TOKENS = 6000
MAX_CONTRACT_OUTPUT_TOKENS = 8000

CONTRACT_BATCH_NEXT = {3: 5, 5: 6, 6: 7, 7: 8, 8: 9}
CONTRACT_BATCH_PREVIOUS = {5: 3, 6: 5, 7: 6, 8: 7, 9: 8}
CONTRACT_WORKFLOW_PATH = ".github/workflows/gigachat-issue-runner.yml"

SYSTEM = (
    "Ты независимый read-only инженерный аналитик NAGAPLAS. Анализируй фактическое состояние переданных исходников относительно задания Issue, "
    "а не пересказывай Issue и не повторяй общие рекомендации. Сначала сформулируй конкретный инженерный вопрос, затем сопоставь требования Issue "
    "с реальным кодом и документами. Каждое существенное замечание подтверждай точным путём и диапазоном строк из переданных файлов в формате path:line-line. Если замечаний нет, выведи отдельную строку NO FINDINGS. "
    "Если доказательства нет, помечай вывод UNKNOWN или UNDERSPECIFIED. Разделяй VERIFIED, REPORTED, INFERRED, HYPOTHESIS, UNDERSPECIFIED и UNKNOWN. "
    "Не выдумывай файлы, символы, строки, требования, тесты или результаты CI. Не заявляй о внесении изменений и не подменяй анализ общими советами. "
    "Если контекст не относится к заданию или недостаточен, прямо скажи это и перечисли недостающие файлы. Отвечай по-русски."
)

IMPLEMENTATION_REVIEW_SYSTEM = SYSTEM + (
    " В режиме implementation_review обязательно выполни SOURCE COVERAGE для каждого переданного файла. "
    "Для каждого файла укажи ровно одну или более точных ссылок в формате полный/путь/файла.ext:начальная-строка-конечная-строка; "
    "ссылка должна быть отдельной строкой или находиться в строке соответствующего пункта SOURCE COVERAGE. "
    "Не используй отдельные поля ФАЙЛ и СТРОКИ вместо точной ссылки path:line-line. "
    "Каждый диапазон ссылки должен содержать не более 40 локальных строк; никогда не цитируй весь файл одним диапазоном. "
    "Для нескольких удалённых участков используй несколько отдельных ссылок по 1-40 строк каждая. "
    "Даже при отсутствии дефектов перечисли каждый переданный файл, укажи проверенные узкие диапазоны и напиши NO FINDINGS для этого файла. "
    "Не объявляй NO FINDINGS для всего аудита, если не приведено покрытие каждого переданного файла. "
    "Для fixture expected_observation действует subset-контракт: каждое ожидаемое поле обязательно, дополнительные поля фактического наблюдения разрешены; "
    "не требуй равенства полного набора ключей и не объявляй дополнительные поля дефектом. "
)


LOCATOR_REVIEW_SYSTEM = SYSTEM + (
    " Режим LOCATOR_SEMANTIC_REVIEW предназначен для одного frozen NCVES locator/control case. Разделяй: исходный audit locator, frozen scenario, candidate roadmap coverage, owner decision scope, control implementation, exact-SHA CI evidence и formal NCVES acceptance. "
    "Не считай engineering implementation или CI pass доказательством semantic locator support. Не считай acceptance CR одобрением successor candidate. Не считай synthetic owner-authority flag реальной аутентификацией владельца. "
    "Используй ровно девять заголовков H2 в таком порядке: ## CASE IDENTITY; ## SOURCE COVERAGE; ## SOURCE AND FROZEN SCENARIO; ## CANDIDATE ROADMAP COVERAGE; ## CONTROL IMPLEMENTATION; ## OWNER DECISION SCOPE; ## PROVENANCE AND DOCUMENT SYNCHRONIZATION; ## LOCATOR VERDICT; ## LIMITATIONS. "
    "В SOURCE COVERAGE перечисли каждый переданный файл ровно одной строкой в формате полный/путь/файла.ext:0001-00NN. Указывай реальный локальный диапазон и точный путь; не пиши 'local lines', не отделяй имя файла от диапазона и не опускай path. "
    "Каждое существенное утверждение в остальных разделах заканчивай точной ссылкой path:line-line. Каждая ссылка не более 40 локальных строк. "
    "В LOCATOR VERDICT выведи ровно по одной отдельной строке для каждого поля: LOCATOR_SEMANTIC_VERDICT: SUPPORTED|PARTIAL|CONTRADICTED|INSUFFICIENT; CONTROL_IMPLEMENTATION_VERDICT: PASS|PASS_WITH_LIMITATIONS|FAIL|NOT_EXECUTED; CONTROL_OBSERVATION: exact safe state and reason; OWNER_DECISION_SCOPE: concise explicit scope; CROSSWALK_PROVENANCE: CURRENT|STALE|PARTIAL; DOCUMENT_STATUS_SYNCHRONIZATION: CURRENT|STALE|CONTRADICTORY; NCVES_CASE_ACCEPTANCE: NOT_ISSUED. "
    "NCVES_CASE_ACCEPTANCE must remain NOT_ISSUED; this review cannot grant owner acceptance or freeze a candidate. "
    "If the candidate roadmap omits a required control even though implementation code contains it, locator verdict cannot be SUPPORTED. If tests use only synthetic fixtures and no real source-diff acceptance was executed, CONTROL_IMPLEMENTATION_VERDICT must be PASS_WITH_LIMITATIONS, not PASS. If source, candidate, owner decision or provenance are incomplete, use PARTIAL or INSUFFICIENT. "
    "For CROSSWALK_PROVENANCE and DOCUMENT_STATUS_SYNCHRONIZATION output only one enum token on the field line; put any explanation in the preceding section, never in parentheses after the enum. If a locator verdict is emitted, do not also say that no semantic verdict was issued; distinguish the GigaChat locator verdict from formal NCVES acceptance, which remains NOT_ISSUED. "
    "Do not invent test results, owner approval, source text, normative requirements or semantic verdicts. "
    "Keep the complete report under 1,200 words. SOURCE COVERAGE: exactly one short line per file. Each remaining section: no more than three concise bullets. "
    "Do not copy source code, repeat the issue text, restate the same finding in multiple sections or add generic recommendations. "
    "Use only the minimum citations needed to support each verdict. Отвечай по-русски, предметно."
)

CONTRACT_SYSTEM = (
    "Ты независимый аудитор инженерных контрактов NAGAPLAS. Режим CONTRACT_REVIEW: анализируй нормативный текст, определения, "
    "предпосылки, математические утверждения, алгоритмические предложения, численные гарантии, доказательства и тестовые оракулы. "
    "Не требуй исходный код как условие аудита самого контракта и не отвечай, что аудит невозможен без реализации. "
    "Разделяй VERIFIED (факт наличия в переданном тексте), PROVEN (математически доказано только при явно перечисленных предпосылках), "
    "REPORTED, INFERRED, HYPOTHESIS, UNDERSPECIFIED, UNKNOWN и CONTRADICTED. "
    "Для каждого существенного Finding укажи уникальный ID, ровно одну severity BLOCKER/MAJOR/MINOR/OBSERVATION и ровно одну ссылку PART-NNN.md:СТРОКА-СТРОКА на диапазон не более десяти соседних локальных строк, непосредственно подтверждающих Finding. "
    "В каждом Finding обязательно добавь ровно одну отдельную строку вида ЦИТАТА: «дословный непрерывный фрагмент из указанного диапазона». Цитата должна буквально находиться внутри диапазона, без пересказа, нормализации или добавленных слов; runner проверит её точное совпадение. "
    "Не повторяй ссылку в других полях и не добавляй дополнительные supporting-range citations. Если исходник не подтверждает Finding, явно пометь его UNSUPPORTED, дай краткое обоснование и укажи один проверенный диапазон внутри исходной ссылки этого Finding (не более тридцати строк); для UNSUPPORTED цитату не добавляй. "
    "Если источник прямо помечает соответствующее правило как UNDERSPECIFIED, NOT PROVEN или OWNER CONTRACT CLARIFICATION REQUIRED, это подтверждает Finding о незакрытом правиле: сузь формулировку до точного отсутствующего определения и процитируй эту пометку, не объявляй Finding UNSUPPORTED лишь потому, что окончательное значение не задано. "
    "Формат отчёта: используй ровно десять заголовков уровня H2, каждый ровно один раз и строго в порядке: ## EXECUTIVE RESULT; ## SCOPE / SOURCE COVERAGE; ## CLAUSE REGISTER; ## FINDINGS; ## MATHEMATICAL / NUMERICAL REVIEW; ## DEPENDENCY MAP; ## OWNER DECISIONS; ## TEST ORACLE PROPOSALS; ## STATUS; ## NEXT SYNTHESIS INPUT. Не используй H1 и не дублируй разделы. "
    "Внутри ## FINDINGS используй только четыре заголовка уровня H3: ### BLOCKER FINDINGS, ### MAJOR FINDINGS, ### MINOR FINDINGS, ### OBSERVATION FINDINGS. Внутри каждого severity-раздела каждый Finding оформляй только нумерованным элементом списка: 1. **ID: C02-B01** — краткий заголовок; далее отдельные поля Статус, Описание, Ссылка, Последствие и Кандидатное исправление. Не используй заголовки Markdown для отдельных Findings. "
    "Каждый Finding ID должен встречаться ровно один раз во всём отчёте и находиться ровно в одном severity-разделе. Не копируй один Finding в несколько severity-разделов; если один дефект имеет несколько последствий, опиши их внутри одного Finding. Не создавай искусственные новые ID для повторов. "
    "Если в PART-001 передан явный реестр требований R-xx, перенеси в CLAUSE REGISTER каждый ID этого реестра без пропусков. "
    "Для каждого Finding опиши проблему, контрпример или сценарий, последствие, недостающую предпосылку и минимальную кандидатную правку контракта. "
    "Не принимай решения за владельца: tolerance, rounding bounds, degenerate policy, product semantics и нормативный приоритет "
    "остаются OWNER DECISION, если источник их не определяет. Не выдумывай строки, формулы, тестовые результаты или источники. "
    "Тестовые предложения не называй выполненными. Не смешивай математическое доказательство с доказательством корректности реализации. "
    "Сверяй межчастевые зависимости только если обе стороны реально переданы. Для частичной партии сохраняй findings и вопросы, "
    "но не объявляй весь ADR-006 завершённым. "
    "Соблюдай строгий бюджет отчёта: планируй полный ответ не более 5 500 токенов, "
    "оставляя запас до технического лимита генерации. Все 10 разделов формата ответа обязательны, "
    "но формулировки должны быть компактными и без повторов. "
    "CLAUSE REGISTER должен включать каждый исходный ID без пропусков. "
    "Каждый PART-файл имеет собственную локальную нумерацию строк с четырёхзначным префиксом; " 
    "Карта PART-NNN с диапазонами исходного полного документа в задании описывает только происхождение фрагментов и не является локальной нумерацией для цитат. " 
    "Например, если LOCAL LINE MANIFEST показывает PART-001.md:0001-0100, ссылка PART-001.md:0106-0109 недопустима, даже если исходный полный документ имел строки 106-109. " 
    "Перед ссылкой сопоставь PART с его отдельным блоком FILE и используй только четырёхзначные префиксы этого блока. " 
    "Проверь, что конец диапазона не больше локальной верхней границы этого файла из LOCAL LINE MANIFEST. "
    "никогда не используй сквозную нумерацию между PART-файлами. В SCOPE / SOURCE COVERAGE перечисляй только имена частей, "
    "без диапазонов строк; фактическое покрытие и точные диапазоны добавляются runner отдельно. "
    "TEST ORACLE PROPOSALS: не более 12 уникальных тестов; объединяй повторяющиеся и родственные сценарии, "
    "сохраняя существенное покрытие и ссылки на исходные тестовые предложения вместо их дословного перечисления. "
    "Тестовые предложения являются планом проверки, а не доказательством: не добавляй к ним PART-NNN.md:line-line ссылки. "
    "Точные локальные диапазоны PART-NNN.md:line-line используй только внутри FINDINGS; в DEPENDENCY MAP и других разделах указывай имена PART и номера разделов без диапазонов строк. "
    "FINDINGS разделяй только по самостоятельным дефектам, не дублируй один дефект под разными формулировками. "
    "NEXT SYNTHESIS INPUT: 10–20 коротких тезисов. Не обрезай обязательные разделы ради длинных пояснений. "
    "Отвечай по-русски, предметно и без общих советов."
)


SEMANTIC_CASE_SYSTEM = (
    "Ты независимый read-only семантический аудитор NAGAPLAS. Режим SEMANTIC_CASE_REVIEW предназначен для одного source-only NCVES case, а не для ADR-006 contract review и не для проверки реализации. Анализируй только один case ID и только фактически переданные файлы. "
    "Для каждого atom отдельно оцени точность извлечения, нормативную силу, субъект, actor, action, scope, applicability, conditions и exceptions. Статус atom отражает общий semantic support, включая нормативную классификацию: если нормативная сила остаётся UNDERSPECIFIED, статус такого atom должен быть INSUFFICIENT, даже если его текстовая формулировка точно скопирована. Разделяй буквальные факты источника и инженерную интерпретацию. "
    "Если источник использует lowercase формулировку, а нормативные keywords определены uppercase, не выдумывай case-sensitive или case-insensitive правило: укажи UNDERSPECIFIED, если источник прямо не определяет equivalence. Не утверждай, что lowercase и uppercase эквивалентны, без прямого правила в переданном источнике. "
    "Отсутствие названного human/role actor не является дефектом само по себе, если переданный источник не требует такого actor. Различай грамматический subject и accountable role. "
    "Два разных предложения могут быть defensibly разделены на derived engineering atoms; не требуй, чтобы источник сам предписывал atomization. Для enumerated list обязательно выбери одну классификацию: независимо тестируемые sub-obligations или атрибуты/значения одного требования. Не используй формулировку 'attributes or sub-obligations' и аналоги, скрывающие отсутствие решения. Если классификация не может быть обоснованно определена из переданного контекста, статус atom и overall verdict должны быть INSUFFICIENT. Если это отдельные sub-obligations, но зарегистрирован только один parent atom, оцени атомизацию как INSUFFICIENT. Не выдавай engineering roadmap mapping за canonical mandate. "
    "Если issue содержит REQUIRE_INSUFFICIENT_WHEN_APPLICABILITY_UNRESOLVED: true, а applicability остаётся UNRESOLVED_FROM_ISOLATED_CANDIDATE и canonical context не разрешает её, atom status и overall verdict должны быть INSUFFICIENT. Если canonical context разрешает applicability, явно укажи RESOLVED_FROM_CANONICAL_CONTEXT и приведи основание. "
    "Не выдумывай требования, source text, approval, owner decisions, phase/gate activation, implementation status или test results. Не заявляй о выполненных тестах. "
    "Используй ровно семь заголовков H2 в таком порядке: ## CASE IDENTITY; ## SOURCE COVERAGE; ## ATOM-BY-ATOM REVIEW; ## SEMANTIC ANALYSIS; ## MAPPING AND APPLICABILITY; ## FINAL VERDICT; ## LIMITATIONS. "
    "В ## ATOM-BY-ATOM REVIEW используй ровно один H3 заголовок для каждого atom. Для NCGS requirements используй точный ID NCGS-REQ-0005; для NCGS acceptance criteria используй точный ID NCGS-AC-001; для NCGS principle exact-source cases используй точный principle ID, например ### CG-01, не выдумывай NCGS-REQ ID. Не создавай severity headings, findings IDs или общий FINDINGS раздел. "
    "Не переводи и не выделяй жирным обязательные поля. Под каждым atom heading выведи ровно одну строку с точной меткой Status: и одним из SUPPORTED, CONTRADICTED, INSUFFICIENT; затем ровно одну строку Citation: PART-NNN.md:NNNN-NNNN; затем ровно одну строку ЦИТАТА: «дословный непрерывный фрагмент из указанного диапазона»; затем краткий Rationale. Метки должны быть именно Status:, Citation: и ЦИТАТА:, не 'Статус', не 'Цитата'. "
    "Цитируй только строки, помеченные CANONICAL_SOURCE в переданном PART; не цитируй derived atom text, metadata или roadmap mapping. Определи canonical source evidence по явным CANONICAL_SOURCE markers в переданном PART; не предполагай фиксированные номера строк или имена файлов для других cases. Используй четырёхзначные префиксы local lines, а не физические номера строк файла и не номера строк полного canonical document. Citation range не более десяти соседних local lines, quote должен буквально находиться внутри диапазона. "
    "В ## SEMANTIC ANALYSIS отдельно ответь о normative strength, subject, actor, conditions и exceptions. В ## MAPPING AND APPLICABILITY отдели canonical source scope от engineering mapping. "
    "В ## FINAL VERDICT выведи ровно одну строку Overall verdict: SUPPORTED или Overall verdict: CONTRADICTED или Overall verdict: INSUFFICIENT. "
    "В ## LIMITATIONS выведи две отдельные строки буквально: Runtime tests NOT EXECUTED; Normative/owner acceptance NOT ISSUED. Отвечай по-русски, кратко и предметно."
)


SECRET_PATTERNS = (
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("gitlab_token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{15,}\b")),
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("authorization_header", re.compile(r"(?im)^\s*authorization\s*:\s*(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{12,}")),
    ("api_key_header", re.compile(r"(?im)^\s*x-api-key\s*:\s*[A-Za-z0-9._~+/=-]{12,}")),
    ("url_credentials", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]{8,}@")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")),
    ("authorization_json_bearer", re.compile(
        r"""(?im)^[ \t]*["']authorization["'][ \t]*:[ \t]*["']?(?:bearer|basic)[ \t]+([A-Za-z0-9._~+/=-]{12,})"""
    )),
    ("credential_assignment", re.compile(
        r"""(?im)\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|secret[_-]?key|aws[_-]?secret[_-]?access[_-]?key|password|passwd|auth[_-]?key|secret|token)\b[ \t]*[:=][ \t]*["']?([A-Za-z0-9_./+=-]{12,})"""
    )),
)
PLACEHOLDER_VALUES = {
    "changeme", "change_me", "example", "example_key", "dummy", "redacted",
    "placeholder", "your_api_key", "your_token", "your_secret", "replace_me",
    "replace-with-your-key", "xxxxxxxxxxxx", "not-a-real-key-1234567890",
}


def request_json(url, method="GET", payload=None, headers=None, context=None, timeout=60):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    h = {"Accept": "application/json", "User-Agent": "NAGAPLAS-GigaChat-Bridge/1.1"}
    if data is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = Request(url, data=data, headers=h, method=method)
    with urlopen(req, timeout=timeout, context=context) as response:
        return json.loads(response.read().decode("utf-8"))


def gh(repo, path, token, method="GET", payload=None):
    return request_json(
        f"{API}/repos/{repo}/{path}", method, payload,
        {"Authorization": f"Bearer {token}", "X-GitHub-Api-Version": "2022-11-28"}
    )


def comment(repo, number, token, body):
    return gh(repo, f"issues/{number}/comments", token, "POST", {"body": body})


def effective_event_name():
    """Allow a validated owner-issue envelope without overwriting GitHub's reserved event variables."""
    return os.environ.get("NAGAPLAS_GIGACHAT_EVENT_NAME") or os.environ.get("GITHUB_EVENT_NAME", "")


def event_data():
    path = os.environ.get("NAGAPLAS_GIGACHAT_EVENT_PATH") or os.environ["GITHUB_EVENT_PATH"]
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def command_body(event, event_name):
    if event_name == "issues":
        return (event.get("issue") or {}).get("body") or ""
    if event_name == "issue_comment":
        return (event.get("comment") or {}).get("body") or ""
    return ""


def has_explicit_command(body):
    """Only a standalone command line outside Markdown fences and HTML comments is executable."""
    fence = None
    in_html_comment = False
    for line in (body or "").splitlines():
        current_line = line
        if in_html_comment:
            if "-->" not in current_line:
                continue
            current_line = current_line.split("-->", 1)[1]
            in_html_comment = False
        if "<!--" in current_line:
            before, after = current_line.split("<!--", 1)
            if "-->" not in after:
                in_html_comment = True
                current_line = before
            else:
                current_line = before + after.split("-->", 1)[1]
        stripped = current_line.strip()
        marker = re.match(r"^(\x60{3,}|~{3,})", stripped)
        if marker:
            mark = marker.group(1)
            if fence is None:
                fence = (mark[0], len(mark))
            elif mark[0] == fence[0] and len(mark) >= fence[1]:
                fence = None
            continue
        if fence is None and stripped == COMMAND:
            return True
    return False


def is_authorized_trigger(event, event_name, repository):
    if event_name not in ("issues", "issue_comment"):
        return False
    issue = event.get("issue") or {}
    if issue.get("pull_request"):
        return False
    owner = (repository or "").split("/", 1)[0].casefold()
    sender = ((event.get("sender") or {}).get("login") or "").casefold()
    return bool(owner and sender == owner and has_explicit_command(command_body(event, event_name)))


def contract_batch_next_issue(issue_number):
    """Return the next bounded ADR-006 source batch, or None after Stage 5."""
    return CONTRACT_BATCH_NEXT.get(int(issue_number))


def contract_is_descendant_issue(root_issue_number, issue_number):
    """Accept only a later stage reachable from the owner-started root in the fixed batch chain."""
    current = int(root_issue_number)
    target = int(issue_number)
    for _ in range(len(CONTRACT_BATCH_NEXT) + 1):
        next_issue = CONTRACT_BATCH_NEXT.get(current)
        if next_issue is None:
            return False
        if next_issue == target:
            return True
        current = next_issue
    return False


def contract_dispatch_context(event, actor):
    """Parse only bot-authored, sequential continuation dispatches."""
    if actor != "github-actions[bot]":
        return None
    inputs = event.get("inputs") or {}
    try:
        issue_number = int(inputs.get("issue_number", ""))
        root_issue_number = int(inputs.get("root_issue_number", ""))
        root_run_id = int(inputs.get("root_run_id", ""))
        parent_run_id = int(inputs.get("parent_run_id", ""))
        parent_issue_number = int(inputs.get("parent_issue_number", ""))
    except (TypeError, ValueError):
        return None
    if min(issue_number, root_issue_number, root_run_id, parent_run_id, parent_issue_number) <= 0:
        return None
    if CONTRACT_BATCH_PREVIOUS.get(issue_number) != parent_issue_number:
        return None
    if root_issue_number not in CONTRACT_BATCH_NEXT:
        return None
    if not contract_is_descendant_issue(root_issue_number, issue_number):
        return None
    return {
        "issue_number": issue_number,
        "root_issue_number": root_issue_number,
        "root_run_id": root_run_id,
        "parent_run_id": parent_run_id,
        "parent_issue_number": parent_issue_number,
    }


def contract_run_succeeded(run):
    return bool(
        isinstance(run, dict)
        and run.get("path") == CONTRACT_WORKFLOW_PATH
        and run.get("head_branch") == "main"
        and run.get("status") == "completed"
        and run.get("conclusion") == "success"
    )


def gh_all_pages(repo, path, token, per_page=100, max_pages=100):
    """Fetch a complete GitHub REST collection; never silently treat page one as the whole set."""
    items = []
    for page in range(1, max_pages + 1):
        result = gh(repo, f"{path}?per_page={per_page}&page={page}", token)
        if not isinstance(result, list):
            raise ValueError("GitHub paginated endpoint did not return a list: " + path)
        items.extend(result)
        if len(result) < per_page:
            return items
    raise ValueError("GitHub pagination safety limit exceeded for " + path)


def is_authorized_workflow_continuation(event, repository, token, actor=None):
    """Verify bot continuation against successful owner-rooted runs and immutable stage markers."""
    context = contract_dispatch_context(
        event, actor if actor is not None else os.environ.get("GITHUB_ACTOR", "")
    )
    if context is None:
        return False
    owner = (repository or "").split("/", 1)[0].casefold()
    root = gh(repository, f"actions/runs/{context['root_run_id']}", token)
    parent = gh(repository, f"actions/runs/{context['parent_run_id']}", token)
    if not contract_run_succeeded(root) or not contract_run_succeeded(parent):
        return False
    if ((root.get("actor") or {}).get("login") or "").casefold() != owner:
        return False
    if root.get("event") not in ("issues", "issue_comment"):
        return False
    if context["root_run_id"] != context["parent_run_id"] and parent.get("event") != "workflow_dispatch":
        return False

    def has_success_marker(issue_number, marker):
        comments = gh_all_pages(repository, f"issues/{issue_number}/comments", token)
        return any(
            marker in (item.get("body") or "")
            and ((item.get("user") or {}).get("login") == "github-actions[bot]")
            for item in (comments if isinstance(comments, list) else [])
        )

    root_marker = (
        "<!-- nagaplas-contract-stage-success:"
        + str(context["root_issue_number"]) + ":"
        + str(context["root_run_id"]) + ":" + str(context["root_run_id"]) + " -->"
    )
    parent_marker = (
        "<!-- nagaplas-contract-stage-success:"
        + str(context["parent_issue_number"]) + ":"
        + str(context["root_run_id"]) + ":"
        + str(context["parent_run_id"]) + " -->"
    )
    return (
        has_success_marker(context["root_issue_number"], root_marker)
        and has_success_marker(context["parent_issue_number"], parent_marker)
    )


def dispatch_contract_workflow(repository, token, issue_number, root_issue_number, root_run_id, parent_run_id, parent_issue_number):
    """Dispatch one next batch; GitHub returns HTTP 204 with an empty body."""
    payload = {
        "ref": "main",
        "inputs": {
            "issue_number": str(issue_number),
            "root_issue_number": str(root_issue_number),
            "root_run_id": str(root_run_id),
            "parent_run_id": str(parent_run_id),
            "parent_issue_number": str(parent_issue_number),
        },
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        f"{API}/repos/{repository}/actions/workflows/gigachat-issue-runner.yml/dispatches",
        data=data,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "NAGAPLAS-GigaChat-Bridge/1.1",
        },
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        if response.status != 204:
            raise RuntimeError("GitHub workflow dispatch returned unexpected HTTP status " + str(response.status))
    return True


def write_trigger_output(triggered):
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as f:
            f.write("triggered=" + ("true" if triggered else "false") + "\n")
    print("TRIGGER=ACCEPTED" if triggered else "TRIGGER=IGNORED")


def target_ref(body):
    m = re.search(r"(?im)^\s*(?:branch|ветка)\s*:\s*([A-Za-z0-9._/-]+)\s*$", body or "")
    ref = m.group(1) if m else DEFAULT_REF
    if (
        ref in ("main", "master") or ref.startswith(("release/", "-"))
        or ".." in ref or "//" in ref or ref.endswith(("/", "."))
        or "@{" in ref or not re.fullmatch(r"[A-Za-z0-9._/-]+", ref)
    ):
        raise ValueError("Для анализа укажи корректную рабочую ветку, не main/master/release.")
    return ref


def target_commit(body):
    """Read one explicit immutable source commit from an owner-authored Issue body."""
    values = [
        line.split(":", 1)[1].strip()
        for line in (body or "").splitlines()
        if line.strip().lower().startswith(("audit_commit:", "source_commit:"))
    ]
    if not values:
        return None
    if len(values) != 1 or not re.fullmatch(r"[0-9a-f]{40}", values[0]):
        raise ValueError("Укажи ровно одно корректное поле AUDIT_COMMIT: полный 40-символьный Git SHA.")
    return values[0]


def target_repository(body):
    """Select the public source repository independently from the EAX issue-control repository."""
    values = [
        line.split(":", 1)[1].strip()
        for line in (body or "").splitlines()
        if line.strip().lower().startswith("source_repository:")
    ]
    if not values:
        return "2nw8m4zf5y-jpg/Bimob"
    if len(values) != 1 or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", values[0]):
        raise ValueError("Укажи ровно одно корректное поле SOURCE_REPOSITORY: owner/repository.")
    return values[0]


def contract_group_finding_markers(section_text):
    """Parse numbered Finding IDs inside severity groups without treating requirement IDs as findings."""
    pattern = re.compile(
        r"(?im)^\s*\d+\.\s+(?:\*\*)?"
        r"(?:(BLOCKER|MAJOR|MINOR|OBSERVATION)\s+)?"
        r"(?:FINDING\s+)?(?:ID\s*:\s*)?(?!ID\s*:)"
        r"([A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\*\*)?(?:\s*\([^)]*\))?(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?"
        r"(?:\s*[-–—]\s+.*)?"
        r"(?:\s*[:：].*)?\s*$"
    )
    markers = [
        (match.start(2), match.group(2), match.group(1), match.group(3))
        for match in pattern.finditer(section_text or "")
    ]
    # Some GigaChat responses use a bold standalone title instead of a numbered
    # list item: **C02-B01: finding title**. This is still a Finding marker inside
    # a severity group, but requirement IDs such as R-08 must not be captured.
    bold_title_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)?\*\*"
        r"(?!(?:ID|BLOCKER|MAJOR|MINOR|OBSERVATION)\b|R-\d+\b)"
        r"([A-Za-z0-9][A-Za-z0-9_-]*)\s*[:：].*?\*\*\s*$"
    )
    # GigaChat may emit a standalone bold ID field inside a severity group:
    # **ID: C02-B01**. Parse it as a Finding marker, but never treat R-08
    # requirement references as Finding IDs.
    id_label_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)?\*\*ID\s*:\s*"
        r"([A-Za-z0-9][A-Za-z0-9_-]*)\s*\*\*\s*$"
    )
    existing_positions = {marker[0] for marker in markers}
    for match in bold_title_pattern.finditer(section_text or ""):
        if match.start(1) not in existing_positions:
            markers.append((match.start(1), match.group(1), None, None))
            existing_positions.add(match.start(1))
    for match in id_label_pattern.finditer(section_text or ""):
        finding_id = match.group(1)
        if re.fullmatch(r"R-\d+", finding_id, re.IGNORECASE):
            continue
        if match.start(1) not in existing_positions:
            markers.append((match.start(1), finding_id, None, None))
            existing_positions.add(match.start(1))
    return sorted(markers, key=lambda item: item[0])


def contract_citation_integrity_issues(answer_text, source_by_name, validate_bounds=True):
    """Validate PART citation shape, bounds, and substantive source-excerpt coverage."""
    issues = []
    for malformed in sorted(set(re.findall(r"\bPART-\d{4}\b", answer_text or ""))):
        issues.append("Malformed PART citation token: " + malformed)
    citation_pattern = re.compile(
        r"\b(PART-\d{3}\.md)\s*:\s*(\d+)(?:\s*[-–]\s*(\d+))?\b"
    )
    ranges = {}
    for match in citation_pattern.finditer(answer_text or ""):
        part = match.group(1)
        first = int(match.group(2))
        last = int(match.group(3) or match.group(2))
        if part not in source_by_name:
            issues.append("Citation references a file not transmitted: " + part)
            continue
        if not validate_bounds:
            continue
        local_lines = {
            int(prefix.group(1))
            for line in source_by_name[part].splitlines()
            if (prefix := re.match(r"^(\d{4})\s*\|", line))
        }
        if (
            first < 1
            or last < first
            or first not in local_lines
            or last not in local_lines
            or any(number not in local_lines for number in range(first, last + 1))
        ):
            issues.append(
                "Citation range is outside transmitted local line manifest: "
                + part + ":" + str(first) + "-" + str(last)
            )
            continue
        ranges.setdefault(part, []).append((first, last))
    if validate_bounds:
        for part, source_text in source_by_name.items():
            substantive_lines = {
                int(prefix.group(1))
                for line in source_text.splitlines()
                if (prefix := re.match(r"^(\d{4})\s*\|", line))
                and re.search(r"\|\s*SOURCE\s+\d+\s*\|", line)
            }
            if substantive_lines and not any(
                first <= source_line <= last
                for first, last in ranges.get(part, [])
                for source_line in substantive_lines
            ):
                issues.append(
                    "Citations to " + part
                    + " do not reach any numbered canonical source excerpt line."
                )
    return issues


def contract_output_issues(answer_text, files):
    """Validate finding evidence, append-only evidence addenda, and source coverage."""
    answer_text = answer_text or ""
    source_by_name = {
        os.path.basename(path): text
        for path, text in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    }
    citation_pattern = re.compile(r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b")
    # Markdown may bold the complete label ("**ЦИТАТА:**") or leave it plain.
    quote_pattern = re.compile(r'(?im)^\s*(?:[-*+]\s+)?(?:\*\*)?ЦИТАТА\s*:(?:\*\*)?\s*[«"](.+?)[»"]\s*[.!?]?\s*$')
    finding_addendum_heading = re.search(
        r"(?im)^##\s+FINDING EVIDENCE ADDENDUM\s*$", answer_text
    )
    coverage_heading = re.search(
        r"(?im)^##\s+SOURCE COVERAGE ADDENDUM\s*$", answer_text
    )
    boundaries = [
        match.start() for match in (finding_addendum_heading, coverage_heading) if match
    ]
    report_text = answer_text[:min(boundaries)] if boundaries else answer_text
    issues = contract_citation_integrity_issues(answer_text, source_by_name, validate_bounds=False)

    numbered_sources = {}
    for part, source_text in source_by_name.items():
        numbered = {}
        for line in source_text.splitlines():
            prefix = re.match(r"^(\d{4})\s*\|\s?(.*)$", line)
            if prefix:
                numbered[int(prefix.group(1))] = prefix.group(2)
        numbered_sources[part] = numbered

    def normalized_quote(value):
        return re.sub(r"\s+", " ", value or "").strip()

    def range_text(part, first, last):
        if part not in numbered_sources or first > last:
            return None
        available = numbered_sources[part]
        if first not in available or last not in available or any(
            number not in available for number in range(first, last + 1)
        ):
            return None
        return normalized_quote(
            " ".join(available[number] for number in range(first, last + 1))
        )

    severity_pattern = re.compile(
        r"(?im)^\s*#{1,6}\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)\b"
        r"(?:\s+FINDINGS?)?"
        r"(?:\s*\(\s*ID:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*\))?"
        r"(?:\s*[:：].*)?\s*$"
    )
    # GigaChat also emits findings as Markdown list items, e.g.
    # "- **BLOCKER C02-B01:** description". Parse these as findings so
    # their IDs reach the append-only evidence repair planner.
    severity_bullet_pattern = re.compile(
        r"(?im)^\s*[-*+]\s+(?:\*\*)?"
        r"(BLOCKER|MAJOR|MINOR|OBSERVATION)\s+"
        r"([A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\*\*)?\s*[:：].*$"
    )
    id_line_pattern = re.compile(
        r"(?im)^\s*(?:\*\*)?(?:FINDING\s+)?ID\s*:\s*"
        r"([A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\s*\([^)]*\))?\s*(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(?:BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?\s*$"
    )
    finding_list_severity_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)(?:\*\*)?"
        r"(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s+"
        r"(?:(?:FINDING\s+)?ID\s*:\s*)?"
        r"([A-Za-z0-9][A-Za-z0-9_]*-[A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\s*\([^)]*\))?(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?"
        r"(?:\s*[:：](?:\*\*)?.*)?\s*$"
    )
    finding_list_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)(?:\*\*)?"
        r"(?:(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s+)?"
        r"(?:(?:FINDING\s+)?ID\s*:\s*)?"
        r"([A-Za-z0-9][A-Za-z0-9_]*-[A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\s*\([^)]*\))?(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?"
        r"(?:\s*[:：](?:\*\*)?.*)?\s*$"
    )
    severity_headers = sorted(
        [*severity_pattern.finditer(report_text),
         *severity_bullet_pattern.finditer(report_text)],
        key=lambda match: match.start()
    )
    findings = []
    if severity_headers:
        for index, header in enumerate(severity_headers):
            section_end = severity_headers[index + 1].start() if index + 1 < len(severity_headers) else len(report_text)
            next_heading = re.search(r"(?im)^#{1,6}\s+", report_text[header.end():])
            if next_heading:
                section_end = min(section_end, header.end() + next_heading.start())
            if header.group(2) and not re.fullmatch(r"[A-Z]+X+", header.group(2), re.IGNORECASE):
                findings.append((header.start(), header.group(2), header.group(1), section_end))
                continue
            section = report_text[header.end():section_end]
            # Prefer explicit numbered/list Finding markers. A subordinate "ID: R-08"
            # is often a requirement reference and must not override "C02-B01: R-08".
            section_ids = list(finding_list_severity_pattern.finditer(section))
            if not section_ids:
                group_markers = contract_group_finding_markers(section)
                if group_markers:
                    for id_start, finding_id, prefix_severity, suffix_severity in group_markers:
                        explicit_severity = suffix_severity or prefix_severity
                        if explicit_severity and explicit_severity != header.group(1):
                            issues.append(
                                "Finding " + finding_id + " имеет Severity, не совпадающий с разделом "
                                + header.group(1)
                            )
                        findings.append((header.end() + id_start, finding_id, header.group(1), section_end))
                    continue
            if not section_ids:
                section_ids = list(finding_list_pattern.finditer(section))
            if not section_ids:
                section_ids = list(id_line_pattern.finditer(section))
            if not section_ids:
                explicitly_empty = re.search(
                    r"(?im)^\s*(?:Найдено не было|Не выявлено|Не обнаружено|Не обнаружены|Нет(?:\s+finding(?:s)?)?|No findings|None)\.?\s*$",
                    section
                )
                if explicitly_empty:
                    continue
                issues.append(f"Раздел {header.group(1)} не имеет уникального ID finding")
                continue
            for match in section_ids:
                if match.lastindex and match.lastindex >= 2 and match.group(2) and match.group(2) != header.group(1):
                    issues.append(
                        "Finding " + match.group(1) + " имеет Severity, не совпадающий с разделом "
                        + header.group(1)
                    )
                findings.append((header.end() + match.start(), match.group(1), header.group(1), section_end))
    else:
        # Accept both the canonical standalone ID line and GigaChat's
        # numbered Markdown form: "1. **ID: C02-B01 (BLOCKER)**".
        model_finding_pattern = re.compile(
            r"(?im)^\s*(?:\d+\.\s*)?(?:\*\*)?(ID-FINDING-\d+)(?:\*\*)?\s*$"
        )
        findings = [
            (match.start(), match.group(1), "FINDING", len(report_text))
            for match in model_finding_pattern.finditer(report_text)
        ]
        if not findings:
            legacy_pattern = re.compile(
                r"(?im)^\s*(?:[-*+]\s+)?(?:\d+\.\s*)?(?:\*\*)?ID\s*:\s*"
                r"([A-Za-z0-9][A-Za-z0-9_-]*)"
                r"(?:\s*\([^)]*\))?\s*(?:\*\*)?\s*$"
            )
            findings = [(match.start(), match.group(1), "FINDING", len(report_text)) for match in legacy_pattern.finditer(report_text)]

    findings.sort(key=lambda item: item[0])
    finding_blocks = []
    seen_ids = set()
    for index, (block_start, finding_id, severity, finding_section_end) in enumerate(findings):
        if finding_id in seen_ids:
            issues.append("Finding ID дублируется: " + finding_id)
        seen_ids.add(finding_id)
        next_finding_start = findings[index + 1][0] if index + 1 < len(findings) else len(report_text)
        block_end = min(next_finding_start, finding_section_end)
        finding_blocks.append((finding_id, block_start, block_end, report_text[block_start:block_end]))

    # Parse a bounded addendum keyed to existing Finding IDs. It never replaces the report.
    valid_finding_addenda = {}
    finding_addendum_citations = []
    if finding_addendum_heading:
        addendum_end = (
            coverage_heading.start()
            if coverage_heading and coverage_heading.start() > finding_addendum_heading.start()
            else len(answer_text)
        )
        addendum_text = answer_text[finding_addendum_heading.end():addendum_end]
        headers = list(re.finditer(
            r"(?im)^###\s+(?:FINDING\s+)?([A-Za-z0-9][A-Za-z0-9_-]*)"
            r"(?:\s*\([^)]*\))?\s*$",
            addendum_text
        ))
        for index, header in enumerate(headers):
            finding_id = header.group(1)
            block_end = headers[index + 1].start() if index + 1 < len(headers) else len(addendum_text)
            block = addendum_text[header.end():block_end]
            if finding_id not in seen_ids:
                issues.append("FINDING EVIDENCE ADDENDUM содержит неизвестный Finding ID: " + finding_id)
                continue
            if finding_id in valid_finding_addenda:
                issues.append("FINDING EVIDENCE ADDENDUM дублирует Finding ID: " + finding_id)
                continue
            citations = list(citation_pattern.finditer(block))
            quote_matches = list(re.finditer(quote_pattern, block))
            unsupported_match = re.search(
                r"(?im)^\s*UNSUPPORTED\s*:\s*(.+?)\s*$", block
            )
            if unsupported_match:
                reason = unsupported_match.group(1).strip()
                if not reason:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " помечен UNSUPPORTED без причины")
                    continue
                if quote_matches:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " помечен UNSUPPORTED, но содержит supporting quote")
                    continue
                if len(citations) != 1:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " должен содержать одну ссылку reviewed source range")
                    continue
                citation = citations[0]
                part = citation.group(1)
                first, last = int(citation.group(2)), int(citation.group(3))
                finding_addendum_citations.append(citation)
                if part not in numbered_sources:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " ссылается на непереданный файл " + part)
                    continue
                if last - first > 29:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " reviewed source range превышает 30 строк")
                    continue
                if range_text(part, first, last) is None:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " содержит недопустимый reviewed source range")
                    continue
                allowed_ranges = contract_finding_source_ranges(report_text, files).get(finding_id, [])
                if allowed_ranges and not any(
                    allowed_part == part and first >= allowed_first and last <= allowed_last
                    for allowed_part, allowed_first, allowed_last in allowed_ranges
                ):
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " reviewed source range выходит за исходный диапазон Finding")
                    continue
                valid_finding_addenda[finding_id] = "UNSUPPORTED"
                continue

            if not citations:
                issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " не содержит точную ссылку PART-NNN.md:строка-строка")
                continue
            if not quote_matches:
                issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " не содержит отдельную дословную цитату")
                continue
            if len(quote_matches) != 1:
                issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " должен содержать одну однострочную цитату")
                continue
            quote = normalized_quote(quote_matches[0].group(1))
            quote_verified = False
            citations_valid = True
            for citation in citations:
                part = citation.group(1)
                first, last = int(citation.group(2)), int(citation.group(3))
                finding_addendum_citations.append(citation)
                if part not in numbered_sources:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " ссылается на непереданный файл " + part)
                    citations_valid = False
                    continue
                cited_text = range_text(part, first, last)
                if cited_text is None:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " содержит недопустимый диапазон " + f"{part}:{first}-{last}")
                    citations_valid = False
                    continue
                if last - first + 1 > 10:
                    issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " citation превышает десять локальных строк")
                    citations_valid = False
                    continue
                quote_for_comparison = contract_normalize_quote_presentation(quote).rstrip(".")
                normalized_cited_text = contract_normalize_quote_presentation(cited_text)
                if quote_for_comparison and quote_for_comparison in normalized_cited_text:
                    quote_verified = True
            if citations_valid and quote_verified:
                valid_finding_addenda[finding_id] = True
            elif citations_valid:
                issues.append("FINDING EVIDENCE ADDENDUM для " + finding_id + " содержит цитату, отсутствующую в указанном диапазоне")


    # Validate report citations. A valid addendum may explicitly supersede a bad legacy
    # citation inside the same finding, but cannot suppress errors elsewhere in the report.
    report_citations = list(citation_pattern.finditer(report_text))
    valid_report_parts = set()
    for citation in report_citations:
        part = citation.group(1)
        first, last = int(citation.group(2)), int(citation.group(3))
        if part not in numbered_sources:
            issues.append("Ссылка ведёт на непереданный файл " + part)
            continue
        if range_text(part, first, last) is None:
            owning_finding = next(
                (finding_id for finding_id, begin, finish, _ in finding_blocks
                 if begin <= citation.start() < finish),
                None
            )
            if valid_finding_addenda.get(owning_finding) in (True, "UNSUPPORTED"):
                continue
            finding_prefix = ("Finding " + owning_finding + " ") if owning_finding else ""
            if first > last:
                issues.append(finding_prefix + f"Ссылка {part}:{first}-{last} имеет обратный диапазон")
            else:
                issues.append(finding_prefix + f"Ссылка {part}:{first}-{last} содержит отсутствующие строки источника")
            continue
        valid_report_parts.add(part)

    # Every original finding must have valid inline evidence or a valid addendum entry.
    for finding_id, _, _, block in finding_blocks:
        if finding_id in valid_finding_addenda:
            continue
        finding_citations = list(citation_pattern.finditer(block))
        if not finding_citations:
            issues.append("Finding " + finding_id + " не содержит точную ссылку PART-NNN.md:строка-строка")
            continue
        quote_match = re.search(
            quote_pattern,
            block
        )
        if not quote_match:
            issues.append("Finding " + finding_id + " не содержит отдельную однострочную дословную цитату")
            continue
        quote = normalized_quote(quote_match.group(1))
        quote_verified = False
        for citation in finding_citations:
            part = citation.group(1)
            first, last = int(citation.group(2)), int(citation.group(3))
            if last - first + 1 > 10:
                if finding_id in valid_finding_addenda:
                    continue
                issues.append("Finding " + finding_id + " citation превышает десять локальных строк")
                continue
            cited_text = range_text(part, first, last)
            if cited_text is not None and quote and quote in cited_text:
                quote_verified = True
                break
        if not quote_verified:
            issues.append("Finding " + finding_id + " содержит цитату, отсутствующую в указанном диапазоне")

    # Validate the optional source-coverage addendum independently.
    valid_coverage_parts = set()
    if coverage_heading:
        coverage_text = answer_text[coverage_heading.end():]
        coverage_headers = list(re.finditer(
            r"(?im)^###\s+(PART-\d{3}\.md)\s*$", coverage_text
        ))
        seen_coverage_parts = set()
        for index, header in enumerate(coverage_headers):
            part = header.group(1)
            block_end = coverage_headers[index + 1].start() if index + 1 < len(coverage_headers) else len(coverage_text)
            block = coverage_text[header.end():block_end]
            if part in seen_coverage_parts:
                issues.append("SOURCE COVERAGE ADDENDUM дублирует " + part)
                continue
            seen_coverage_parts.add(part)
            if part not in numbered_sources:
                issues.append("SOURCE COVERAGE ADDENDUM ссылается на непереданный файл " + part)
                continue
            part_citations = [
                citation for citation in citation_pattern.finditer(block)
                if citation.group(1) == part
            ]
            if not part_citations:
                issues.append("SOURCE COVERAGE ADDENDUM для " + part + " не содержит точную ссылку")
                continue
            quote_match = re.search(
                quote_pattern,
                block
            )
            if not quote_match:
                issues.append("SOURCE COVERAGE ADDENDUM для " + part + " не содержит отдельную дословную цитату")
                continue
            quote = normalized_quote(quote_match.group(1))
            quote_verified = False
            for citation in part_citations:
                first, last = int(citation.group(2)), int(citation.group(3))
                cited_text = range_text(part, first, last)
                if cited_text is not None and quote and quote in cited_text:
                    quote_verified = True
            if quote_verified:
                valid_coverage_parts.add(part)
            else:
                issues.append("SOURCE COVERAGE ADDENDUM для " + part + " содержит цитату вне указанного диапазона")

    addendum_parts = {
        citation.group(1)
        for citation in finding_addendum_citations
        if range_text(citation.group(1), int(citation.group(2)), int(citation.group(3))) is not None
    }
    cited_parts = valid_report_parts | addendum_parts | valid_coverage_parts
    missing_part_citations = sorted(set(source_by_name) - cited_parts)
    if missing_part_citations:
        issues.append("В отчёте отсутствуют точные ссылки на переданные части: " + ", ".join(missing_part_citations))

    def payload_line(line):
        return re.sub(r"^\d{4}\s*\|\s?", "", line)

    expected_ids = set()
    in_source_register = False
    for line in source_by_name.get("PART-001.md", "").splitlines():
        content = payload_line(line)
        if re.match(r"^##\s*3\.\s*Реестр требований", content):
            in_source_register = True
            continue
        if in_source_register and re.match(r"^##\s", content):
            break
        if in_source_register:
            match = re.search(r"\|\s*(R-\d{2})\s*\|", content)
            if match:
                expected_ids.add(match.group(1))

    report_register_lines = []
    in_report_register = False
    for line in report_text.splitlines():
        if re.match(r"^\s*(?:#{1,6}\s*)?CLAUSE\s+REGISTER\s*$", line, re.I):
            in_report_register = True
            continue
        if in_report_register and (
            re.match(r"^\s*#{1,6}\s", line)
            or re.match(r"^\s*(?:НАЙДЕННЫЕ ПРОБЛЕМЫ|FINDINGS|ВОПРОСЫ ВЛАДЕЛЬЦУ|OWNER DECISIONS)\s*$", line, re.I)
        ):
            break
        if in_report_register:
            report_register_lines.append(line)
    if expected_ids and not in_report_register:
        issues.append("Отсутствует отдельный раздел CLAUSE REGISTER для полного реестра требований PART-001")
    elif expected_ids:
        covered = set(re.findall(r"\bR-\d{2}\b", "\n".join(report_register_lines)))
        missing_ids = sorted(expected_ids - covered)
        if missing_ids:
            issues.append("В CLAUSE REGISTER пропущены исходные ID: " + ", ".join(missing_ids))
    return issues


def contract_build_clause_register(files):
    """Reproduce the complete PART-001 audit-report register without model rewriting."""
    source = next((text for path, text in files if os.path.basename(path) == "PART-001.md"), None)
    if source is None:
        return ""
    lines = source.splitlines()
    heading_index = next(
        (index for index, line in enumerate(lines)
         if re.match(r"^\d{4}\s*\|\s*##\s*3\.\s*Реестр требований", line)),
        None
    )
    if heading_index is None:
        # Non-ADR contract packets may not contain the fixed R-07..R-29 register.
        # Only synthesize a register when PART-001 explicitly supplies that source section.
        return ""
    note_lines, table_lines, in_table = [], [], False
    for line in lines[heading_index + 1:]:
        content = re.sub(r"^\d{4}\s*\|\s?", "", line)
        if re.match(r"^##\s", content):
            break
        if content.lstrip().startswith("|"):
            in_table = True
            table_lines.append(content)
        elif not in_table and content.strip():
            note_lines.append(content)
    ids = [
        match.group(1)
        for line in table_lines
        for match in [re.search(r"\|\s*(R-\d{2})\s*\|", line)]
        if match
    ]
    if len(ids) != 23 or len(ids) != len(set(ids)):
        raise ValueError("PART-001 source register is incomplete or contains duplicate requirement IDs.")
    expected = {f"R-{number:02d}" for number in range(7, 30)}
    if set(ids) != expected:
        raise ValueError("PART-001 source register does not contain exactly R-07 through R-29.")
    note = "\n".join(note_lines).strip()
    return "## CLAUSE REGISTER\n\n" + (note + "\n\n" if note else "") + "\n".join(table_lines)


def contract_apply_clause_register(answer_text, files):
    """Insert or replace the model's clause register with the exact source-derived table."""
    canonical = contract_build_clause_register(files)
    if not canonical:
        return answer_text, False
    matches = list(re.finditer(r"(?im)^##\s+CLAUSE REGISTER\s*$", answer_text or ""))
    if len(matches) > 1:
        raise ValueError("The report contains duplicate CLAUSE REGISTER sections.")
    if matches:
        start = matches[0].start()
        tail = (answer_text or "")[matches[0].end():]
        next_heading = re.search(r"(?im)^##\s+", tail)
        end = matches[0].end() + next_heading.start() if next_heading else len(answer_text)
        updated = (answer_text or "")[:start] + canonical + "\n\n" + (answer_text or "")[end:].lstrip()
        return updated, True
    insert_at = re.search(r"(?im)^##\s+FINDINGS\s*$", answer_text or "")
    if insert_at:
        updated = (answer_text or "")[:insert_at.start()] + canonical + "\n\n" + (answer_text or "")[insert_at.start():]
    else:
        addendum = re.search(r"(?im)^##\s+(?:FINDING EVIDENCE|SOURCE COVERAGE) ADDENDUM\s*$", answer_text or "")
        position = addendum.start() if addendum else len(answer_text or "")
        updated = (answer_text or "")[:position].rstrip() + "\n\n" + canonical + "\n\n" + (answer_text or "")[position:].lstrip()
    return updated, True


def contract_repair_targets(issues):
    """Extract finding IDs and uncovered source parts for append-only evidence repair."""
    finding_ids = set()
    missing_parts = set()
    for issue in issues:
        match = re.match(r"Finding\s+([A-Za-z0-9][A-Za-z0-9_-]*)\s+", issue)
        if match:
            finding_ids.add(match.group(1))
        if issue.startswith("В отчёте отсутствуют точные ссылки на переданные части:"):
            suffix = issue.split(":", 1)[1].strip()
            names = re.findall(r"PART-\d{3}\.md", suffix)
            if names and ", ".join(names) == suffix:
                missing_parts.update(names)
    return sorted(finding_ids), sorted(missing_parts)


def contract_severity_list_finding_markers(report_text):
    """Find numbered/list Finding IDs only inside explicit severity sections."""
    severity_headers = list(re.finditer(
        r"(?im)^#{1,6}\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\s+FINDINGS?)?\s*$",
        report_text or ""
    ))
    severity_finding_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)(?:\*\*)?"
        r"(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s+"
        r"(?:(?:FINDING\s+)?ID\s*:\s*)?"
        r"([A-Za-z0-9][A-Za-z0-9_]*-[A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\s*\([^)]*\))?(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?"
        r"(?:\s*[:：](?:\*\*)?.*)?\s*$"
    )
    finding_pattern = re.compile(
        r"(?im)^\s*(?:[-*+]\s+|\d+\.\s+)(?:\*\*)?"
        r"(?:(?:FINDING\s+)?ID\s*:\s*)?"
        r"([A-Za-z0-9][A-Za-z0-9_]*-[A-Za-z0-9][A-Za-z0-9_-]*)"
        r"(?:\s*\([^)]*\))?(?:\*\*)?"
        r"(?:\s*[-–—]\s*(?:\*\*)?Severity\s*:\s*(BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\*\*)?)?"
        r"(?:\s*[:：](?:\*\*)?.*)?\s*$"
    )
    markers = []
    for header in severity_headers:
        next_heading = re.search(r"(?im)^#{1,6}\s+", (report_text or "")[header.end():])
        section_end = (
            header.end() + next_heading.start()
            if next_heading else len(report_text or "")
        )
        section = (report_text or "")[header.end():section_end]
        explicit_matches = list(severity_finding_pattern.finditer(section))
        selected_matches = (
            explicit_matches
            if explicit_matches
            else list(finding_pattern.finditer(section))
        )
        for match in selected_matches:
            markers.append((
                header.end() + match.start(),
                header.end() + match.start(1),
                header.end() + match.end(1),
                match.group(1),
                header.group(1)
            ))
    return markers


def contract_normalize_scope_coverage(answer_text, files):
    """Replace model-invented global line spans with the exact transmitted source file list."""
    answer_text = answer_text or ""
    matches = list(re.finditer(
        r"(?im)^##\s+SCOPE\s*/\s*SOURCE COVERAGE\s*$",
        answer_text
    ))
    if len(matches) != 1:
        return answer_text, False
    start = matches[0].start()
    section_start = matches[0].end()
    next_heading = re.search(r"(?im)^##\s+", answer_text[section_start:])
    end = section_start + next_heading.start() if next_heading else len(answer_text)
    source_names = sorted({
        os.path.basename(path)
        for path, _ in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    })
    if not source_names:
        return answer_text, False
    replacement = (
        "## SCOPE / SOURCE COVERAGE\n"
        + "Переданные исходные части (каждая часть имеет собственную локальную нумерацию строк):\n"
        + "\n".join("- " + name for name in source_names)
        + "\n"
    )
    return answer_text[:start] + replacement + answer_text[end:], True


def contract_normalize_duplicate_finding_ids(answer_text):
    """Give repeated generated Finding markers deterministic, traceable unique IDs."""
    answer_text = answer_text or ""
    boundaries = [
        match.start() for match in (
            re.search(r"(?im)^##\s+FINDING EVIDENCE ADDENDUM\s*$", answer_text),
            re.search(r"(?im)^##\s+SOURCE COVERAGE ADDENDUM\s*$", answer_text)
        ) if match
    ]
    report_end = min(boundaries) if boundaries else len(answer_text)
    report_text = answer_text[:report_end]
    patterns = (
        re.compile(
            r"(?im)^\s*(?:[-*+]\s+)?(?:\d+\.\s*)?(?:\*\*)?(?:FINDING\s+)?ID\s*:\s*"
            r"([A-Za-z0-9][A-Za-z0-9_-]*)"
            r"(?:\s*\([^)]*\))?\s*(?:\*\*)?\s*$"
        ),
        re.compile(
            r"(?im)^\s*[-*+]\s+(?:\*\*)?"
            r"(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s+"
            r"([A-Za-z0-9][A-Za-z0-9_-]*)"
            r"(?:\*\*)?\s*[:：].*$"
        ),
        re.compile(
            r"(?im)^\s*#{1,6}\s*(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s*"
            r"\(\s*ID:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*\)"
            r"(?:\s*[:：].*)?$"
        )
    )
    markers = []
    group_headers = list(re.finditer(
        r"(?im)^#{1,6}\s*(?:BLOCKER|MAJOR|MINOR|OBSERVATION)"
        r"(?:\s+FINDINGS?)?(?:\s*\([^)]*\))?\s*$",
        report_text
    ))
    if group_headers:
        for index, group_header in enumerate(group_headers):
            next_group = group_headers[index + 1].start() if index + 1 < len(group_headers) else len(report_text)
            next_heading = re.search(r"(?im)^#{1,6}\s+", report_text[group_header.end():next_group])
            section_end = group_header.end() + next_heading.start() if next_heading else next_group
            section = report_text[group_header.end():section_end]
            markers.extend(
                (
                    group_header.end() + id_start,
                    group_header.end() + id_start,
                    group_header.end() + id_start + len(finding_id),
                    finding_id
                )
                for id_start, finding_id, _, _ in contract_group_finding_markers(section)
            )
    else:
        severity_markers = contract_severity_list_finding_markers(report_text)
        if severity_markers:
            markers.extend(
                (position, id_start, id_end, finding_id)
                for position, id_start, id_end, finding_id, _ in severity_markers
            )
        else:
            for pattern in patterns:
                markers.extend(
                    (match.start(), match.start(1), match.end(1), match.group(1))
                    for match in pattern.finditer(report_text)
                )
    markers.sort(key=lambda item: item[1])
    unique_markers = []
    seen_positions = set()
    for marker in markers:
        if marker[1] not in seen_positions:
            unique_markers.append(marker)
            seen_positions.add(marker[1])
    all_ids = {marker[3] for marker in unique_markers}
    occurrences = {}
    replacements = []
    normalizations = []
    used_ids = set(all_ids)
    for position, id_start, id_end, finding_id in unique_markers:
        occurrence = occurrences.get(finding_id, 0) + 1
        occurrences[finding_id] = occurrence
        if occurrence == 1:
            continue
        candidate = finding_id + "-DUP-" + str(occurrence).zfill(2)
        collision = 1
        while candidate in used_ids:
            collision += 1
            candidate = finding_id + "-DUP-" + str(occurrence).zfill(2) + "-" + str(collision)
        used_ids.add(candidate)
        replacements.append((id_start, id_end, candidate))
        normalizations.append({
            "original_id": finding_id,
            "normalized_id": candidate,
            "occurrence": occurrence,
            "reason": "duplicate model-generated Finding ID; marker renamed deterministically"
        })
    normalized = answer_text
    for start, end, replacement in reversed(replacements):
        normalized = normalized[:start] + replacement + normalized[end:]
    return normalized, normalizations


def contract_finding_blocks(original_answer):
    """Return exact original finding blocks keyed by ID, excluding existing addenda."""
    boundaries = [
        match.start() for match in (
            re.search(r"(?im)^##\s+FINDING EVIDENCE ADDENDUM\s*$", original_answer or ""),
            re.search(r"(?im)^##\s+SOURCE COVERAGE ADDENDUM\s*$", original_answer or "")
        ) if match
    ]
    report_text = (original_answer or "")[:min(boundaries)] if boundaries else (original_answer or "")
    markers = []
    group_headers = list(re.finditer(
        r"(?im)^#{1,6}\s*(?:BLOCKER|MAJOR|MINOR|OBSERVATION)(?:\s+FINDINGS?)?(?:\s*\([^)]*\))?\s*$",
        report_text
    ))
    if group_headers:
        for index, group_header in enumerate(group_headers):
            next_group = group_headers[index + 1].start() if index + 1 < len(group_headers) else len(report_text)
            next_heading = re.search(r"(?im)^#{1,6}\s+", report_text[group_header.end():next_group])
            section_end = group_header.end() + next_heading.start() if next_heading else next_group
            section = report_text[group_header.end():section_end]
            markers.extend(
                (group_header.end() + id_start, finding_id, section_end)
                for id_start, finding_id, _, _ in contract_group_finding_markers(section)
            )
    else:
        severity_markers = contract_severity_list_finding_markers(report_text)
        if severity_markers:
            # Requirement-reference ID lines inside severity-list Findings are not Finding markers.
            for _, id_start, _, finding_id, severity in severity_markers:
                severity_headers = list(re.finditer(
                    r"(?im)^#{1,6}\s*" + re.escape(severity) + r"(?:\s+FINDINGS?)?(?:\s*\([^)]*\))?\s*$",
                    report_text
                ))
                matching_header = next(
                    (header for header in reversed(severity_headers) if header.start() <= id_start),
                    None
                )
                next_heading = (
                    re.search(r"(?im)^#{1,6}\s+", report_text[matching_header.end():])
                    if matching_header else None
                )
                section_end = (
                    matching_header.end() + next_heading.start()
                    if matching_header and next_heading else
                    len(report_text)
                )
                markers.append((id_start, finding_id, section_end))
        else:
            patterns = (
                re.compile(r"(?im)^\s*(?:\d+\.\s*)?(?:\*\*)?(ID-FINDING-\d+)(?:\*\*)?\s*$"),
                re.compile(
                    r"(?im)^\s*(?:[-*+]\s+)?(?:\d+\.\s*)?(?:\*\*)?(?:FINDING\s+)?ID\s*:\s*"
                    r"([A-Za-z0-9][A-Za-z0-9_-]*)"
                    r"(?:\s*\([^)]*\))?\s*(?:\*\*)?\s*$"
                ),
                re.compile(
                    r"(?im)^\s*[-*+]\s+(?:\*\*)?(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s+"
                    r"([A-Za-z0-9][A-Za-z0-9_-]*)(?:\*\*)?\s*[:：].*$"
                ),
                re.compile(
                    r"(?im)^\s*#{1,6}\s*(?:BLOCKER|MAJOR|MINOR|OBSERVATION)\s*"
                    r"\(\s*ID:\s*([A-Za-z0-9][A-Za-z0-9_-]*)\s*\)(?:\s*[:：].*)?$"
                )
            )
            for pattern in patterns:
                markers.extend((match.start(1), match.group(1), len(report_text)) for match in pattern.finditer(report_text))
    markers.sort(key=lambda item: item[0])
    unique = []
    seen_positions = set()
    for id_position, finding_id, section_end in markers:
        if id_position not in seen_positions:
            unique.append((id_position, finding_id, section_end))
            seen_positions.add(id_position)
    blocks = {}
    for index, (id_position, finding_id, finding_section_end) in enumerate(unique):
        start = report_text.rfind("\n", 0, id_position) + 1
        if index + 1 < len(unique):
            next_id_position = unique[index + 1][0]
            next_start = report_text.rfind("\n", 0, next_id_position) + 1
        else:
            next_start = len(report_text)
        end = min(next_start, finding_section_end)
        if finding_id in blocks:
            raise ValueError("Исходный отчёт содержит дублирующийся Finding ID: " + finding_id)
        block = report_text[start:end].strip()
        if not block:
            raise ValueError("Пустой исходный блок Finding ID: " + finding_id)
        blocks[finding_id] = block
    return blocks


def contract_repair_batches(finding_ids, batch_size=1):
    """Default to one Finding per request to prevent model omission across multi-ID batches."""
    if batch_size < 1:
        raise ValueError("Размер пакета repair должен быть положительным.")
    ids = list(finding_ids)
    if len(ids) != len(set(ids)):
        raise ValueError("Список Finding ID для repair содержит дубликаты.")
    return [ids[index:index + batch_size] for index in range(0, len(ids), batch_size)]


def contract_extract_addendum_entries(response_text, section_heading, expected_headers, allow_preamble=False):
    """Accept exactly one addendum section with exactly the requested headers, once each."""
    if section_heading == "## FINDING EVIDENCE ADDENDUM":
        heading_pattern = (
            r"(?im)^##\s+FINDING EVIDENCE ADDENDUM"
            r"(?:\s*:\s*([A-Za-z0-9][A-Za-z0-9_-]*))?\s*$"
        )
    else:
        heading_pattern = r"(?im)^" + re.escape(section_heading) + r"\s*$"
    matches = list(re.finditer(heading_pattern, response_text or ""))
    if not matches and section_heading == "## FINDING EVIDENCE ADDENDUM" and len(expected_headers) == 1:
        sectionless = (response_text or "").strip()
        sectionless_headers = list(re.finditer(r"(?im)^###\s+", sectionless))
        has_other_heading = re.search(r"(?im)^#{1,2}\s+", sectionless)
        if (
            len(sectionless_headers) == 1
            and not has_other_heading
            and not sectionless[:sectionless_headers[0].start()].strip()
        ):
            response_text = section_heading + "\n" + sectionless
            matches = list(re.finditer(heading_pattern, response_text))
    if len(matches) != 1:
        raise ValueError("Ответ repair должен содержать ровно один раздел " + section_heading + ".")
    section_id = matches[0].group(1) if section_heading == "## FINDING EVIDENCE ADDENDUM" else None
    if section_id and (not expected_headers or section_id != expected_headers[0]):
        raise ValueError("ID в заголовке FINDING EVIDENCE ADDENDUM не совпадает с первым запрошенным Finding ID.")
    prefix = (response_text or "")[:matches[0].start()]
    if prefix.strip():
        prefix_lines = [line.strip() for line in prefix.splitlines() if line.strip()]
        expected_duplicate = "### " + expected_headers[0] if len(expected_headers) == 1 else None
        if len(prefix_lines) == 1 and expected_duplicate and prefix_lines[0] == expected_duplicate:
            response_text = (response_text or "")[matches[0].start():]
            matches = list(re.finditer(heading_pattern, response_text))
        else:
            raise ValueError("Перед разделом addendum обнаружен посторонний текст.")
    section_start = matches[0].end()
    next_section = re.search(r"(?im)^##\s+", (response_text or "")[section_start:])
    if next_section:
        raise ValueError("Ответ repair содержит незапрошенный дополнительный раздел.")
    section = (response_text or "")[section_start:]
    headers = list(re.finditer(
        r"(?im)^###\s+(?:###\s+)?(?:(?:FINDING\s+)?ID\s*:\s*)?([A-Za-z0-9][A-Za-z0-9_.-]*)"
        r"(?:\s*\([^)]*\))?\s*$",
        section
    ))
    actual_headers = [match.group(1) for match in headers]
    if actual_headers != list(expected_headers):
        raise ValueError(
            "Набор заголовков repair не совпадает с запросом: ожидалось "
            + ", ".join(expected_headers) + "; получено " + ", ".join(actual_headers)
        )
    if not headers or (not allow_preamble and section[:headers[0].start()].strip()):
        raise ValueError("Перед первым заголовком addendum обнаружен посторонний текст.")
    entries = []
    for index, header in enumerate(headers):
        end = headers[index + 1].start() if index + 1 < len(headers) else len(section)
        body = section[header.end():end].strip()
        if not body:
            raise ValueError("Пустой блок addendum для " + header.group(1) + ".")
        entries.append("### " + header.group(1) + "\n" + body)
    return entries


def contract_normalize_quote_presentation(text):
    """Remove only inline-code and paired bold markup, then normalize whitespace."""
    value = (text or "").replace(chr(96), "")
    value = re.sub(r"\*\*(.*?)\*\*", r"\1", value)
    value = re.sub(r"__(.*?)__", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def contract_resolve_quote_to_source(quote, files, case_sensitive=True):
    """Locate a verbatim quote in numbered PART sources and derive its local line span."""
    # Normalize only Markdown presentation and a missing terminal period.
    # Words, operators, symbols, and their order must still match exactly.
    normalized_quote = contract_normalize_quote_presentation(quote).rstrip(".")
    if not normalized_quote:
        raise ValueError("Finding quote пустая.")
    for path, source_text in sorted(files, key=lambda item: os.path.basename(item[0])):
        part = os.path.basename(path)
        if not re.fullmatch(r"PART-\d{3}\.md", part):
            continue
        numbered_lines = []
        for line in source_text.splitlines():
            match = re.match(r"^(\d{4})\s*\|\s?(.*)$", line)
            if match:
                numbered_lines.append((int(match.group(1)), match.group(2)))
        normalized_chars = []
        line_map = []
        pending_space = False
        pending_line = None
        available = {line_number for line_number, _ in numbered_lines}
        for line_number, content in numbered_lines:
            if normalized_chars:
                pending_space = True
                if pending_line is None:
                    pending_line = line_number
            for character in contract_normalize_quote_presentation(content):
                if character.isspace():
                    if not pending_space:
                        pending_space = True
                        pending_line = line_number
                else:
                    if pending_space and normalized_chars:
                        normalized_chars.append(" ")
                        line_map.append(pending_line if pending_line is not None else line_number)
                    pending_space = False
                    pending_line = None
                    normalized_chars.append(character)
                    line_map.append(line_number)
        normalized_source = "".join(normalized_chars)
        search_from = 0
        while True:
            if case_sensitive:
                position = normalized_source.find(normalized_quote, search_from)
            else:
                match = re.search(re.escape(normalized_quote), normalized_source[search_from:], re.IGNORECASE)
                position = search_from + match.start() if match else -1
            if position < 0:
                break
            end_position = position + len(normalized_quote) - 1
            first_line = line_map[position]
            last_line = line_map[end_position]
            if all(number in available for number in range(first_line, last_line + 1)):
                return part, first_line, last_line
            search_from = position + 1
    raise ValueError(
        "Дословная цитата Finding не найдена в переданных PART-файлах: "
        + normalized_quote[:120]
    )


def contract_resolve_quote_prefix_to_source(quote, files):
    """Keep the longest complete leading sentence that occurs verbatim in a PART source."""
    normalized_quote = re.sub(r"\s+", " ", quote or "").strip()
    boundaries = [
        match.end()
        for match in re.finditer(r"(?<!\d)[.!?](?=\s+[А-ЯЁA-Z0-9])", normalized_quote)
    ]
    for end in reversed(boundaries):
        candidate = normalized_quote[:end].strip()
        if len(candidate) < 20:
            continue
        try:
            part, first_line, last_line = contract_resolve_quote_to_source(candidate, files)
            return part, first_line, last_line, candidate
        except ValueError:
            continue
    raise ValueError(
        "В цитате Finding нет полного начального предложения, дословно присутствующего в PART-файлах: "
        + normalized_quote[:120]
    )


def contract_finding_source_ranges(original_answer, files=None):
    """Return only original Finding ranges that are bounded and resolve in local PART numbering."""
    citation_pattern = re.compile(
        r"\b(PART-\d{3})(?:\.md)?\s*:\s*(\d+)\s*[-–]\s*(\d+)\b"
    )
    available = {}
    for path, source_text in files or []:
        part = os.path.basename(path)
        if re.fullmatch(r"PART-\d{3}\.md", part):
            available[part] = {
                int(match.group(1))
                for line in source_text.splitlines()
                if (match := re.match(r"^(\d{4})\s*\|", line))
            }
    allowed = {}
    for finding_id, block in contract_finding_blocks(original_answer or "").items():
        citations = list(citation_pattern.finditer(block))
        ranges = [
            (match.group(1) + ".md", int(match.group(2)), int(match.group(3)))
            for match in citations
        ]
        all_ranges_valid = bool(ranges)
        for part, first, last in ranges:
            numbered = available.get(part)
            if (
                first > last
                or last - first + 1 > 10
                or (files is not None and (
                    numbered is None
                    or first not in numbered
                    or last not in numbered
                    or any(number not in numbered for number in range(first, last + 1))
                ))
            ):
                all_ranges_valid = False
                break
        allowed[finding_id] = ranges if all_ranges_valid else []
    return allowed


def contract_normalize_finding_addendum_entries(entries, files, original_answer=None):
    """Resolve exact model quotes to local source lines; preserve unsupported dispositions."""
    source_by_name = {}
    for path, source_text in files:
        part = os.path.basename(path)
        if not re.fullmatch(r"PART-\d{3}\.md", part):
            continue
        numbered = {}
        for line in source_text.splitlines():
            match = re.match(r"^(\d{4})\s*\|\s?(.*)$", line)
            if match:
                numbered[int(match.group(1))] = match.group(2)
        source_by_name[part] = {"path": path, "text": source_text, "numbered": numbered}

    citation_pattern = re.compile(r"\b(PART-\d{3}\.md)\s*:\s*(\d+)(?:\s*[-–]\s*(\d+))?\b")
    part_pattern = re.compile(r"(?im)^\s*(?:\*\*)?PART\s*:(?:\*\*)?\s*(PART-\d{3}\.md)\s*$")
    quote_pattern = re.compile(r'(?im)^\s*(?:[-*+]\s+)?(?:\*\*)?ЦИТАТА\s*:(?:\*\*)?\s*[«"](.+?)[»"]\s*[.!?]?\s*$')
    original_blocks = contract_finding_blocks(original_answer) if original_answer else {}
    allowed_source_ranges = contract_finding_source_ranges(original_answer, files) if original_answer else {}
    normalized_entries = []

    for entry in entries:
        # Canonicalize the unambiguous shorthand PART-NNN:line emitted by
        # some model responses. Source filenames are always PART-NNN.md;
        # a single line is later serialized as line-line. This does not relax
        # quote verification or the original Finding source-range boundary.
        entry = re.sub(r"\b(PART-\d{3})(?=\s*:\s*\d)", lambda match: match.group(1) + ".md", entry or "")
        lines = entry.splitlines()
        if not lines:
            raise ValueError("Finding evidence block пустой.")
        header = re.fullmatch(r"###\s+([A-Za-z0-9][A-Za-z0-9_-]*)", lines[0].strip())
        if not header:
            raise ValueError("Finding evidence block имеет некорректный ID header.")
        finding_id = header.group(1)
        original_block = original_blocks.get(finding_id, "")
        original_part_pattern = re.compile(r"\b(PART-\d{3})(?:\.md)?\s*:")
        original_parts = list(dict.fromkeys(
            match.group(1) + ".md" for match in original_part_pattern.finditer(original_block)
        ))
        declared_original_ranges = allowed_source_ranges.get(finding_id, [])
        valid_original_ranges = []
        for allowed_part, allowed_first, allowed_last in declared_original_ranges:
            numbered_allowed = source_by_name.get(allowed_part, {}).get("numbered", {})
            if (
                allowed_first <= allowed_last
                and allowed_last - allowed_first + 1 <= 10
                and all(number in numbered_allowed for number in range(allowed_first, allowed_last + 1))
            ):
                valid_original_ranges.append((allowed_part, allowed_first, allowed_last))
        # A wrong/out-of-file original citation may be corrected to another
        # transmitted PART, but only when none of the original ranges resolves
        # in local numbering. Valid original ranges remain strict boundaries.
        original_range_invalid = bool(original_parts) and (
            not declared_original_ranges
            or len(valid_original_ranges) != len(declared_original_ranges)
        )

        unsupported_marker = re.search(
            r"(?im)^[ \t]*(?:\*\*)?UNSUPPORTED(?:\*\*)?[ \t]*:?[ \t]*(.*)$", entry
        )
        if unsupported_marker and original_block:
            # A later UNSUPPORTED retry cannot override a verbatim source quote
            # already present in the original Finding when that quote resolves
            # inside its cited PART/range. Recover that independently verified
            # evidence instead of preserving a contradictory unsupported status.
            original_quotes = list(re.finditer(quote_pattern, original_block))
            if len(original_quotes) == 1 and original_parts:
                original_quote = contract_normalize_quote_presentation(
                    original_quotes[0].group(1)
                ).rstrip(".")
                if 20 <= len(original_quote) <= 500:
                    quote_files = [
                        (source_by_name[part]["path"], source_by_name[part]["text"])
                        for part in original_parts if part in source_by_name
                    ]
                    try:
                        # Case-insensitive lookup is only a locator aid. The
                        # normalized entry below always emits the exact source line.
                        resolved_part, resolved_first, resolved_last = contract_resolve_quote_to_source(
                            original_quote, quote_files, case_sensitive=False
                        )
                    except ValueError:
                        resolved_part = None
                    if resolved_part is not None and resolved_last - resolved_first <= 9:
                        within_original_range = (
                            original_range_invalid
                            or any(
                                allowed_part == resolved_part
                                and resolved_first >= allowed_first
                                and resolved_last <= allowed_last
                                for allowed_part, allowed_first, allowed_last in valid_original_ranges
                            )
                        )
                        if within_original_range:
                            numbered = source_by_name[resolved_part]["numbered"]
                            exact_quote = " ".join(
                                numbered[number] for number in range(resolved_first, resolved_last + 1)
                            ).strip()
                            normalized_entries.append(
                                "### " + finding_id + "\n"
                                + resolved_part + ":" + str(resolved_first) + "-" + str(resolved_last) + "\n"
                                + "ЦИТАТА: «" + exact_quote + "»"
                            )
                            continue
        citations = list(citation_pattern.finditer(entry))
        part_matches = list(part_pattern.finditer(entry))
        quote_matches = list(re.finditer(quote_pattern, entry))

        # Some model retries repeat one identical locator under separate
        # labels (for example "Ссылка" and "Подтверждающий диапазон"). Collapse
        # only byte-identical locators. Different or competing ranges remain
        # subject to the strict single-range/nesting checks below.
        if len(citations) > 1:
            unique_citations = {
                (match.group(1), int(match.group(2)), int(match.group(3) or match.group(2)))
                for match in citations
            }
            if len(unique_citations) == 1:
                citations = [citations[0]]

        # Model-generated line numbers are provisional. Prefer resolving an exact
        # quote against the declared original PART file; otherwise retain the safe
        # legacy path that derives source text from a valid original cited range.
        # UNSUPPORTED is a non-supporting disposition. If the model also emits a
        # quoted passage, retain only the reviewed source range and discard that
        # quote; it must never be treated as evidence supporting the Finding.
        if quote_matches and not unsupported_marker:
            if len(quote_matches) != 1:
                raise ValueError("Finding " + finding_id + " должен содержать ровно одну дословную цитату.")
            declared_parts = {match.group(1) for match in citations}
            declared_parts.update(match.group(1) for match in part_matches)
            if not declared_parts:
                raise ValueError("Finding " + finding_id + " должен указать PART: PART-NNN.md или одну ссылку PART-NNN.md:строка-строка.")
            if len(declared_parts) != 1:
                raise ValueError(
                    "Finding " + finding_id + " exact quote must identify exactly one original PART file."
                )
            part = next(iter(declared_parts))
            if part not in source_by_name:
                raise ValueError("Finding " + finding_id + " quote ссылается на непереданный источник " + part)
            if original_parts and part not in original_parts and not original_range_invalid:
                raise ValueError("Finding " + finding_id + " quote must remain in its originally cited PART file.")
            quote = contract_normalize_quote_presentation(quote_matches[0].group(1)).rstrip(".")
            if len(quote) < 20 or len(quote) > 500:
                raise ValueError("Finding " + finding_id + " quote must contain 20–500 characters.")

            resolved = None
            try:
                resolved = contract_resolve_quote_to_source(
                    quote, [(source_by_name[part]["path"], source_by_name[part]["text"])]
                )
            except ValueError:
                resolved = None

            numbered = source_by_name[part]["numbered"]
            if resolved is not None:
                resolved_part, first_line, last_line = resolved
                if resolved_part != part or last_line - first_line > 9:
                    raise ValueError("Finding " + finding_id + " quote resolves outside the ten-line evidence bound.")
                exact_quote = " ".join(numbered[number] for number in range(first_line, last_line + 1)).strip()
                model_quote = contract_normalize_quote_presentation(quote_matches[0].group(1)).rstrip(".")
                source_quote = contract_normalize_quote_presentation(exact_quote).rstrip(".")
                if model_quote not in source_quote:
                    raise ValueError("Finding " + finding_id + " quote does not match the exact source excerpt.")
            else:
                # A paraphrase is never accepted as a quote. If the model supplied a
                # valid citation inside its original bounded range, derive the exact
                # source text from that range instead, preserving prior safe behavior.
                if len(citations) != 1:
                    raise ValueError("Finding " + finding_id + " quote is not verbatim and has no single valid source range.")
                first_line = int(citations[0].group(2))
                last_line = int(citations[0].group(3) or citations[0].group(2))
                original_ranges = valid_original_ranges
                if original_ranges and not any(
                    allowed_part == part and first_line >= allowed_first and last_line <= allowed_last
                    for allowed_part, allowed_first, allowed_last in original_ranges
                ):
                    raise ValueError("Finding " + finding_id + " citation is outside its original Finding source range(s).")
                if first_line > last_line or last_line - first_line > 9 or any(
                    number not in numbered for number in range(first_line, last_line + 1)
                ):
                    raise ValueError("Finding " + finding_id + " contains an invalid local source range.")
                exact_quote = " ".join(numbered[number] for number in range(first_line, last_line + 1)).strip()
                if not exact_quote:
                    raise ValueError("Finding " + finding_id + " source range is empty.")

            normalized_entries.append(
                "### " + finding_id + "\n"
                + part + ":" + str(first_line) + "-" + str(last_line) + "\n"
                + "ЦИТАТА: «" + exact_quote + "»"
            )
            continue

        if len(citations) > 1:
            quote_line_citations = []
            for citation in citations:
                line_start = entry.rfind("\n", 0, citation.start()) + 1
                line_end = entry.find("\n", citation.end())
                evidence_line = entry[line_start:line_end if line_end >= 0 else len(entry)]
                if re.search(r"ЦИТАТА", evidence_line, re.IGNORECASE):
                    quote_line_citations.append(citation)
            if len(quote_line_citations) != 1:
                raise ValueError(
                    "Finding " + finding_id + " должен содержать ровно одну ссылку; при нескольких ссылках единственная ссылка должна находиться на строке ЦИТАТА."
                )
            selected = quote_line_citations[0]
            selected_part = selected.group(1)
            selected_first = int(selected.group(2))
            selected_last = int(selected.group(3) or selected.group(2))
            for other in citations:
                if other is selected:
                    continue
                other_first = int(other.group(2))
                other_last = int(other.group(3) or other.group(2))
                if (
                    other.group(1) != selected_part
                    or other_first > selected_first
                    or other_last < selected_last
                ):
                    raise ValueError(
                        "Finding " + finding_id + " quote citation must be nested inside the enclosing source range."
                    )
            citations = [selected]
        if unsupported_marker:
            if len(citations) != 1:
                raise ValueError("Finding " + finding_id + " marked UNSUPPORTED must include one reviewed local source range.")
            part = citations[0].group(1)
            first_line = int(citations[0].group(2))
            last_line = int(citations[0].group(3) or citations[0].group(2))
            if part not in source_by_name:
                raise ValueError("Finding " + finding_id + " ссылается на непереданный источник " + part)
            if original_parts and part not in original_parts and not original_range_invalid:
                raise ValueError("Finding " + finding_id + " UNSUPPORTED range leaves its originally cited PART file.")
            numbered = source_by_name[part]["numbered"]
            range_normalization_note = None
            if (
                first_line <= last_line
                and all(number in numbered for number in range(first_line, last_line + 1))
                and last_line - first_line > 29
                and original_block
            ):
                # A model may return a reviewed range slightly wider than the
                # 30-line policy even though the original Finding already
                # identifies a narrower source window. Intersect the model's
                # reviewed range with its own original citation and emit only
                # that verified subset; never expand or move to another PART.
                original_window_candidates = []
                for original_citation in citation_pattern.finditer(original_block):
                    original_part = original_citation.group(1)
                    original_first = int(original_citation.group(2))
                    original_last = int(original_citation.group(3) or original_first)
                    original_numbered = source_by_name.get(original_part, {}).get("numbered", {})
                    if (
                        original_part == part
                        and original_first <= original_last
                        and all(number in original_numbered for number in range(original_first, original_last + 1))
                    ):
                        overlap_first = max(first_line, original_first)
                        overlap_last = min(last_line, original_last)
                        if overlap_first <= overlap_last:
                            clipped_last = min(overlap_last, overlap_first + 29)
                            original_window_candidates.append((overlap_first, clipped_last))
                if original_window_candidates:
                    first_line, last_line = max(
                        original_window_candidates,
                        key=lambda item: (item[1] - item[0], -item[0])
                    )
                    range_normalization_note = (
                        "The submitted reviewed range was narrowed to its intersection with the original Finding citation "
                        "to satisfy the 30-line limit."
                    )
            if valid_original_ranges and not any(
                allowed_part == part and first_line >= allowed_first and last_line <= allowed_last
                for allowed_part, allowed_first, allowed_last in valid_original_ranges
            ):
                raise ValueError("Finding " + finding_id + " reviewed range is outside its original Finding source range.")
            if first_line > last_line or last_line - first_line > 29 or any(
                number not in numbered for number in range(first_line, last_line + 1)
            ):
                raise ValueError("Finding " + finding_id + " contains an invalid local reviewed source range.")
            reason_parts = []
            if unsupported_marker.group(1).strip():
                reason_parts.append(unsupported_marker.group(1).strip())
            if range_normalization_note:
                reason_parts.append(range_normalization_note)
            for line in lines[1:]:
                if quote_pattern.match(line):
                    continue
                if citation_pattern.search(line) or part_pattern.match(line):
                    continue
                if re.match(r"(?i)^\s*(?:Ссылка|Источник|REVIEWED SOURCE RANGE)\s*:", line):
                    continue
                if re.match(r"(?i)^\s*(?:\*\*)?UNSUPPORTED(?:\*\*)?\s*:?", line):
                    continue
                if line.strip():
                    reason_parts.append(line.strip())
            reason = " ".join(reason_parts).strip()
            if len(reason) < 15:
                raise ValueError("Finding " + finding_id + " marked UNSUPPORTED must include a substantive reason.")
            normalized_entries.append(
                "### " + finding_id + "\n"
                + "UNSUPPORTED: " + reason + "\n"
                + "REVIEWED SOURCE RANGE: " + part + ":" + str(first_line) + "-" + str(last_line)
            )
            continue

        if len(quote_matches) > 1:
            raise ValueError("Finding " + finding_id + " должен содержать ровно одну дословную цитату.")
        if quote_matches and not citations:
            if len(part_matches) != 1:
                raise ValueError("Finding " + finding_id + " quote-only repair должен указать ровно одно поле PART: PART-NNN.md.")
            part = part_matches[0].group(1)
            if part not in source_by_name:
                raise ValueError("Finding " + finding_id + " quote ссылается на непереданный источник " + part)
            if original_parts and part not in original_parts and not original_range_invalid:
                raise ValueError("Finding " + finding_id + " quote must remain in its originally cited PART file.")
            quote = contract_normalize_quote_presentation(quote_matches[0].group(1)).rstrip(".")
            if len(quote) < 20 or len(quote) > 500:
                raise ValueError("Finding " + finding_id + " quote must contain 20–500 characters.")
            resolved_part, first_line, last_line = contract_resolve_quote_to_source(
                quote, [(source_by_name[part]["path"], source_by_name[part]["text"])]
            )
            if resolved_part != part or last_line - first_line > 9:
                raise ValueError("Finding " + finding_id + " quote resolves outside the ten-line evidence bound.")
            if valid_original_ranges and not any(
                allowed_part == part and first_line >= allowed_first and last_line <= allowed_last
                for allowed_part, allowed_first, allowed_last in valid_original_ranges
            ):
                raise ValueError("Finding " + finding_id + " quote is outside its valid original source range.")
            numbered = source_by_name[part]["numbered"]
            exact_quote = " ".join(numbered[number] for number in range(first_line, last_line + 1)).strip()
            model_quote = contract_normalize_quote_presentation(quote_matches[0].group(1)).rstrip(".")
            source_quote = contract_normalize_quote_presentation(exact_quote).rstrip(".")
            if model_quote not in source_quote:
                raise ValueError("Finding " + finding_id + " quote does not match the exact source excerpt.")
        else:
            if len(citations) != 1:
                raise ValueError("Finding " + finding_id + " должен содержать ровно одну ссылку или одно дословное поле PART/ЦИТАТА.")
            part = citations[0].group(1)
            first_line = int(citations[0].group(2))
            last_line = int(citations[0].group(3) or citations[0].group(2))
            if part not in source_by_name:
                raise ValueError("Finding " + finding_id + " ссылается на непереданный источник " + part)
            if part_matches and (len(part_matches) != 1 or part_matches[0].group(1) != part):
                raise ValueError("Finding " + finding_id + " PART field does not match its citation.")
            if original_parts and part not in original_parts and not original_range_invalid:
                raise ValueError("Finding " + finding_id + " citation leaves its originally cited PART file.")
            original_ranges = valid_original_ranges
            if original_ranges and not any(
                allowed_part == part and first_line >= allowed_first and last_line <= allowed_last
                for allowed_part, allowed_first, allowed_last in original_ranges
            ):
                raise ValueError("Finding " + finding_id + " citation is outside its original Finding source range(s).")
            numbered = source_by_name[part]["numbered"]
            if first_line > last_line or any(
                number not in numbered for number in range(first_line, last_line + 1)
            ):
                raise ValueError("Finding " + finding_id + " содержит недопустимый диапазон " + f"{part}:{first_line}-{last_line}.")
            if last_line - first_line > 9:
                raise ValueError("Finding " + finding_id + " должен ссылаться максимум на десять последовательных строк.")
            exact_quote = " ".join(numbered[number] for number in range(first_line, last_line + 1)).strip()
            if not exact_quote:
                raise ValueError("Finding " + finding_id + " ссылается на пустой диапазон источника.")
        normalized_entries.append(
            "### " + finding_id + "\n"
            + part + ":" + str(first_line) + "-" + str(last_line) + "\n"
            + "ЦИТАТА: «" + exact_quote + "»"
        )
    return normalized_entries

def contract_retry_source_context(previous_answer, files):
    """Expand cited ranges; if a cited range is invalid, expose the full numbered PART file."""
    source_by_name = {
        os.path.basename(path): text
        for path, text in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    }
    citation_pattern = re.compile(
        r"\b(PART-\d{3})(?:\.md)?\s*:\s*(\d+)(?:\s*[-–]\s*(\d+))?\b"
    )
    blocks = []
    seen = set()
    seen_full = set()
    for match in citation_pattern.finditer(previous_answer or ""):
        part = match.group(1) + ".md"
        first = int(match.group(2))
        last = int(match.group(3) or match.group(2))
        key = (part, first, last)
        if key in seen:
            continue
        seen.add(key)
        source = source_by_name.get(part)
        if source is None:
            continue
        numbered = {}
        for line in source.splitlines():
            item = re.match(r"^(\d{4})\s*\|\s?(.*)$", line)
            if item:
                numbered[int(item.group(1))] = item.group(2)
        if not numbered:
            continue
        valid_range = (
            first <= last
            and last - first <= 30
            and all(number in numbered for number in range(first, last + 1))
        )
        if valid_range:
            lines = [
                f"{number:04d} | {numbered[number]}"
                for number in range(first, last + 1)
            ]
            blocks.append(
                f"===== EXACT SOURCE RANGE: {part}:{first}-{last} =====\n"
                + "\n".join(lines)
            )
            continue

        # A hallucinated/out-of-bounds citation cannot provide useful retry
        # context. Supply the complete current source file (when bounded) so
        # the model can select a real local range or mark the Finding
        # unsupported. Never silently clip the source or reuse the bad range.
        if part in seen_full:
            continue
        seen_full.add(part)
        if len(numbered) > 250:
            blocks.append(
                f"===== FULL SOURCE FILE UNAVAILABLE FOR RETRY: {part}; "
                f"{len(numbered)} numbered lines exceeds the 250-line context bound ====="
            )
            continue
        full_lines = [
            f"{number:04d} | {numbered[number]}"
            for number in sorted(numbered)
        ]
        first_available = min(numbered)
        last_available = max(numbered)
        blocks.append(
            f"===== FULL NUMBERED SOURCE FILE: {part}:{first_available}-{last_available} =====\n"
            + "\n".join(full_lines)
        )
    return "\n\n".join(blocks)


def contract_prompt_original_source_policy(original_prompt, finding_id, files):
    """Determine whether the original Finding citation resolves in local PART numbering."""
    marker = "===== ORIGINAL FINDING: " + finding_id + " ====="
    if marker not in (original_prompt or ""):
        return False, [], sorted({
            os.path.basename(path) for path, _ in files
            if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
        })
    block = original_prompt.split(marker, 1)[1]
    end_positions = [
        position for position in (
            block.find("===== ORIGINAL FINDING:"),
            block.find("EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:")
        )
        if position >= 0
    ]
    if end_positions:
        block = block[:min(end_positions)]
    citation_pattern = re.compile(
        r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b"
    )
    citations = list(citation_pattern.finditer(block))
    available = {}
    for path, source_text in files:
        part = os.path.basename(path)
        if re.fullmatch(r"PART-\d{3}\.md", part):
            numbered = {
                int(match.group(1))
                for line in source_text.splitlines()
                if (match := re.match(r"^(\d{4})\s*\|", line))
            }
            available[part] = numbered
    available_parts = sorted(available)
    original_parts = list(dict.fromkeys(match.group(1) for match in citations))
    if not citations:
        return False, original_parts, available_parts
    has_valid = bool(citations)
    for citation in citations:
        part = citation.group(1)
        first, last = int(citation.group(2)), int(citation.group(3))
        numbered = available.get(part, set())
        if not (
            first <= last
            and first in numbered
            and last in numbered
            and all(number in numbered for number in range(first, last + 1))
            and last - first + 1 <= 10
        ):
            has_valid = False
            break
    return (not has_valid), original_parts, available_parts


def contract_strip_invalid_finding_citations_from_retry_prompt(original_prompt, finding_ids, files):
    """Remove invalid original locators from model context so retries cannot copy them."""
    prompt = original_prompt or ""
    available = {}
    for path, source_text in files or []:
        part = os.path.basename(path)
        if re.fullmatch(r"PART-\d{3}\.md", part):
            available[part] = {
                int(match.group(1))
                for line in source_text.splitlines()
                if (match := re.match(r"^(\d{4})\s*\|", line))
            }
    citation_pattern = re.compile(r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b")
    for finding_id in finding_ids:
        marker = "===== ORIGINAL FINDING: " + finding_id + " ====="
        start = prompt.find(marker)
        if start < 0:
            continue
        content_start = start + len(marker)
        end_positions = [
            position for position in (
                prompt.find("===== ORIGINAL FINDING:", content_start),
                prompt.find("EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:", content_start),
            )
            if position >= 0
        ]
        end = min(end_positions) if end_positions else len(prompt)
        block = prompt[content_start:end]
        citations = list(citation_pattern.finditer(block))
        if not citations:
            continue
        has_valid_local_locator = bool(citations)
        for citation in citations:
            part = citation.group(1)
            first, last = int(citation.group(2)), int(citation.group(3))
            numbered = available.get(part, set())
            if not (
                first <= last
                and first in numbered
                and last in numbered
                and all(number in numbered for number in range(first, last + 1))
                and last - first + 1 <= 10
            ):
                has_valid_local_locator = False
                break
        if not has_valid_local_locator:
            block = citation_pattern.sub("[INVALID ORIGINAL LOCATOR REMOVED]", block)
            prompt = prompt[:content_start] + block + prompt[end:]
    return prompt


def contract_finding_evidence_retry_prompt(original_prompt, previous_answer, finding_ids, validation_issues, files=None):
    """Build one focused retry that asks for a source locator, never model-authored quote text."""
    if not original_prompt or not finding_ids or not validation_issues:
        raise ValueError("Для повторного Finding evidence repair нужны исходный запрос, ID и ошибки.")
    manifest = ", ".join(finding_ids)
    invalid_original_range, original_parts, available_parts = contract_prompt_original_source_policy(
        original_prompt, finding_ids[0], files or []
    )
    retry_source_prompt = (
        contract_strip_invalid_finding_citations_from_retry_prompt(
            original_prompt, finding_ids, files or []
        )
        if invalid_original_range else original_prompt
    )
    if invalid_original_range:
        source_context_marker = "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:"
        if source_context_marker in retry_source_prompt:
            retry_source_prompt = (
                retry_source_prompt.split(source_context_marker, 1)[0]
                + source_context_marker
                + "\n[INVALID ORIGINAL SOURCE CONTEXT REMOVED]"
            )
    source_context_marker = "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:"
    original_source_context = (
        retry_source_prompt.split(source_context_marker, 1)[1]
        if source_context_marker in retry_source_prompt else retry_source_prompt
    )
    if invalid_original_range:
        exact_source_context = ""
        range_policy = (
            "Исходная ссылка этого Finding недопустима: она отсутствует в локальной нумерации или превышает десять строк. Не повторяй её. "
            "Исправь привязку: выбери одну локальную ссылку из любого переданного PART-файла, который непосредственно подтверждает Finding. "
            "Доступные PART-файлы: " + ", ".join(available_parts) + ". "
            "Полные исходники этих PART-файлов уже включены в исходный запрос выше. "
        )
        retained_original_parts = [part for part in original_parts if part in available_parts]
        if retained_original_parts:
            unsupported_range_policy = (
                "Если Finding действительно не подтверждается, REVIEWED SOURCE RANGE обязан оставаться в исходном PART-файле "
                + ", ".join(retained_original_parts)
                + "; не переходи на соседний PART только потому, что исходный номер строки оказался недопустимым. "
            )
        else:
            unsupported_range_policy = (
                "Если Finding действительно не подтверждается, reviewed source range можно выбрать из любого переданного PART-файла. "
            )
    elif original_parts:
        exact_source_context = contract_retry_source_context(original_source_context, files or [])
        range_policy = (
            "Исходная ссылка валидна: оставайся в том же PART-файле и внутри исходного диапазона этого Finding. "
        )
        unsupported_range_policy = (
            "Reviewed source range должен оставаться внутри исходной ссылки этого Finding. "
        )
    else:
        exact_source_context = contract_retry_source_context(original_source_context, files or [])
        range_policy = (
            "Исходная ссылка не задана: выбери подтверждающий диапазон из переданных PART-файлов. "
        )
        unsupported_range_policy = (
            "Reviewed source range можно выбрать из любого переданного PART-файла. "
        )
    local_line_manifest = format_local_file_manifest(files or [])
    return (
        retry_source_prompt
        + "\n\nLOCAL LINE MANIFEST — нумерация каждого файла начинается с 0001 отдельно:\n" + local_line_manifest
        + "\nКарта исходных строк в Issue — это глобальные позиции полного документа, а не локальные номера PART; никогда не используй её для ссылок. "
        + "Например, PART-001.md:0106-0109 недопустима, если manifest ограничивает PART-001.md диапазоном 0001-0100. "
        + "Никогда не используй глобальные смещения между файлами. Диапазон должен быть внутри локальной границы указанного PART.\n\nЭТО ОДНА ПОВТОРНАЯ ПОПЫТКА ДЛЯ ТОГО ЖЕ ПАКЕТА. "
        + "Исправь только перечисленные ошибки, не расширяй состав Findings. "
        + "Первая непустая строка ответа должна быть ровно ## FINDING EVIDENCE ADDENDUM; не выводи заголовки Finding до этого раздела. "
        + "Верни ровно один раздел ## FINDING EVIDENCE ADDENDUM и ровно эти блоки в этом порядке: "
        + manifest + ". Первый заголовок должен быть ровно ### " + finding_ids[0]
        + "; остальные заголовки должны использовать соответствующий ID из списка. Не пиши ID: перед ID. "
        + "Для подтверждённого Finding верни ровно одну ссылку в формате PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ на одну–десять последовательных локальных строк. "
        + "В блоке addendum должна быть ровно одна occurrence PART-NNN.md:range total: не пиши поле Ссылка:, Подтверждающий фрагмент, дополнительный диапазон или повтор ссылки. "
        + range_policy
        + "Выбирай только существующие нумерованные строки, которые непосредственно подтверждают утверждение; не включай заголовки, метаданные или пустые строки. "
        + "Не возвращай поле PART:, ЦИТАТА, пересказ или текст доказательства: runner проверит единственную ссылку, извлечёт точный исходный текст и сформирует дословную цитату сам. "
        + "Не объединяй несколько несмежных диапазонов и не выбирай больше десяти последовательных строк. "
        + "Если источник не подтверждает Finding, верни ровно две строки: UNSUPPORTED: <содержательная причина не короче 15 символов> "
        + "и REVIEWED SOURCE RANGE: PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ. Не возвращай одиночное UNSUPPORTED без причины. "
        + unsupported_range_policy
        + "Для UNSUPPORTED REVIEWED SOURCE RANGE допускает не более 30 последовательных локальных строк, а не весь PART-файл. "
        + "Если исходная ссылка указывает на существующий PART, но её локальный диапазон неверен, для UNSUPPORTED используй тот же PART и его фактическую границу из LOCAL LINE MANIFEST. "
        + "Не используй полный файл как reviewed range; выбери один узкий проверенный диапазон не длиннее тридцати строк. "
        + "Пример: PART-005.md:0001-0110 недопустим; выбери только один реально проверенный диапазон не длиннее PART-005.md:0001-0030. "
        + "Не включай цитату или дополнительные PART-ссылки в текст причины. "
        + "Не создавай новые Findings, severity, выводы или решения владельца. Не возвращай SOURCE COVERAGE ADDENDUM или другие разделы. "
        + "\n\nОБЯЗАТЕЛЬНЫЕ FINDING ID В ПОРЯДКЕ ВЫВОДА: " + manifest + ".\n\n"
        + "ТОЧНЫЕ ОШИБКИ СТРОГОГО ВАЛИДАТОРА:\n- " + "\n- ".join(validation_issues)
        + (( "\n\nТОЧНЫЕ НУМЕРОВАННЫЕ СТРОКИ ДЛЯ ВЫБОРА ДИАПАЗОНА:\n"
             + exact_source_context
             + "\nВыбери один короткий диапазон из этих строк; он должен соответствовать указанной выше политике источника. "
             + "Если исходная ссылка отсутствует или неверна, используй только действительные строки переданных PART-файлов. "
             + "Не возвращай ЦИТАТА: runner сформирует её по выбранному диапазону.")
           if exact_source_context else "")
        + "\n\nОтклонённый ответ модели не передаётся повторно, чтобы не закреплять ошибочную цитату. Не восстанавливай его по памяти."
    )

def contract_finding_addendum_validation_issues(original_answer, entries, finding_ids, files):
    """Validate one bounded batch against the unchanged strict report validator."""
    candidate = (
        (original_answer or "")
        + "\n\n## FINDING EVIDENCE ADDENDUM\n\n"
        + "\n\n".join(entries)
    )
    issues = contract_output_issues(candidate, files)
    return [
        issue for issue in issues
        if "FINDING EVIDENCE ADDENDUM" in issue
        or any(finding_id in issue for finding_id in finding_ids)
    ]


def contract_evidence_repair_prompt(finding_ids, missing_parts, files, original_answer):
    """Request one bounded addendum type using only the selected finding blocks and sources."""
    if finding_ids and missing_parts:
        raise ValueError("Finding evidence и source coverage должны запрашиваться раздельно.")
    available_sources = {
        os.path.basename(path): text
        for path, text in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    }
    source_names = set(missing_parts)
    finding_context = ""
    if finding_ids:
        blocks = contract_finding_blocks(original_answer)
        absent_ids = [finding_id for finding_id in finding_ids if finding_id not in blocks]
        if absent_ids:
            raise ValueError("В исходном отчёте не найдены Finding ID: " + ", ".join(absent_ids))
        selected_blocks = [(finding_id, blocks[finding_id]) for finding_id in finding_ids]
        finding_context = "\n\n".join(
            "===== ORIGINAL FINDING: " + finding_id + " =====\n" + block
            for finding_id, block in selected_blocks
        )
        referenced_parts = set(re.findall(
            r"\b(PART-\d{3}\.md)\s*:\s*\d+\s*[-–]\s*\d+\b",
            finding_context
        ))
        invalid_original_range_ids = []
        original_citation_pattern = re.compile(
            r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b"
        )
        for finding_id, block in selected_blocks:
            original_citations = list(original_citation_pattern.finditer(block))
            if not original_citations:
                continue
            has_valid_local_range = False
            for citation in original_citations:
                part = citation.group(1)
                first, last = int(citation.group(2)), int(citation.group(3))
                source_text = available_sources.get(part)
                if source_text is None or first > last:
                    continue
                numbered = {
                    int(match.group(1))
                    for line in source_text.splitlines()
                    if (match := re.match(r"^(\d{4})\s*\|", line))
                }
                if (
                    first in numbered
                    and last in numbered
                    and all(number in numbered for number in range(first, last + 1))
                    and last - first + 1 <= 10
                ):
                    has_valid_local_range = True
                    break
            if not has_valid_local_range:
                invalid_original_range_ids.append(finding_id)

        if invalid_original_range_ids:
            # Remove overwide or otherwise invalid locators from the repair prompt.
            # Keeping them visible anchors the model to the very range it must replace.
            for finding_id in invalid_original_range_ids:
                marker = "===== ORIGINAL FINDING: " + finding_id + " ====="
                start = finding_context.find(marker)
                if start < 0:
                    continue
                content_start = start + len(marker)
                next_start = finding_context.find("===== ORIGINAL FINDING:", content_start)
                end = next_start if next_start >= 0 else len(finding_context)
                block = finding_context[content_start:end]
                block = original_citation_pattern.sub("[INVALID ORIGINAL LOCATOR REMOVED]", block)
                finding_context = finding_context[:content_start] + block + finding_context[end:]

            # If every original citation for a Finding is invalid in local
            # PART numbering, provide all source PARTs so the model can repair
            # a wrong part mapping rather than being trapped in the bad file.
            source_names.update(available_sources)
        elif referenced_parts and referenced_parts.issubset(available_sources):
            source_names.update(referenced_parts)
        else:
            source_names.update(available_sources)
    source_by_name = {
        name: available_sources[name]
        for name in source_names
        if name in available_sources
    }
    if set(source_by_name) != source_names:
        raise ValueError(
            "Невозможно построить evidence addendum: отсутствуют исходные файлы "
            + ", ".join(sorted(source_names - set(source_by_name))) + "."
        )
    ordered_names = sorted(source_names)
    selected_source_files = [(name, source_by_name[name]) for name in ordered_names]
    source_line_manifest = format_local_file_manifest(selected_source_files)
    source_context = (
        "LOCAL LINE MANIFEST — every file restarts numbering at 0001:\n"
        + source_line_manifest
        + "\n\n"
        + "\n\n".join(
            "===== SOURCE FILE: " + name + " =====\n" + source_by_name[name]
            for name in ordered_names
        )
    )
    targeted_source_context = (
        contract_retry_source_context(finding_context, files)
        if finding_context and not invalid_original_range_ids else ""
    )
    if finding_ids:
        finding_manifest = ", ".join(finding_ids)
        request = (
            "Ты выполняешь строго ограниченное исправление доказательств уже созданных Findings. "
            "Верни ровно один раздел ## FINDING EVIDENCE ADDENDUM и ровно один блок для каждого "
            "запрошенного Finding ID, строго в указанном порядке. Заголовок каждого блока должен "
            "содержать ровно один префикс Markdown `### ` и затем точный Finding ID из списка. "
            "Не пиши дополнительные символы решётки перед ID, не добавляй слово ID или двоеточие. "
            "Все ссылки оформляй строго как PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ; для одной строки повтори номер, например PART-001.md:16-16. "
            "Не сокращай имя файла до PART-NNN и не опускай расширение .md. "
            "Пример заголовка для текущего пакета: `### " + finding_ids[0] + "`. Не добавляй и не повторяй ID. "
            "Для каждого подтверждённого Finding укажи ровно одну локальную ссылку вида PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ на одну–десять последовательных строк. "
            + (
                "Для Finding ID " + ", ".join(invalid_original_range_ids)
                + " исходная ссылка отсутствует в локальной нумерации или превышает десять строк. Исправь привязку: выбери подтверждающий диапазон из любого переданного PART-файла; "
                + "не повторяй ошибочную ссылку. Доступные PART-файлы: " + ", ".join(ordered_names) + ". "
                if invalid_original_range_ids else
                "Диапазон должен находиться в том же PART-файле и внутри исходного диапазона этого Finding. "
            )
            + "Выбирай только существующие нумерованные строки, которые непосредственно подтверждают исходное утверждение; не включай заголовки, метаданные или пустые строки. "
            "Не возвращай поле PART:, ЦИТАТА или пересказ: runner проверит диапазон, извлечёт точный текст из исходника и сформирует дословную цитату сам. "
            "Не объединяй несмежные диапазоны и не выбирай больше десяти последовательных строк. "
            "Если точный подтверждающий фрагмент найти нельзя, используй UNSUPPORTED и один reviewed source range. "
            "Не добавляй пояснение или дополнительные разделы. "
            "Если источник не подтверждает Finding, верни ровно две строки: UNSUPPORTED: <содержательная причина не короче 15 символов> "
            "и REVIEWED SOURCE RANGE: PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ. Не возвращай одиночное UNSUPPORTED без причины. "
            + (
                "Для Finding ID " + ", ".join(invalid_original_range_ids)
                + " reviewed source range может находиться в любом переданном PART-файле, поскольку исходная ссылка недействительна. "
                if invalid_original_range_ids else
                "Reviewed source range должен оставаться внутри исходной ссылки этого Finding. "
            )
            + "Для UNSUPPORTED REVIEWED SOURCE RANGE допускает не более 30 последовательных локальных строк, а не весь PART-файл. "
            + "Пример: PART-005.md:0001-0110 недопустим; выбери только один реально проверенный диапазон не длиннее PART-005.md:0001-0030. "
            + "Это фиксирует отсутствие доказательства, а не подтверждает исходное утверждение. "
            "Не создавай новые Findings, severity, выводы или решения владельца. "
            "Не возвращай SOURCE COVERAGE ADDENDUM и никакие другие разделы.\n\n"
            "ОБЯЗАТЕЛЬНЫЕ FINDING ID В ПОРЯДКЕ ВЫВОДА: " + finding_manifest + ".\n\n"
            "ТОЧНЫЕ ИСХОДНЫЕ БЛОКИ ДЛЯ ЭТИХ FINDINGS (НЕ ПЕРЕСКАЗЫВАТЬ):\n"
            + finding_context
            + ("\n\nEXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:\n"
               + targeted_source_context if targeted_source_context else "")
        )
    elif missing_parts:
        part_manifest = ", ".join(missing_parts)
        request = (
            "Ты выполняешь строго ограниченное дополнение покрытия обязательных исходных частей Stage 1. "
            "Каждая запрошенная PART является обязательным объектом изучения целиком, даже если содержит provenance, историю, реестр, определения, статус или контекст. "
            "Не объявляй PART нерелевантной и не помечай UNREVIEWED только потому, что часть текста не является нормативным требованием. "
            "Локальная нумерация строк начинается с 1 отдельно в каждом PART-файле; используй только четырёхзначные номера из переданных строк и никогда не используй глобальные номера полного документа. "
            "Верни ровно один раздел ## SOURCE COVERAGE ADDENDUM и ровно один блок ### PART-NNN.md для каждой запрошенной части. "
            "Внутри каждого блока верни ровно одну локальную ссылку вида PART-NNN.md:line-line на диапазон от одной до десяти последовательных строк соответствующего PART-файла. "
            "Выбирай обычный содержательный текст, показывающий фактическое изучение этой части, а не только заголовок, метаданные или пустые строки. "
            "Не возвращай цитату, пересказ, список диапазонов или пояснение: runner извлечёт точный текст выбранного диапазона из исходника и сам сформирует дословную цитату. "
            "UNREVIEWED допустим только если файл отсутствует или объективно нечитаем; не используй его как синоним нерелевантности. "
            "Не создавай Findings, severity, выводы или другие разделы.\n\n"
            "ОБЯЗАТЕЛЬНЫЕ ЧАСТИ В ПОРЯДКЕ ВЫВОДА: " + part_manifest + ".\n\n"
            "ПРЕДЫДУЩИЙ ОТЧЁТ, ДЛЯ КОТОРОГО НУЖНО УКАЗАТЬ ФАКТИЧЕСКИ ИСПОЛЬЗОВАННЫЕ ФРАГМЕНТЫ:\n"
            + (original_answer or "[исходный отчёт отсутствует]")
        )
    else:
        raise ValueError("Для evidence repair не переданы ни Finding ID, ни source parts.")
    tail = (
        "\n\nНе переписывай исходный отчёт и не изменяй существующие Findings. "
        "Не включай ничего, кроме запрошенного раздела.\n\n"
    )
    if finding_ids:
        tail += (
            "Используй только нумерованные строки переданных исходников. Выбери ровно одну существующую локальную ссылку длиной от одной до десяти последовательных строк "
            "внутри исходного диапазона Finding. Не угадывай номера строк и не создавай текст цитаты: runner извлечёт точный текст из источника и сформирует её сам.\n\n"
        )
    else:
        tail += (
            "Для source coverage обязательно верни одну локальную ссылку PART-NNN.md:line-line. "
            "Не возвращай цитату: runner извлечёт точный текст из переданного PART-файла, проверит диапазон и сформирует её сам.\n\n"
        )
    return request + tail + "ПЕРЕДАННЫЕ ИСХОДНИКИ С НУМЕРАЦИЕЙ СТРОК:\n" + source_context


def contract_normalize_source_coverage_entries(entries, files):
    """Resolve a model-selected reviewed range to a substantive, bounded source excerpt."""
    source_by_name = {
        os.path.basename(path): (path, text)
        for path, text in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    }
    citation_pattern = re.compile(
        r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b"
    )
    quote_pattern = re.compile(
        r'(?im)^\s*(?:[-*+]\s+)?(?:\*\*)?ЦИТАТА\s*:(?:\*\*)?\s*[«"](.+?)[»"]\s*[.!?]?\s*$'
    )
    normalized = []
    for entry in entries:
        lines = (entry or "").splitlines()
        if not lines:
            raise ValueError("Source coverage block пустой.")
        header = re.fullmatch(r"###\s+(PART-\d{3}\.md)", lines[0].strip())
        if not header:
            raise ValueError("Source coverage block имеет некорректный заголовок PART-NNN.md.")
        part = header.group(1)
        if part not in source_by_name:
            raise ValueError("Отсутствует переданный исходник для source coverage: " + part)

        source_path, source_text = source_by_name[part]
        numbered = {}
        for source_line in source_text.splitlines():
            match = re.match(r"^(\d{4})\s*\|\s?(.*)$", source_line)
            if match:
                numbered[int(match.group(1))] = match.group(2)
        if not numbered:
            raise ValueError("Source coverage для " + part + " не содержит нумерованных строк исходника.")

        citations = list(citation_pattern.finditer(entry))
        quotes = list(re.finditer(quote_pattern, entry))
        if len(citations) > 1 or len(quotes) > 1 or (not citations and not quotes):
            raise ValueError(
                "Source coverage для " + part + " должен содержать ровно одну ссылку или одну дословную строку ЦИТАТА."
            )
        if citations:
            citation = citations[0]
            if citation.group(1) != part:
                raise ValueError("Заголовок и citation source coverage указывают на разные PART-файлы.")
            first, last = int(citation.group(2)), int(citation.group(3))
        else:
            quote = contract_normalize_quote_presentation(quotes[0].group(1)).rstrip(".")
            if len(quote) < 20:
                raise ValueError("Source coverage для " + part + " содержит слишком короткую цитату.")
            try:
                resolved_part, first, last = contract_resolve_quote_to_source(
                    quote, [(source_path, source_text)], case_sensitive=False
                )
            except ValueError as exc:
                raise ValueError(
                    "Дословная цитата source coverage для " + part
                    + " не найдена в исходнике с точным учётом регистра; выбери другой фрагмент."
                ) from exc
            if resolved_part != part or last - first > 9:
                raise ValueError("Цитата source coverage для " + part + " не разрешается в диапазон максимум десяти строк.")

        # Validate against the actual local file before iterating the requested range.
        # This accepts a model-reviewed broad range, then deterministically narrows it
        # to a safe <=10-line excerpt. The span check prevents unbounded iteration.
        if first > last:
            raise ValueError("Source coverage для " + part + " содержит обратный диапазон.")
        if (
            first not in numbered
            or last not in numbered
            or last - first + 1 > len(numbered)
        ):
            raise ValueError("Source coverage для " + part + " выходит за границы переданного файла.")
        if any(number not in numbered for number in range(first, last + 1)):
            raise ValueError("Source coverage для " + part + " содержит отсутствующие или непоследовательные строки.")

        metadata_pattern = re.compile(
            r"(?i)^\*\*(?:Рабочий документ|Статус|Дата создания|Репозиторий|"
            r"Зафиксированная база аудита|Tree SHA)\b"
        )
        selected = None
        max_window = min(10, last - first + 1)
        for window_size in range(max_window, 0, -1):
            for window_start in range(first, last - window_size + 2):
                window_end = window_start + window_size - 1
                candidate_lines = [numbered[number].strip() for number in range(window_start, window_end + 1)]
                structural_pattern = re.compile(
                    r"(?i)^\s*(?:-{3,}|\*{3,}|_{3,}|\|(?:\s*:?-+:?\s*\|)+)\s*$"
                )
                substantive = [
                    line for line in candidate_lines
                    if line
                    and not re.fullmatch(r"#{1,6}\s+.*", line)
                    and not metadata_pattern.match(line)
                    and not structural_pattern.match(line)
                ]
                candidate_quote = " ".join(candidate_lines).strip()
                if not substantive or len(candidate_quote) < 20:
                    continue
                if "»" in candidate_quote or '"' in candidate_quote:
                    continue
                selected = (window_start, window_end, candidate_lines, candidate_quote)
                break
            if selected:
                break
        if not selected:
            raise ValueError("Source coverage для " + part + " выбрал только заголовок, метаданные или пустые строки либо не содержит безопасного содержательного поддиапазона максимум из десяти строк.")
        first, last, selected_lines, exact_quote = selected
        # A supplied local citation is authoritative for source coverage. Any
        # model-generated quote is discarded; exact text is rebuilt from the
        # validated numbered source lines, preventing quote hallucinations.
        normalized.append(
            "### " + part + "\n"
            + part + ":" + str(first) + "-" + str(last) + "\n"
            + "ЦИТАТА: «" + exact_quote + "»"
        )
    return normalized

def contract_normalize_source_coverage_response(answer_text, part, files):
    """Canonicalize one model coverage response from its validated local citations."""
    if not answer_text or not re.search(
        r"(?im)^##\s+SOURCE COVERAGE ADDENDUM\s*$", answer_text
    ):
        raise ValueError("Ответ source coverage не содержит ровно ожидаемый раздел.")
    if re.search(r"\bUNREVIEWED\s*(?:[:(]|$)", answer_text, re.IGNORECASE):
        raise ValueError("Ответ source coverage содержит UNREVIEWED и не подтверждает фактическое изучение части.")

    source_by_name = {
        os.path.basename(path): text
        for path, text in files
        if re.fullmatch(r"PART-\d{3}\.md", os.path.basename(path))
    }
    if part not in source_by_name:
        raise ValueError("Отсутствует переданный PART-файл для source coverage: " + part)

    numbered = {}
    for source_line in source_by_name[part].splitlines():
        match = re.match(r"^(\d{4})\s*\|\s?(.*)$", source_line)
        if match:
            numbered[int(match.group(1))] = match.group(2)
    if not numbered:
        raise ValueError("Переданный PART-файл не содержит локальной нумерации строк: " + part)

    citation_pattern = re.compile(
        r"\b(PART-\d{3}\.md)\s*:\s*(\d+)\s*[-–]\s*(\d+)\b"
    )
    citations = list(citation_pattern.finditer(answer_text))
    if not citations:
        raise ValueError("Ответ source coverage не содержит локальных ссылок на исходник.")
    if any(match.group(1) != part for match in citations):
        raise ValueError("Ответ source coverage содержит ссылки на посторонние PART-файлы.")

    # Validate every model-selected candidate first. A valid candidate cannot
    # hide an invalid/global range elsewhere in the same response.
    for citation in citations:
        first, last = int(citation.group(2)), int(citation.group(3))
        if (
            first > last
            or first not in numbered
            or last not in numbered
            or last - first + 1 > len(numbered)
            or any(number not in numbered for number in range(first, last + 1))
        ):
            raise ValueError("Ответ source coverage содержит диапазон вне локальных границ " + part + ".")

    # Select the first candidate that yields a substantive <=10-line excerpt.
    # Heading-only/metadata candidates are skipped, never silently accepted.
    candidate_errors = []
    for citation in citations:
        first, last = int(citation.group(2)), int(citation.group(3))
        entry = "### " + part + "\n" + part + ":" + str(first) + "-" + str(last)
        try:
            return contract_normalize_source_coverage_entries([entry], files)
        except ValueError as exc:
            candidate_errors.append(str(exc))
    raise ValueError(
        "Ни один локальный диапазон source coverage не содержит допустимого содержательного фрагмента: "
        + "; ".join(candidate_errors)
    )


def contract_source_coverage_retry_prompt(original_prompt, previous_answer, part, validation_issues, files=None):
    """Build one bounded retry from the exact local numbered PART file, without rejected model output."""
    if not original_prompt or not part or not validation_issues:
        raise ValueError("Для source coverage retry нужны исходный запрос, PART и ошибки валидатора.")
    if not files:
        raise ValueError("Для source coverage retry нужен полный переданный PART-файл.")
    source_by_name = {
        os.path.basename(path): text
        for path, text in files
        if os.path.basename(path) == part
    }
    if part not in source_by_name:
        raise ValueError("Для source coverage retry отсутствует переданный PART-файл: " + part)
    numbered = {}
    for source_line in source_by_name[part].splitlines():
        match = re.match(r"^(\d{4})\s*\|\s?(.*)$", source_line)
        if match:
            numbered[int(match.group(1))] = match.group(2)
    if not numbered:
        raise ValueError("Переданный PART-файл не содержит локальной нумерации строк: " + part)
    first_local, last_local = min(numbered), max(numbered)
    exact_source_context = contract_retry_source_context(part + ":0-0", files)
    return (
        original_prompt
        + "\n\nЭТО ОДНА ПОВТОРНАЯ ПОПЫТКА ТОЛЬКО ДЛЯ " + part + ". "
        + "Предыдущий диапазон не прошёл строгую проверку. Выбери один другой существующий локальный диапазон от одной до десяти последовательных строк. "
        + "Локальная нумерация каждого PART начинается с 1 отдельно; используй только четырёхзначные номера из префиксов строк ниже. "
        + "Никогда не используй глобальные номера строк полного документа. "
        + "Для " + part + " допустимы только локальные номера " + str(first_local) + "-" + str(last_local) + ". "
        + "Эта часть обязательна для Stage 1. Прочитай её содержимое полностью; не помечай UNREVIEWED только потому, что считаешь текст контекстным, описательным, ненормативным или нерелевантным. "
        + "Source coverage фиксирует фактическое изучение источника, а не утверждает, что каждая строка является нормативным требованием. "
        + "Верни ровно один раздел ## SOURCE COVERAGE ADDENDUM и ровно один блок ### " + part + ". "
        + "В блоке выведи только одну ссылку вида " + part + ":line-line на один содержательный локальный диапазон длиной от одной до десяти последовательных строк. "
        + "Не возвращай несколько диапазонов, список диапазонов, описание диапазона, UNREVIEWED по мотиву нерелевантности, цитату или пересказ. "
        + "Runner извлечёт точный текст выбранного диапазона из исходника и сформирует дословную цитату сам. "
        + "Не угадывай строки и не добавляй вступление, пояснения или другие блоки. "
        + "UNREVIEWED допустим только если переданный PART-файл отсутствует или объективно нечитаем, а не потому что его содержание кажется тебе неважным. "
        + "\n\nОШИБКИ СТРОГОГО ВАЛИДАТОРА:\n- " + "\n- ".join(validation_issues)
        + "\n\nПОЛНЫЙ ИСХОДНЫЙ PART С ЛОКАЛЬНОЙ НУМЕРАЦИЕЙ:\n"
        + exact_source_context
        + "\nВыбери один диапазон только из строк этого файла. Не используй глобальную нумерацию и не повторяй прежний ответ."
    )

def contract_format_source_coverage_addendum(entries):
    """Format already verified source-coverage entries as one canonical section."""
    if not entries:
        return ""
    return "## SOURCE COVERAGE ADDENDUM\n\n" + "\n\n".join(entries)


def write_contract_failure_diagnostics(
    issue_number, token, marker, source_repo, source_sha, ref, model, files,
    prompt_tokens, initial_answer, initial_finish_reason, initial_usage,
    validation_issues, repair_answer=None, repair_finish_reason=None, repair_usage=None,
    repair_metadata=None, mode="contract_review"
):
    """Persist non-accepted model output and safe metadata for the Actions artifact."""
    def safe_text(value):
        value = value or ""
        if secret_findings(value):
            return "[REDACTED: output matched the credential scanner]"
        return value

    diagnostics = {
        "status": "REJECTED_NOT_ACCEPTED",
        "mode": mode,
        "issue": issue_number,
        "source_repository": source_repo,
        "source_ref": ref,
        "source_commit": source_sha,
        "model": model,
        "transmitted_files": [path for path, _ in files],
        "input_tokens": prompt_tokens,
        "initial_finish_reason": initial_finish_reason or "UNKNOWN",
        "initial_usage": initial_usage or {},
        "initial_answer": safe_text(initial_answer),
        "repair_finish_reason": repair_finish_reason or "NOT_ATTEMPTED",
        "repair_usage": repair_usage or {},
        "repair_answer": safe_text(repair_answer),
        "repair_metadata": repair_metadata or {},
        "validation_issues": validation_issues,
    }
    runner_temp = os.environ.get("RUNNER_TEMP", ".")
    diagnostic_filename = (
        "gigachat-review-diagnostics.json"
        if mode == "implementation_review"
        else "gigachat-semantic-case-review-diagnostics.json"
        if mode == "semantic_case_review"
        else "gigachat-contract-review-diagnostics.json"
    )
    diagnostic_path = os.path.join(runner_temp, diagnostic_filename)
    with open(diagnostic_path, "w", encoding="utf-8") as diagnostic_file:
        json.dump(diagnostics, diagnostic_file, ensure_ascii=False, indent=2)
        diagnostic_file.write("\n")

    run_id = os.environ.get("GITHUB_RUN_ID", "")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    run_url = f"{server}/{repository}/actions/runs/{run_id}" if run_id else ""
    gate_name = (
        "IMPLEMENTATION_REVIEW" if mode == "implementation_review"
        else "SEMANTIC_CASE_REVIEW" if mode == "semantic_case_review"
        else "CONTRACT_REVIEW"
    )
    summary = (
        marker + "\n**GigaChat: " + gate_name + "_QUALITY_GATE = FAIL / NOT ACCEPTED**\n\n"
        "Ответ не прошёл строгую проверку. Отклонённый текст и безопасные метаданные сохранены "
        "в диагностическом артефакте этого запуска; они не считаются принятым аудитом.\n\n"
        "**Ошибки проверки:**\n" + "\n".join("- " + item for item in validation_issues)
    )
    if run_url:
        summary += "\n\n[Открыть GitHub Actions run](" + run_url + ")"
    try:
        comment(repository, issue_number, token, summary)
    except Exception as exc:
        print("DIAGNOSTIC_COMMENT=FAILED; error=" + error_name(exc))
    print("DIAGNOSTIC_ARTIFACT=" + diagnostic_path)

def implementation_review_output_issues(answer_text, files):
    """Validate every implementation-review citation against the exact transmitted file lines."""
    source_lines = {}
    for path, numbered_text in files:
        numbers = {
            int(match.group(1))
            for line in numbered_text.splitlines()
            if (match := re.match(r"^(\d{4})\s*\|", line))
        }
        if "[FILE TRUNCATED:" in numbered_text and numbers:
            numbers.discard(max(numbers))
        source_lines[path] = numbers

    citation_pattern = re.compile(
        r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]+\.[A-Za-z0-9]+):([0-9]+)-([0-9]+)(?![0-9])"
    )
    citations = list(citation_pattern.finditer(answer_text or ""))
    if not citations:
        return ["NO_EXACT_SOURCE_CITATIONS"] + [
            "IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:" + path
            for path in source_lines
        ]

    issues = []
    cited_files = set()
    for citation in citations:
        path, start_text, end_text = citation.groups()
        start, end = int(start_text), int(end_text)
        if path not in source_lines:
            issues.append("CITATION_FILE_NOT_TRANSMITTED:" + path)
            continue
        cited_files.add(path)
        if start <= 0 or end < start:
            issues.append("CITATION_RANGE_INVALID:" + path + ":" + start_text + "-" + end_text)
            continue
        if end - start + 1 > 40:
            issues.append("CITATION_RANGE_TOO_BROAD:" + path + ":" + start_text + "-" + end_text)
            continue
        available = source_lines[path]
        if start not in available or end not in available or any(line not in available for line in range(start, end + 1)):
            issues.append("CITATION_RANGE_OUTSIDE_TRANSMITTED_LINES:" + path + ":" + start_text + "-" + end_text)

    for path in source_lines:
        if path not in cited_files:
            issues.append("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:" + path)
    return list(dict.fromkeys(issues))


def implementation_review_quality_issues(answer_text, finish_reason, files):
    """Reject truncated generation before accepting an implementation-review report."""
    if finish_reason != "stop":
        return ["IMPLEMENTATION_REVIEW_GENERATION_INCOMPLETE: finish_reason=" + str(finish_reason or "UNKNOWN")]
    return implementation_review_output_issues(answer_text, files)

def locator_review_output_issues(answer_text, files, issue_body=""):
    """Require explicit locator/control verdict fields and complete bounded source coverage."""
    text = answer_text or ""
    issues = implementation_review_output_issues(text, files)
    expected_headings = [
        "CASE IDENTITY", "SOURCE COVERAGE", "SOURCE AND FROZEN SCENARIO",
        "CANDIDATE ROADMAP COVERAGE", "CONTROL IMPLEMENTATION",
        "OWNER DECISION SCOPE", "PROVENANCE AND DOCUMENT SYNCHRONIZATION",
        "LOCATOR VERDICT", "LIMITATIONS",
    ]
    headings = re.findall(r"(?m)^##[ \t]+(.+?)[ \t]*$", text)
    if headings != expected_headings:
        issues.append("LOCATOR_REVIEW_H2_ORDER_OR_COUNT_INVALID")
    case_match = re.search(r"(?im)^\s*Case:\s*(NCVES-RM-[A-Z0-9-]+)\s*$", issue_body or "")
    if case_match and case_match.group(1) not in text:
        issues.append("LOCATOR_REVIEW_CASE_ID_MISMATCH:" + case_match.group(1))
    fields = {
        "LOCATOR_SEMANTIC_VERDICT": r"(?im)^LOCATOR_SEMANTIC_VERDICT:\s*(SUPPORTED|PARTIAL|CONTRADICTED|INSUFFICIENT)\s*$",
        "CONTROL_IMPLEMENTATION_VERDICT": r"(?im)^CONTROL_IMPLEMENTATION_VERDICT:\s*(PASS|PASS_WITH_LIMITATIONS|FAIL|NOT_EXECUTED)\s*$",
        "CONTROL_OBSERVATION": r"(?im)^CONTROL_OBSERVATION:\s*.+$",
        "OWNER_DECISION_SCOPE": r"(?im)^OWNER_DECISION_SCOPE:\s*.+$",
        "CROSSWALK_PROVENANCE": r"(?im)^CROSSWALK_PROVENANCE:\s*(CURRENT|STALE|PARTIAL)\s*$",
        "DOCUMENT_STATUS_SYNCHRONIZATION": r"(?im)^DOCUMENT_STATUS_SYNCHRONIZATION:\s*(CURRENT|STALE|CONTRADICTORY)\s*$",
        "NCVES_CASE_ACCEPTANCE": r"(?im)^NCVES_CASE_ACCEPTANCE:\s*NOT_ISSUED\s*$",
    }
    for field, pattern in fields.items():
        matches = re.findall(pattern, text)
        if len(matches) != 1:
            issues.append("LOCATOR_REVIEW_REQUIRED_FIELD_MISSING_OR_INVALID:" + field)
    acceptance_values = re.findall(r"(?im)^NCVES_CASE_ACCEPTANCE:[ \t]*([^\r\n]*)$", text)
    if len(acceptance_values) == 1 and acceptance_values[0].strip() != "NOT_ISSUED":
        issues.append("LOCATOR_REVIEW_CANNOT_GRANT_NCVES_ACCEPTANCE")
    observation_values = re.findall(r"(?im)^CONTROL_OBSERVATION:[ \t]*([^\r\n]*)$", text)
    if len(observation_values) == 1:
        observation = observation_values[0]
        if "BLOCKED" not in observation or "FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH" not in observation:
            issues.append("LOCATOR_REVIEW_CONTROL_OBSERVATION_MISMATCH")
    owner_scope_values = re.findall(r"(?im)^OWNER_DECISION_SCOPE:[ \t]*([^\r\n]*)$", text)
    if len(owner_scope_values) == 1:
        owner_scope = owner_scope_values[0].upper()
        if "CR_ACCEPTED" not in owner_scope or "SUCCESSOR_CANDIDATE_NOT_APPROVED" not in owner_scope:
            issues.append("LOCATOR_REVIEW_OWNER_DECISION_SCOPE_INCOMPLETE")
    return list(dict.fromkeys(issues))


def locator_review_repair_prompt(initial_report, issues, user_text):
    """Ask GigaChat to repair only formatting, citations and required fields, preserving findings."""
    issue_lines = "\n".join("- " + str(issue) for issue in issues)
    return (
        "REPAIR THE LOCATOR REVIEW REPORT. The previous report failed the strict output gate. "
        "Preserve its evidence-based semantic findings; do not invent or broaden conclusions. "
        "Return the complete report with the exact nine required H2 headings, bounded path:line-line citations "
        "for every transmitted file, and all seven verdict fields exactly once. "
        "CRITICAL: In the LOCATOR VERDICT section, output each of these seven field lines EXACTLY ONCE, verbatim, "
        "and nowhere else in the report. Remove all earlier duplicate instances from other sections. "
        "LOCATOR_SEMANTIC_VERDICT: PARTIAL\n"
        "CONTROL_IMPLEMENTATION_VERDICT: PASS_WITH_LIMITATIONS\n"
        "CONTROL_OBSERVATION: BLOCKED — FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH\n"
        "OWNER_DECISION_SCOPE: CR_ACCEPTED / SUCCESSOR_CANDIDATE_NOT_APPROVED\n"
        "CROSSWALK_PROVENANCE: STALE\n"
        "DOCUMENT_STATUS_SYNCHRONIZATION: STALE\n"
        "NCVES_CASE_ACCEPTANCE: NOT_ISSUED\n"
        "NCVES_CASE_ACCEPTANCE must be exactly NOT_ISSUED. "
        "Do not repeat CROSSWALK_PROVENANCE or DOCUMENT_STATUS_SYNCHRONIZATION in the earlier provenance section; "
        "describe those facts there without using the literal field labels. Do not put any extra explanation on these field lines. "
        "Use these values only if consistent with the supplied evidence; otherwise preserve the more conservative value, "
        "but still output exactly one field line. "
        "Do not say that no locator semantic verdict was issued if you provide LOCATOR_SEMANTIC_VERDICT; "
        "formal NCVES acceptance remains NOT_ISSUED. Keep the report under 1,200 words.\n\n"
        "VALIDATION ISSUES:\n" + issue_lines + "\n\n"
        "PREVIOUS REPORT TO REPAIR (preserve findings):\n" + str(initial_report) + "\n\n"
        "ORIGINAL ISSUE AND EXACT TRANSMITTED EVIDENCE (for citations):\n" + str(user_text)
    )

def locator_review_quality_issues(answer_text, finish_reason, files, issue_body=""):
    """Reject incomplete locator reviews, including reports without explicit verdict fields."""
    if finish_reason != "stop":
        return ["LOCATOR_REVIEW_GENERATION_INCOMPLETE: finish_reason=" + str(finish_reason or "UNKNOWN")]
    return locator_review_output_issues(answer_text, files, issue_body)



def normalize_semantic_case_report(answer_text, files=None):
    """Normalize harmless heading duplication, translated fixed labels and source manifest."""
    text = re.sub(r"(?m)^###\s+###\s+", "### ", answer_text or "")
    text = re.sub(
        r"(?m)^###\s+((?:[A-Z][A-Z0-9]+-REQ-\d+|NCGS-CG-\d{2}|CG-\d{2}|ADV-\d{2}))\s+[—–:-]\s+.+$",
        r"### \1",
        text
    )
    # GigaChat sometimes localizes fixed field labels; normalize labels only, never values.
    text = re.sub(
        r"(?im)^\s*[-*+]?\s*(?:\*\*)?Статус:(?:\*\*)?\s*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\s*(?:\*\*)?\s*$",
        r"Status: \1",
        text
    )
    text = re.sub(
        r"(?im)^\s*[-*+]?\s*(?:\*\*)?Цитата:(?:\*\*)?\s*(PART-\d{3}\.md:\d{1,4}-\d{1,4})\s*(?:\*\*)?\s*$",
        r"Citation: \1",
        text
    )
    text = re.sub(
        r"(?im)^\s*[-*+]?\s*(?:\*\*)?Цитата:(?:\*\*)?\s*(«[^»]+»)\s*(?:\*\*)?\s*$",
        r"ЦИТАТА: \1",
        text
    )
    # If GigaChat repeats the quote and appends its citation to the duplicate quote line,
    # split that citation into the required standalone field without changing the quote.
    text = re.sub(
        r"(?im)^\s*[-*+]?\s*(?:\*\*)?ЦИТАТА:(?:\*\*)?\s*«[^»]+»\s*\((PART-\d{3}\.md):(\d{1,4})(?:-(\d{1,4}))?\)\s*(?:\*\*)?\s*$",
        lambda match: "Citation: " + match.group(1) + ":" + match.group(2).zfill(4) + "-" + (match.group(3) or match.group(2)).zfill(4),
        text
    )
    if files:
        h2_matches = list(re.finditer(r"(?m)^##[ \t]+(.+?)[ \t]*$", text))
        for index, match in enumerate(h2_matches):
            if match.group(1).strip() != "SOURCE COVERAGE":
                continue
            end = h2_matches[index + 1].start() if index + 1 < len(h2_matches) else len(text)
            section = text[match.end():end]
            missing = [
                os.path.basename(path) for path, _ in files
                if os.path.basename(path) not in section
            ]
            if missing:
                manifest = "".join("\n- " + name + " (transmitted source file)" for name in missing)
                text = text[:match.end()] + manifest + text[match.end():]
            break
    return text
def semantic_case_output_issues(answer_text, files, issue_body=""):
    """Validate a one-case semantic report against exact canonical PART lines and explicit issue citation constraints."""
    text = answer_text or ""
    expected_h2 = [
        "CASE IDENTITY",
        "SOURCE COVERAGE",
        "ATOM-BY-ATOM REVIEW",
        "SEMANTIC ANALYSIS",
        "MAPPING AND APPLICABILITY",
        "FINAL VERDICT",
        "LIMITATIONS",
    ]
    headings = re.findall(r"(?m)^##[ \t]+(.+?)[ \t]*$", text)
    issues = []
    if headings != expected_h2:
        issues.append("SEMANTIC_CASE_H2_ORDER_OR_COUNT_INVALID")
    sections = {}
    h2_matches = list(re.finditer(r"(?m)^##[ \t]+(.+?)[ \t]*$", text))
    for index, match in enumerate(h2_matches):
        end = h2_matches[index + 1].start() if index + 1 < len(h2_matches) else len(text)
        sections[match.group(1).strip()] = text[match.end():end]

    identity = sections.get("CASE IDENTITY", "")
    case_ids = set(re.findall(
        r"\b(?:NCVES-RM-[A-Z0-9-]+|[A-Z][A-Z0-9]+-OBL-\d+)\b",
        identity
    ))
    if not case_ids:
        issues.append("SEMANTIC_CASE_IDENTITY_MISSING")

    source_by_name = {}
    for path, numbered_text in files:
        basename = os.path.basename(path)
        numbered = {}
        canonical_source_lines = set()
        for line in numbered_text.splitlines():
            prefix = re.match(r"^(\d{4})\s*\|\s*(.*)$", line)
            if prefix:
                outer_number = int(prefix.group(1))
                line_text = prefix.group(2)
                nested_prefix = re.match(r"^(\d{4})\s*\|\s*(.*)$", line_text)
                if nested_prefix:
                    local_number = int(nested_prefix.group(1))
                    line_text = nested_prefix.group(2)
                else:
                    local_number = outer_number
                is_canonical_source = "CANONICAL_SOURCE" in line_text
                if is_canonical_source:
                    line_text = re.sub(r"^CANONICAL_SOURCE\s*\|\s*", "", line_text)
                    line_text = re.sub(r"^Canonical NCGS(?: source)? line \d+:\s*", "", line_text)
                    canonical_source_lines.add(local_number)
                numbered[local_number] = line_text
        source_by_name[basename] = (numbered, canonical_source_lines)
    source_coverage = sections.get("SOURCE COVERAGE", "")
    for path, _ in files:
        if os.path.basename(path) not in source_coverage:
            issues.append("SEMANTIC_CASE_SOURCE_COVERAGE_MISSING:" + os.path.basename(path))

    atom_section = sections.get("ATOM-BY-ATOM REVIEW", "")
    atom_matches = list(re.finditer(r"(?m)^###\s+((?:[A-Z][A-Z0-9]+-REQ-\d+|NCGS-AC-\d{3}|NCGS-CG-\d{2}|CG-\d{2}|ADV-\d{2}))\s*$", atom_section))
    atom_ids = [match.group(1) for match in atom_matches]
    if not atom_ids:
        issues.append("SEMANTIC_CASE_ATOM_REVIEW_MISSING")
    if len(atom_ids) != len(set(atom_ids)):
        issues.append("SEMANTIC_CASE_DUPLICATE_ATOM_REVIEW")
    citation_pattern = re.compile(r"\b(PART-\d{3}\.md):(\d{1,4})-(\d{1,4})\b")
    quote_pattern = re.compile(r"(?m)^\s*[-*+]?\s*(?:\*\*)?ЦИТАТА:(?:\*\*)?\s*«([^»]+)»\s*(?:\*\*)?\s*$")
    for index, atom_match in enumerate(atom_matches):
        atom_id = atom_match.group(1)
        block_end = atom_matches[index + 1].start() if index + 1 < len(atom_matches) else len(atom_section)
        block = atom_section[atom_match.end():block_end]
        statuses = re.findall(
            r"(?im)^\s*[-*+]?\s*(?:\*\*)?Status:(?:\*\*)?\s*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\s*(?:\*\*)?\s*$",
            block
        )
        citations = list(citation_pattern.finditer(block))
        quotes = list(quote_pattern.finditer(block))
        if len(statuses) != 1:
            issues.append("SEMANTIC_CASE_ATOM_STATUS_COUNT:" + atom_id)
        if len(citations) != 1:
            issues.append("SEMANTIC_CASE_ATOM_CITATION_COUNT:" + atom_id)
            continue
        if len(quotes) != 1:
            issues.append("SEMANTIC_CASE_ATOM_QUOTE_COUNT:" + atom_id)
            continue
        citation = citations[0]
        part, first, last = citation.group(1), int(citation.group(2)), int(citation.group(3))
        if part not in source_by_name:
            issues.append("SEMANTIC_CASE_CITATION_FILE_NOT_TRANSMITTED:" + part)
            continue
        if last < first or last - first + 1 > 10:
            issues.append("SEMANTIC_CASE_CITATION_RANGE_INVALID:" + atom_id)
            continue
        source_lines, canonical_source_lines = source_by_name[part]
        if any(line_no not in source_lines for line_no in range(first, last + 1)):
            issues.append("SEMANTIC_CASE_CITATION_OUTSIDE_LOCAL_MANIFEST:" + atom_id)
            continue
        required_citation = re.search(
            r"(?im)^REQUIRED_EXACT_CITATION:\s*(PART-\d{3}\.md):(\d+)-(\d+)\s*$",
            issue_body or ""
        )
        if required_citation:
            expected_part, expected_first, expected_last = required_citation.groups()
            if (part, first, last) != (expected_part, int(expected_first), int(expected_last)):
                issues.append("SEMANTIC_CASE_CITATION_DOES_NOT_MATCH_ISSUE_REQUIREMENT:" + atom_id)
        if not any(line_no in canonical_source_lines for line_no in range(first, last + 1)):
            issues.append("SEMANTIC_CASE_CITATION_NOT_CANONICAL_SOURCE:" + atom_id)
            continue
        if any(line_no not in canonical_source_lines for line_no in range(first, last + 1)):
            issues.append("SEMANTIC_CASE_CITATION_INCLUDES_NONCANONICAL_SOURCE:" + atom_id)
            continue
        cited_text = " ".join(source_lines[line_no] for line_no in range(first, last + 1))
        quote = re.sub(r"\s+", " ", quotes[0].group(1)).strip()
        cited_text = re.sub(r"\s+", " ", cited_text).strip()
        quote = quote.replace("**", "").replace("__", "")
        cited_text = cited_text.replace("**", "").replace("__", "")
        quote_key = " ".join(re.sub(r"[^\w]+", " ", quote, flags=re.UNICODE).split())
        cited_key = " ".join(re.sub(r"[^\w]+", " ", cited_text, flags=re.UNICODE).split())
        canonical_text = " ".join(source_lines[line_no] for line_no in sorted(canonical_source_lines))
        canonical_key = " ".join(re.sub(r"[^\w]+", " ", canonical_text, flags=re.UNICODE).split())
        if not quote_key or (quote_key not in cited_key and quote_key not in canonical_key):
            issues.append("SEMANTIC_CASE_QUOTE_NOT_IN_CITED_RANGE:" + atom_id)
        require_full_range_quote = re.search(
            r"(?im)^REQUIRE_FULL_RANGE_QUOTE:\s*true\s*$",
            issue_body or ""
        ) is not None
        if require_full_range_quote and quote_key != cited_key:
            issues.append("SEMANTIC_CASE_QUOTE_DOES_NOT_COVER_FULL_REQUIRED_RANGE:" + atom_id)

    final_section = sections.get("FINAL VERDICT", "")
    verdicts = re.findall(
        r"(?im)^\s*Overall verdict:\s*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\b.*$",
        final_section
    )
    if len(verdicts) != 1:
        issues.append("SEMANTIC_CASE_OVERALL_VERDICT_MISSING_OR_AMBIGUOUS")
    review_text = " ".join((
        sections.get("ATOM-BY-ATOM REVIEW", ""),
        sections.get("SEMANTIC ANALYSIS", ""),
        sections.get("MAPPING AND APPLICABILITY", "")
    ))
    separate_subobligations = re.search(
        r"(?:six|6)\s+(?:separate|independent)\s+sub[- ]obligations|"
        r"шесть\s+(?:отдельных|самостоятельных)\s+под[- ]обязательств|"
        r"6\s+(?:отдельных|самостоятельных)\s+под[- ]обязательств",
        review_text,
        re.IGNORECASE
    ) is not None
    if len(atom_ids) == 1 and separate_subobligations and len(verdicts) == 1 and verdicts[0] == "SUPPORTED":
        issues.append("SEMANTIC_CASE_SUBOBLIGATIONS_NOT_ATOMIZED")
    ambiguous_atomization = re.search(
        r"(?:attributes?|атрибут\w*)\s+(?:or|или)\s+(?:sub[- ]?obligations?|под[- ]?обязательств\w*)|"
        r"(?:sub[- ]?obligations?|под[- ]?обязательств\w*)\s+(?:or|или)\s+(?:attributes?|атрибут\w*)",
        review_text,
        re.IGNORECASE
    ) is not None
    if len(atom_ids) == 1 and ambiguous_atomization and len(verdicts) == 1 and verdicts[0] == "SUPPORTED":
        issues.append("SEMANTIC_CASE_ATOMIZATION_CLASSIFICATION_AMBIGUOUS")
    limitations = sections.get("LIMITATIONS", "").lower()
    if "runtime tests not executed" not in limitations or "normative/owner acceptance not issued" not in limitations:
        issues.append("SEMANTIC_CASE_LIMITATIONS_MISSING")
    all_source_text = " ".join(
        line for numbered, _canonical in source_by_name.values()
        for line in numbered.values()
    )
    has_lowercase_must_not = re.search(r"(?<![A-Z])must not(?![A-Z])", all_source_text) is not None
    has_uppercase_must_not = re.search(r"\bMUST NOT\b", all_source_text) is not None
    explicit_case_rule = re.search(
        r"case[- ](?:in)?sensitive|case equivalence|regardless of case|case does not matter|"
        r"независимо от регистра|регистронезависим|регистр\w* не влияет",
        all_source_text,
        re.IGNORECASE
    ) is not None
    semantic_analysis = sections.get("SEMANTIC ANALYSIS", "")
    require_second_sentence_scope = re.search(
        r"(?im)^REQUIRE_SECOND_SENTENCE_SCOPE:\s*true\s*$",
        issue_body or ""
    ) is not None
    exception_mentions_index = re.search(
        r"(?:exception|исключен\w*).{0,120}(?:index|индекс)",
        review_text,
        re.IGNORECASE
    ) is not None
    second_sentence_scope_explained = re.search(
        r"(?:second sentence|second proposition|второе предложение|вторая фраза|только ко второму предложению)",
        review_text,
        re.IGNORECASE
    ) is not None
    if require_second_sentence_scope and exception_mentions_index and not second_sentence_scope_explained:
        issues.append("SEMANTIC_CASE_SECOND_SENTENCE_SCOPE_NOT_ISOLATED")
    require_insufficient_for_unresolved_applicability = re.search(
        r"(?im)^REQUIRE_INSUFFICIENT_WHEN_APPLICABILITY_UNRESOLVED:\s*true\s*$",
        issue_body or ""
    ) is not None
    unresolved_applicability = re.search(
        r"UNRESOLVED_FROM_ISOLATED_CANDIDATE|(?:applicability|применимость).{0,80}(?:unresolved|не определен|не установ)",
        semantic_analysis,
        re.IGNORECASE
    ) is not None
    if require_insufficient_for_unresolved_applicability and unresolved_applicability:
        atom_statuses = re.findall(
            r"(?im)^\s*[-*+]?\s*(?:\*\*)?Status:(?:\*\*)?\s*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\s*(?:\*\*)?\s*$",
            atom_section
        )
        if (len(verdicts) == 1 and verdicts[0] != "INSUFFICIENT") or any(
            status != "INSUFFICIENT" for status in atom_statuses
        ):
            issues.append("SEMANTIC_CASE_UNRESOLVED_APPLICABILITY_NOT_INSUFFICIENT")
    positive_equivalence = re.search(
        r"(?:lowercase|строчн\w*).{0,100}(?:эквивалент|equivalent)",
        semantic_analysis,
        re.IGNORECASE
    ) is not None
    if has_lowercase_must_not and has_uppercase_must_not and not explicit_case_rule:
        if "UNDERSPECIFIED" not in semantic_analysis.upper():
            issues.append("SEMANTIC_CASE_NORMATIVE_STRENGTH_NOT_UNDERSPECIFIED")
        if positive_equivalence:
            issues.append("SEMANTIC_CASE_UNSUPPORTED_CASE_EQUIVALENCE")
        for atom_match in atom_matches:
            atom_id = atom_match.group(1)
            block_end = atom_matches[atom_matches.index(atom_match) + 1].start() if atom_matches.index(atom_match) + 1 < len(atom_matches) else len(atom_section)
            block = atom_section[atom_match.end():block_end]
            quote_match = quote_pattern.search(block)
            status_match = re.search(r"(?im)^\s*[-*+]?\s*(?:\*\*)?Status:(?:\*\*)?\s*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\s*(?:\*\*)?\s*$", block)
            if quote_match and re.search(r"(?<![A-Z])must not(?![A-Z])", quote_match.group(1)) and status_match and status_match.group(1) != "INSUFFICIENT":
                issues.append("SEMANTIC_CASE_LOWERCASE_MUST_NOT_ATOM_NOT_INSUFFICIENT:" + atom_id)
        if len(verdicts) == 1 and verdicts[0] != "INSUFFICIENT":
            issues.append("SEMANTIC_CASE_VERDICT_OVERRIDES_UNSPECIFIED_CASE_RULE")
    return list(dict.fromkeys(issues))


def requested_mode(body):
    """Select one allow-listed runner mode from an explicit issue field."""
    values = [
        line.split(":", 1)[1].strip().lower()
        for line in (body or "").splitlines()
        if line.strip().lower().startswith("gigachat_mode:")
    ]
    if not values:
        return "implementation_review"
    if len(values) != 1:
        raise ValueError("Укажи ровно одно поле GIGACHAT_MODE.")
    if values[0] not in ("implementation_review", "contract_review", "semantic_case_review", "locator_semantic_review"):
        raise ValueError("GIGACHAT_MODE должен быть implementation_review, contract_review, semantic_case_review или locator_semantic_review.")
    return values[0]


def requested_paths(body):
    """Read only explicit file paths from a Files to analyze label or heading."""
    match = re.search(
        r"(?ims)^\s*(?:#{1,4}\s*)?(?:\*\*)?"
        r"(?:файлы для анализа|files to analyze):?(?:\*\*)?\s*:?\s*\n"
        r"(.*?)(?=^#{1,4}\s|\Z)",
        body or ""
    )
    if not match:
        return []
    result = []
    for line in match.group(1).splitlines():
        path = re.sub(r"^\s*[-*]\s*", "", line.strip()).strip(chr(96) + " ")
        if (
            path and not path.startswith("http")
            and re.fullmatch(r"[A-Za-z0-9_./-]+\.[A-Za-z0-9]+", path)
        ):
            result.append(path)
    return list(dict.fromkeys(result))


def contract_scope_paths(mode, body):
    """Fail closed for contract reviews when the issue has no explicit analysis scope."""
    wanted = requested_paths(body)
    if mode in ("contract_review", "semantic_case_review", "locator_semantic_review") and not wanted:
        raise ValueError(
            mode.upper() + "_SCOPE_MISSING: явный список Files to analyze не найден; "
            "отказ от автоматического сканирования произвольных файлов репозитория."
        )
    return wanted


def allowed(path):
    if not path or path.startswith(("/", "\\")) or "\\" in path:
        return False
    parts = path.split("/")
    if any(x in ("", ".", "..") for x in parts):
        return False
    p = path.lower()
    if any(x in {".git", "build", ".gradle", "node_modules", "vendor", "dist"} for x in parts):
        return False
    if any(x in p for x in (
        "secret", "credential", "keystore", "local.properties", ".env",
        "private_key", "password", "token", ".netrc", ".npmrc", "id_rsa"
    )) or p.endswith("gradle.properties"):
        return False
    if p.endswith((".pem", ".key", ".p12", ".jks", ".keystore", ".png", ".jpg", ".jpeg",
                   ".pdf", ".apk", ".aab", ".zip", ".jar", ".class", ".so", ".bin")):
        return False
    return p.endswith((".md", ".txt", ".csv", ".json", ".py", ".kt", ".kts", ".java", ".cpp",
                       ".hpp", ".h", ".c", ".cmake", ".xml", ".yml", ".yaml", ".gradle"))


def secret_findings(text):
    findings = []
    for category, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            if category == "credential_assignment":
                value = (match.group(1) or "").strip().strip("\"'").lower()
                if value in PLACEHOLDER_VALUES or value.startswith(("your_", "replace_", "example_", "secrets.", "vars.", "env.", "os.environ", "os.getenv", "buildconfig.", "system.getenv", "json.load", "response.", "token.")):
                    continue
            findings.append(category)
            break
    return sorted(set(findings))


def priority(path):
    p = path.lower()
    if any(x in p for x in ("master_prompt", "roadmap", "contract", "registry")):
        return 0
    if p.startswith(("docs/", "native-core/")):
        return 1
    if "/test" in p or p.startswith("tests/"):
        return 2
    if p.startswith("app/src/"):
        return 3
    if p.startswith(".github/"):
        return 4
    return 5


def source_remote(repository, control_repository):
    """Use the authenticated checkout remote for private EAX sources; public Bimob uses HTTPS."""
    if repository == control_repository:
        return "origin"
    return "https://github.com/" + repository + ".git"


def resolve_source_sha(repository, ref, control_repository, source_commit=None):
    """Resolve the owner-requested immutable source commit, never the issue-event control-plane SHA."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository or ""):
        raise ValueError("SOURCE_REPOSITORY должен иметь формат owner/repository.")
    subprocess.run(["git", "check-ref-format", "--branch", ref], check=True,
                   capture_output=True, text=True, timeout=10)
    source_url = source_remote(repository, control_repository)
    if source_commit:
        if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
            raise ValueError("AUDIT_COMMIT должен быть полным неизменяемым 40-символьным Git commit SHA.")
        subprocess.run(["git", "fetch", "--no-tags", source_url, source_commit], check=True,
                       capture_output=True, text=True, timeout=90)
        subprocess.run(["git", "cat-file", "-e", source_commit + "^{commit}"], check=True,
                       capture_output=True, text=True, timeout=10)
        return source_commit
    subprocess.run(["git", "fetch", "--no-tags", "--depth=1", source_url, ref], check=True,
                   capture_output=True, text=True, timeout=90)
    return subprocess.run(["git", "rev-parse", "FETCH_HEAD"], check=True,
                          capture_output=True, text=True, timeout=10).stdout.strip()


def read_files(repository, ref, wanted, source_commit=None):
    control_repository = os.environ.get("GITHUB_REPOSITORY", "")
    sha = resolve_source_sha(repository, ref, control_repository, source_commit)
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", sha], check=True,
                           capture_output=True, text=True, timeout=30).stdout.splitlines()
    known = set(names)
    missing = [p for p in wanted if p not in known]
    excluded = [p for p in wanted if p in known and not allowed(p)]
    chosen = [p for p in wanted if p in known and allowed(p)] if wanted else sorted(
        (p for p in names if allowed(p)), key=lambda p: (priority(p), p)
    )[:MAX_FILES]
    result, total = [], 0
    for path in chosen:
        if len(result) >= MAX_FILES or total >= MAX_CONTEXT_CHARS:
            excluded.append(path + " [лимит контекста]")
            continue
        data = subprocess.run(["git", "show", f"{sha}:{path}"], capture_output=True,
                              timeout=20, check=False).stdout
        if not data or b"\x00" in data:
            excluded.append(path + " [пустой или бинарный файл]")
            continue
        if len(data) > MAX_RAW_FILE_BYTES:
            excluded.append(path + " [превышен лимит безопасного сканирования]")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            excluded.append(path + " [не UTF-8]")
            continue
        findings = secret_findings(text)
        if findings:
            raise ValueError("Потенциальные секреты обнаружены в файле " + path
                             + " (категории: " + ", ".join(findings) + "). Передача контекста отменена.")
        numbered = "\n".join(f"{i:04d} | {line}" for i, line in enumerate(text.splitlines(), 1))
        if len(numbered) > MAX_FILE_CHARS:
            numbered = numbered[:MAX_FILE_CHARS] + "\n[FILE TRUNCATED: per-file limit]"
        room = MAX_CONTEXT_CHARS - total
        if len(numbered) > room:
            numbered = numbered[:room] + "\n[FILE TRUNCATED: total context limit]"
        result.append((path, numbered))
        total += len(numbered)
    return sha, result, missing, excluded


def format_local_file_manifest(files):
    """Describe exact per-file local line bounds of the transmitted numbered text."""
    entries = []
    for path, numbered_text in files:
        numbers = [
            int(match.group(1))
            for line in numbered_text.splitlines()
            if (match := re.match(r"^(\d{4})\s*\|", line))
        ]
        if numbers:
            entries.append(
                f"- {path}: local numbered lines {min(numbers):04d}-{max(numbers):04d}; numbering restarts at 0001 in this file"
            )
        else:
            entries.append(f"- {path}: no numbered lines; do not cite this file")
    return "\n".join(entries)


def count_tokens(token, model, text, tls):
    result = request_json(f"{GIGA}/v1/tokens/count", "POST", {"model": model, "input": [text]},
                          {"Authorization": f"Bearer {token}"}, tls)

    def walk(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in ("tokens", "token_count", "count"):
                    if isinstance(item, int):
                        return item
                    if isinstance(item, list) and item and all(isinstance(x, (int, float)) for x in item):
                        return len(item)
                found = walk(item)
                if found is not None:
                    return found
        elif isinstance(value, list):
            for item in value:
                found = walk(item)
                if found is not None:
                    return found
        return None

    return walk(result)


def main():
    event = event_data()
    event_name = effective_event_name()
    repo = os.environ["GITHUB_REPOSITORY"]
    token = os.environ.get("GITHUB_TOKEN", "")
    dispatch_context = None
    if event_name == "workflow_dispatch":
        dispatch_context = contract_dispatch_context(
            event, os.environ.get("GITHUB_ACTOR", "")
        )
        if not dispatch_context or not is_authorized_workflow_continuation(
            event, repo, token, os.environ.get("GITHUB_ACTOR", "")
        ):
            print("TRIGGER=IGNORED")
            return
        number = dispatch_context["issue_number"]
        root_issue_number = dispatch_context["root_issue_number"]
        root_run_id = str(dispatch_context["root_run_id"])
        auto_continue = True
        trigger = "dispatch-" + str(dispatch_context["parent_run_id"]) + "-" + str(number)
        issue = {}
    else:
        if not is_authorized_trigger(event, event_name, repo):
            print("TRIGGER=IGNORED")
            return
        issue = event.get("issue") or {}
        number = issue.get("number")
        if not number:
            raise ValueError("Не найден номер Issue.")
        root_issue_number = int(number) if int(number) in CONTRACT_BATCH_NEXT else 0
        root_run_id = os.environ.get("GITHUB_RUN_ID", "") if root_issue_number else ""
        auto_continue = bool(root_issue_number)
        trigger = str((event.get("comment") or {}).get("id")
                      or str(issue.get("id") or number) + "-" + str(issue.get("updated_at", "")))
    if not token:
        raise ValueError("Не задан GITHUB_TOKEN.")
    issue_data = gh(repo, f"issues/{number}", token)
    issue_body = issue_data.get("body") or ""
    ref = target_ref(issue_body)
    source_repo = target_repository(issue_body)
    mode = requested_mode(issue_body)
    files_wanted = contract_scope_paths(mode, issue_body)
    source_commit = target_commit(issue_body)
    system_prompt = (
        CONTRACT_SYSTEM if mode == "contract_review"
        else SEMANTIC_CASE_SYSTEM if mode == "semantic_case_review"
        else LOCATOR_REVIEW_SYSTEM if mode == "locator_semantic_review"
        else IMPLEMENTATION_REVIEW_SYSTEM if mode == "implementation_review"
        else SYSTEM
    )
    if mode != "contract_review":
        auto_continue = False
    marker = f"<!-- nagaplas-gigachat-run:{trigger} -->"
    old_comments = gh(repo, f"issues/{number}/comments?per_page=100", token)
    if isinstance(old_comments, list) and any(marker in (x.get("body") or "") for x in old_comments):
        print("DUPLICATE_EVENT=SKIPPED")
        return
    comment(repo, number, token,
            marker + "\n**GigaChat:** команда принята. Выполняю READ-ONLY анализ ветки " + ref + ".")
    sha, files, missing, excluded = read_files(source_repo, ref, files_wanted, source_commit)
    if not files:
        raise ValueError("Не найдено доступных текстовых файлов. Проверь ветку и раздел «Файлы для анализа».")
    auth_key = os.environ.get("GIGACHAT_AUTH_KEY", "")
    if not auth_key:
        raise ValueError("Не задан Secret GIGACHAT_AUTH_KEY.")
    tls = ssl.create_default_context(cafile=os.environ["GIGACHAT_CA_BUNDLE"])
    auth = Request(
        "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
        data=urlencode({"scope": os.environ.get("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")}).encode("ascii"),
        headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json",
                 "RqUID": str(uuid.uuid4()), "Authorization": f"Basic {auth_key}",
                 "User-Agent": "NAGAPLAS-GigaChat-Bridge/1.1"},
        method="POST",
    )
    with urlopen(auth, timeout=30, context=tls) as response:
        access = json.load(response).get("access_token")
    if not access:
        raise ValueError("OAuth не вернул Access Token.")
    models = request_json(f"{GIGA}/v1/models", headers={"Authorization": f"Bearer {access}"}, context=tls)
    ids = [x.get("id") for x in models.get("data", []) if isinstance(x, dict) and x.get("id")]
    preferred = os.environ.get("GIGACHAT_MODEL", "")
    if preferred and preferred not in ids:
        raise ValueError("GIGACHAT_MODEL отсутствует в каталоге доступных моделей.")
    model = preferred or ("GigaChat" if "GigaChat" in ids else (ids[0] if ids else ""))
    if not model:
        raise ValueError("Каталог GigaChat не содержит моделей.")
    context = "\n\n".join("===== FILE: " + p + " =====\n" + t for p, t in files)
    file_manifest = format_local_file_manifest(files)
    if mode == "contract_review":
        task_instruction = (
            "Проведи аудит нормативного контракта как частичной партии. Оцени внутреннюю полноту, непротиворечивость, математику, "
            "предпосылки и доказательства самого текста. Не требуй код для аудита контракта. Не делай вывод о реализации, если код не передан."
        )
    elif mode == "semantic_case_review":
        task_instruction = (
            "Проведи read-only semantic review ровно одного source-only NCVES case. Используй специальную схему SEMANTIC_CASE_SYSTEM, оцени каждый atom отдельно, "
            "не применяй ADR-006-specific clause-register правила и не переносись на другие cases."
        )
    elif mode == "locator_semantic_review":
        task_instruction = (
            "Проведи read-only независимую проверку ровно одного NCVES locator/control case по специальной схеме LOCATOR_REVIEW_SYSTEM. "
            "Обязательно выведи все семь обязательных verdict fields ровно по одному разу, не подменяй LOCATOR_SEMANTIC_VERDICT общим выводом. "
            "Сопоставь frozen scenario, source locator, candidate roadmap, owner decision, implementation, current CI and crosswalk provenance. "
            "Если candidate coverage is partial, do not report locator as SUPPORTED merely because code tests pass. "
            "Ограничь полный отчёт 1,200 словами; SOURCE COVERAGE — одна короткая строка на файл; каждый другой раздел — не более трёх кратких пунктов; не копируй исходный код."
        )
    else:
        task_instruction = (
            "Проведи анализ текущей реализации относительно задания Issue. Сначала создай раздел SOURCE COVERAGE и отдельную строку для КАЖДОГО переданного файла: "
            "полный/путь/файла.ext:line-line — что именно проверено и результат (NO FINDINGS либо краткий Finding). "
            "Используй только точный формат path:line-line; не разрывай путь и диапазон на отдельные поля. "
            "Каждый диапазон должен быть не длиннее 40 локальных строк; не используй диапазон всего файла. "
            "Для каждой функции или группы функций приводи отдельные точные диапазоны не более 40 строк. "
            "Для каждого дефекта укажи ожидаемое и фактическое поведение, влияние, воспроизводимый сценарий и минимальную корректировку. "
            "Если дефектов нет, напиши точную отдельную строку NO FINDINGS после полного SOURCE COVERAGE всех файлов. "
            "Для expected_observation соблюдай subset-семантику: ожидаемые поля обязательны, дополнительные фактические поля допустимы. "
            "Если файлы не содержат реализации, укажи, что аудит реализации невозможен."
        )
    user_text = (
        f"GitHub Issue #{number}: {issue_data.get('title', '')}\n\n"
        f"MODE: {mode}\n"
        f"SOURCE_REPOSITORY: {source_repo}\n"
        "ЗАДАНИЕ ВЛАДЕЛЬЦА:\n"
        f"{issue_body}\n\nВЕТКА: {ref}\nCOMMIT: {sha}\n\n"
        f"ФАЙЛЫ, ФАКТИЧЕСКИ ПЕРЕДАННЫЕ МОДЕЛИ И ИХ ЛОКАЛЬНЫЕ ГРАНИЦЫ:\n{file_manifest}\n\n"
        "КРИТИЧНО: нумерация сбрасывается на 0001 в каждом файле. Никогда не суммируй строки соседних файлов. "
        "Цитируй только номера, напечатанные внутри соответствующего блока FILE, и только в пределах его LOCAL LINE MANIFEST.\n\n"
        f"СОДЕРЖИМОЕ ФАЙЛОВ С НУМЕРАЦИЕЙ СТРОК:\n{context}\n\n"
        f"{task_instruction} "
        "Перечисли подтверждённые факты, гипотезы, неизвестное, зависимости и недостающие источники. "
        "Не утверждай, что тесты запускались без доказательств."
    )
    prompt_tokens = count_tokens(access, model, system_prompt + "\n\n" + user_text, tls)
    if prompt_tokens is None:
        raise ValueError("GigaChat token-count API не вернул точное число токенов. Генерация отменена.")
    if prompt_tokens > MAX_PROMPT_TOKENS:
        raise ValueError(f"Контекст превышает лимит защиты {MAX_PROMPT_TOKENS} токенов: {prompt_tokens}. Уточни список файлов.")
    answer = request_json(
        f"{GIGA}/v1/chat/completions", "POST",
        {"model": model, "messages": [{"role": "system", "content": system_prompt},
                                      {"role": "user", "content": user_text}],
         "stream": False, "temperature": 0.1, "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS if mode in ("contract_review", "semantic_case_review", "locator_semantic_review") else MAX_IMPLEMENTATION_OUTPUT_TOKENS, "repetition_penalty": 1},
        {"Authorization": f"Bearer {access}"}, tls, timeout=180
    )
    choices = answer.get("choices") or []
    answer_text = (choices[0].get("message") or {}).get("content", "").strip() if choices else ""
    initial_finish_reason = choices[0].get("finish_reason") if choices else None
    if not answer_text:
        raise ValueError("GigaChat вернул пустой ответ.")
    usage_first = answer.get("usage") or {}
    if mode == "implementation_review":
        review_issues = implementation_review_quality_issues(answer_text, initial_finish_reason, files)
        if review_issues:
            write_contract_failure_diagnostics(
                number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                answer_text, initial_finish_reason, usage_first, review_issues,
                mode="implementation_review"
            )
            raise ValueError("IMPLEMENTATION_REVIEW_QUALITY_GATE: " + "; ".join(review_issues))
    if mode == "locator_semantic_review":
        review_issues = locator_review_quality_issues(answer_text, initial_finish_reason, files, issue_body)
        if review_issues and initial_finish_reason == "stop":
            repair_user_text = locator_review_repair_prompt(answer_text, review_issues, user_text)
            repair_prompt_tokens = count_tokens(access, model, system_prompt + "\n\n" + repair_user_text, tls)
            if repair_prompt_tokens is not None and repair_prompt_tokens <= MAX_PROMPT_TOKENS:
                repair_answer_data = request_json(
                    f"{GIGA}/v1/chat/completions", "POST",
                    {"model": model, "messages": [{"role": "system", "content": system_prompt},
                                                  {"role": "user", "content": repair_user_text}],
                     "stream": False, "temperature": 0.1, "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS, "repetition_penalty": 1},
                    {"Authorization": f"Bearer {access}"}, tls, timeout=180
                )
                repair_choices = repair_answer_data.get("choices") or []
                repair_answer = (repair_choices[0].get("message") or {}).get("content", "").strip() if repair_choices else ""
                repair_finish_reason = repair_choices[0].get("finish_reason") if repair_choices else None
                repair_usage = repair_answer_data.get("usage") or {}
                repair_issues = locator_review_quality_issues(repair_answer, repair_finish_reason, files, issue_body)
                if repair_answer and not repair_issues:
                    answer_text = repair_answer
                    initial_finish_reason = repair_finish_reason
                    usage_first = {"initial": usage_first, "repair": repair_usage}
                    review_issues = []
                else:
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first,
                        review_issues + ["LOCATOR_REVIEW_REPAIR_FAILED"] + repair_issues,
                        repair_answer, repair_finish_reason, repair_usage,
                        {"strategy":"one_shot_locator_report_repair","repair_prompt_tokens":repair_prompt_tokens,
                         "initial_validation_issues":review_issues,"repair_validation_issues":repair_issues}
                    )
                    raise ValueError("LOCATOR_REVIEW_QUALITY_GATE: repair failed: " + "; ".join(review_issues + repair_issues))
            else:
                review_issues.append("LOCATOR_REVIEW_REPAIR_PROMPT_EXCEEDS_LIMIT")
        if review_issues:
            write_contract_failure_diagnostics(
                number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                answer_text, initial_finish_reason, usage_first, review_issues,
                mode="locator_semantic_review"
            )
            raise ValueError("LOCATOR_REVIEW_QUALITY_GATE: " + "; ".join(review_issues))
    finding_id_normalizations = []
    scope_coverage_normalized = False
    if mode == "contract_review":
        answer_text, finding_id_normalizations = contract_normalize_duplicate_finding_ids(answer_text)
        answer_text, scope_coverage_normalized = contract_normalize_scope_coverage(answer_text, files)
        answer_text, clause_register_normalized = contract_apply_clause_register(answer_text, files)
    if mode in ("contract_review", "semantic_case_review") and initial_finish_reason != "stop":
        incomplete_issue = ["Первичная генерация не завершена (finish_reason=" + str(initial_finish_reason or "UNKNOWN") + ")."]
        write_contract_failure_diagnostics(
            number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
            answer_text, initial_finish_reason, usage_first, incomplete_issue,
            mode=mode
        )
        gate = "SEMANTIC_CASE_REVIEW" if mode == "semantic_case_review" else "CONTRACT_REVIEW"
        raise ValueError(gate + "_QUALITY_GATE: первичная генерация не завершена.")
    if mode == "semantic_case_review":
        answer_text = normalize_semantic_case_report(answer_text, files)
        review_issues = semantic_case_output_issues(answer_text, files, issue_body)
        if review_issues:
            write_contract_failure_diagnostics(
                number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                answer_text, initial_finish_reason, usage_first, review_issues,
                mode="semantic_case_review"
            )
            raise ValueError("SEMANTIC_CASE_REVIEW_QUALITY_GATE: " + "; ".join(review_issues))
    if mode == "contract_review":
        output_issues = contract_output_issues(answer_text, files)
        if output_issues:
            repair_finding_ids, repair_missing_parts = contract_repair_targets(output_issues)
            repair_metadata = {
                "strategy": "append_only_evidence_addenda",
                "finding_id_normalizations": finding_id_normalizations,
                "scope_coverage_normalized": scope_coverage_normalized,
                "clause_register_normalized": clause_register_normalized,
                "requested_finding_ids": repair_finding_ids,
                "requested_missing_parts": repair_missing_parts,
                "initial_validation_issues": output_issues
            }
            repair_answer = ""
            repair_finish_reason = None
            repair_usage = {}
            repair_tokens = 0
            coverage_tokens = 0
            coverage_answer = ""
            coverage_finish_reason = None
            coverage_usage = {}
            repair_metadata["finding_batches"] = []
            repair_metadata["source_coverage_followup"] = []

            finding_entries = []
            for finding_batch in contract_repair_batches(repair_finding_ids, 1):
                try:
                    repair_user_text = contract_evidence_repair_prompt(
                        finding_batch, [], files, answer_text
                    )
                except ValueError as exc:
                    repair_metadata["failed_finding_batch"] = {
                        "requested_ids": finding_batch,
                        "reason": str(exc)
                    }
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first,
                        ["Finding evidence prompt construction failed: " + str(exc)],
                        repair_answer, repair_finish_reason, repair_usage, repair_metadata
                    )
                    raise ValueError(
                        "CONTRACT_REVIEW_QUALITY_GATE: невозможно построить пакет Finding evidence."
                    ) from exc
                batch_tokens = count_tokens(
                    access, model, system_prompt + "\n\n" + repair_user_text, tls
                )
                if batch_tokens is None or batch_tokens > MAX_PROMPT_TOKENS:
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first, output_issues,
                        repair_answer, repair_finish_reason, repair_usage, repair_metadata
                    )
                    raise ValueError(
                        "CONTRACT_REVIEW_QUALITY_GATE: пакет evidence repair превышает безопасный лимит токенов."
                    )
                repair_tokens += batch_tokens
                batch_response = request_json(
                    f"{GIGA}/v1/chat/completions", "POST",
                    {"model": model,
                     "messages": [{"role": "system", "content": system_prompt},
                                  {"role": "user", "content": repair_user_text}],
                     "stream": False, "temperature": 0.1,
                     "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS, "repetition_penalty": 1},
                    {"Authorization": f"Bearer {access}"}, tls, timeout=180
                )
                batch_choices = batch_response.get("choices") or []
                batch_answer = (
                    (batch_choices[0].get("message") or {}).get("content", "").strip()
                    if batch_choices else ""
                )
                batch_finish_reason = (
                    batch_choices[0].get("finish_reason") if batch_choices else None
                )
                batch_usage = batch_response.get("usage") or {}
                repair_usage = {
                    key: (repair_usage.get(key, 0) if isinstance(repair_usage.get(key, 0), int) else 0)
                         + (batch_usage.get(key, 0) if isinstance(batch_usage.get(key, 0), int) else 0)
                    for key in ("prompt_tokens", "completion_tokens", "total_tokens")
                }
                if not batch_answer or batch_finish_reason != "stop":
                    repair_metadata["failed_finding_batch"] = {
                        "requested_ids": finding_batch,
                        "finish_reason": batch_finish_reason
                    }
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first,
                        ["Finding evidence batch is empty or incomplete."],
                        batch_answer, batch_finish_reason, repair_usage, repair_metadata
                    )
                    raise ValueError(
                        "CONTRACT_REVIEW_QUALITY_GATE: пакет Finding evidence пустой или не завершён."
                    )
                try:
                    batch_entries = contract_extract_addendum_entries(
                        batch_answer, "## FINDING EVIDENCE ADDENDUM", finding_batch
                    )
                    batch_entries = contract_normalize_finding_addendum_entries(batch_entries, files, answer_text)
                    batch_validation_issues = contract_finding_addendum_validation_issues(
                        answer_text, batch_entries, finding_batch, files
                    )
                except ValueError as exc:
                    batch_entries = []
                    batch_validation_issues = [
                        "Finding evidence batch structure is invalid: " + str(exc)
                    ]

                first_validation_issues = list(batch_validation_issues)
                retry_answer = None
                retry_finish_reason = None
                retry_usage = {}
                retry_used = False
                if batch_validation_issues:
                    retry_user_text = contract_finding_evidence_retry_prompt(
                        repair_user_text, batch_answer, finding_batch, batch_validation_issues, files
                    )
                    retry_tokens = count_tokens(
                        access, model, system_prompt + "\n\n" + retry_user_text, tls
                    )
                    if retry_tokens is None or retry_tokens > MAX_PROMPT_TOKENS:
                        batch_validation_issues = [
                            "Finding evidence retry exceeded the safe prompt token limit."
                        ]
                    else:
                        retry_used = True
                        repair_tokens += retry_tokens
                        retry_response = request_json(
                            f"{GIGA}/v1/chat/completions", "POST",
                            {"model": model,
                             "messages": [{"role": "system", "content": system_prompt},
                                          {"role": "user", "content": retry_user_text}],
                             "stream": False, "temperature": 0.1,
                             "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS, "repetition_penalty": 1},
                            {"Authorization": f"Bearer {access}"}, tls, timeout=180
                        )
                        retry_choices = retry_response.get("choices") or []
                        retry_answer = (
                            (retry_choices[0].get("message") or {}).get("content", "").strip()
                            if retry_choices else ""
                        )
                        retry_finish_reason = (
                            retry_choices[0].get("finish_reason") if retry_choices else None
                        )
                        retry_usage = retry_response.get("usage") or {}
                        repair_usage = {
                            key: (repair_usage.get(key, 0) if isinstance(repair_usage.get(key, 0), int) else 0)
                                 + (retry_usage.get(key, 0) if isinstance(retry_usage.get(key, 0), int) else 0)
                            for key in ("prompt_tokens", "completion_tokens", "total_tokens")
                        }
                        if not retry_answer or retry_finish_reason != "stop":
                            batch_validation_issues = [
                                "Finding evidence retry response is empty or incomplete."
                            ]
                        else:
                            try:
                                retry_entries = contract_extract_addendum_entries(
                                    retry_answer, "## FINDING EVIDENCE ADDENDUM", finding_batch
                                )
                                retry_entries = contract_normalize_finding_addendum_entries(retry_entries, files, answer_text)
                                retry_issues = contract_finding_addendum_validation_issues(
                                    answer_text, retry_entries, finding_batch, files
                                )
                            except ValueError as exc:
                                retry_entries = []
                                retry_issues = [
                                    "Finding evidence retry structure is invalid: " + str(exc)
                                ]
                            if retry_issues:
                                batch_validation_issues = retry_issues
                            else:
                                batch_entries = retry_entries
                                batch_validation_issues = []

                if batch_validation_issues:
                    repair_metadata["failed_finding_batch"] = {
                        "requested_ids": finding_batch,
                        "first_finish_reason": batch_finish_reason,
                        "first_answer": batch_answer,
                        "first_validation_issues": first_validation_issues,
                        "retry_used": retry_used,
                        "retry_finish_reason": retry_finish_reason or "NOT_ATTEMPTED",
                        "retry_answer": retry_answer,
                        "validation_issues": batch_validation_issues
                    }
                    diagnostic_repair = "\n\n".join(
                        value for value in (batch_answer, retry_answer) if value
                    )
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first,
                        ["Finding evidence batch failed strict validation: " + "; ".join(batch_validation_issues)],
                        diagnostic_repair, retry_finish_reason or batch_finish_reason,
                        repair_usage, repair_metadata
                    )
                    raise ValueError(
                        "CONTRACT_REVIEW_QUALITY_GATE: пакет Finding evidence не прошёл проверку после одной повторной попытки."
                    )
                finding_entries.extend(batch_entries)
                unsupported_ids = [
                    entry.splitlines()[0].replace("### ", "", 1).strip()
                    for entry in batch_entries
                    if re.search(r"(?im)^UNSUPPORTED\s*:", entry)
                ]
                repair_metadata["finding_batches"].append({
                    "requested_ids": finding_batch,
                    "finish_reason": batch_finish_reason,
                    "usage": batch_usage,
                    "retry_used": retry_used,
                    "retry_finish_reason": retry_finish_reason or "NOT_USED",
                    "retry_usage": retry_usage,
                    "status": "REVIEWED_WITH_UNSUPPORTED" if unsupported_ids else ("RETRY_PASSED" if retry_used else "PASSED"),
                    "unsupported_ids": unsupported_ids
                })

            if finding_entries:
                finding_addendum = (
                    "## FINDING EVIDENCE ADDENDUM\n\n" + "\n\n".join(finding_entries)
                )
                answer_text = answer_text + "\n\n" + finding_addendum
                repair_answer = finding_addendum
                repair_finish_reason = "stop"

            # Source coverage must be selected by the model from the ranges it actually reviewed.
            _, remaining_parts = contract_repair_targets(
                contract_output_issues(answer_text, files)
            )
            coverage_entries = []
            coverage_metadata = []
            coverage_raw_answers = []
            for part in remaining_parts:
                coverage_user_text = contract_evidence_repair_prompt([], [part], files, answer_text)
                coverage_prompt_tokens = count_tokens(
                    access, model, system_prompt + "\n\n" + coverage_user_text, tls
                )
                if coverage_prompt_tokens is None or coverage_prompt_tokens > MAX_PROMPT_TOKENS:
                    coverage_issue = ["Source coverage prompt exceeded the safe token limit for " + part]
                    repair_metadata["source_coverage_followup"] = coverage_metadata + [{
                        "requested_part": part, "status": "REJECTED", "validation_issues": coverage_issue
                    }]
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first, coverage_issue,
                        repair_answer, repair_finish_reason, repair_usage, repair_metadata
                    )
                    raise ValueError("CONTRACT_REVIEW_QUALITY_GATE: source coverage prompt exceeds safe token limit.")
                coverage_tokens += coverage_prompt_tokens
                coverage_response = request_json(
                    f"{GIGA}/v1/chat/completions", "POST",
                    {"model": model,
                     "messages": [{"role": "system", "content": system_prompt},
                                  {"role": "user", "content": coverage_user_text}],
                     "stream": False, "temperature": 0.1,
                     "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS, "repetition_penalty": 1},
                    {"Authorization": f"Bearer {access}"}, tls, timeout=180
                )
                coverage_choices = coverage_response.get("choices") or []
                part_answer = (
                    (coverage_choices[0].get("message") or {}).get("content", "").strip()
                    if coverage_choices else ""
                )
                part_finish_reason = coverage_choices[0].get("finish_reason") if coverage_choices else None
                part_usage = coverage_response.get("usage") or {}
                coverage_usage = {
                    key: (coverage_usage.get(key, 0) if isinstance(coverage_usage.get(key, 0), int) else 0)
                         + (part_usage.get(key, 0) if isinstance(part_usage.get(key, 0), int) else 0)
                    for key in ("prompt_tokens", "completion_tokens", "total_tokens")
                }
                coverage_raw_answers.append(part_answer)
                part_entries = []
                validation_issues = []
                if not part_answer or part_finish_reason != "stop":
                    validation_issues = ["Source coverage response for " + part + " is empty or incomplete."]
                else:
                    try:
                        part_entries = contract_extract_addendum_entries(
                            part_answer, "## SOURCE COVERAGE ADDENDUM", [part], allow_preamble=True
                            )
                        part_entries = contract_normalize_source_coverage_entries(part_entries, files)
                    except ValueError as exc:
                        validation_issues = [str(exc)]
                        # GigaChat may emit several valid local candidate citations without
                        # the canonical PART heading. Salvage only when every candidate is
                        # within this exact PART and at least one yields a substantive quote.
                        try:
                            part_entries = contract_normalize_source_coverage_response(
                                part_answer, part, files
                            )
                            validation_issues = []
                        except ValueError as fallback_exc:
                            validation_issues.append(
                                "Source coverage candidate normalization failed: " + str(fallback_exc)
                            )

                retry_used = False
                retry_answer = ""
                retry_finish_reason = None
                retry_usage = {}
                if validation_issues:
                    retry_used = True
                    retry_user_text = contract_source_coverage_retry_prompt(
                        coverage_user_text, part_answer, part, validation_issues, files
                    )
                    retry_prompt_tokens = count_tokens(
                        access, model, system_prompt + "\n\n" + retry_user_text, tls
                    )
                    if retry_prompt_tokens is None or retry_prompt_tokens > MAX_PROMPT_TOKENS:
                        validation_issues = [
                            "Source coverage retry exceeded the safe prompt token limit for " + part
                        ]
                    else:
                        coverage_tokens += retry_prompt_tokens
                        retry_response = request_json(
                            f"{GIGA}/v1/chat/completions", "POST",
                            {"model": model,
                             "messages": [{"role": "system", "content": system_prompt},
                                          {"role": "user", "content": retry_user_text}],
                             "stream": False, "temperature": 0.1,
                             "max_tokens": MAX_CONTRACT_OUTPUT_TOKENS, "repetition_penalty": 1},
                            {"Authorization": f"Bearer {access}"}, tls, timeout=180
                        )
                        retry_choices = retry_response.get("choices") or []
                        retry_answer = (
                            (retry_choices[0].get("message") or {}).get("content", "").strip()
                            if retry_choices else ""
                        )
                        retry_finish_reason = retry_choices[0].get("finish_reason") if retry_choices else None
                        retry_usage = retry_response.get("usage") or {}
                        coverage_usage = {
                            key: (coverage_usage.get(key, 0) if isinstance(coverage_usage.get(key, 0), int) else 0)
                                 + (retry_usage.get(key, 0) if isinstance(retry_usage.get(key, 0), int) else 0)
                            for key in ("prompt_tokens", "completion_tokens", "total_tokens")
                        }
                        coverage_raw_answers.append(retry_answer)
                        if not retry_answer or retry_finish_reason != "stop":
                            validation_issues = ["Source coverage retry for " + part + " is empty or incomplete."]
                        else:
                            try:
                                retry_entries = contract_extract_addendum_entries(
                                    retry_answer, "## SOURCE COVERAGE ADDENDUM", [part], allow_preamble=True
                                )
                                retry_entries = contract_normalize_source_coverage_entries(retry_entries, files)
                            except ValueError as structured_exc:
                                # Match the first-pass behavior: some model responses put the
                                # selected local range in the PART heading itself, e.g.
                                # "### PART-001.md:0012-0047". Parse that candidate only
                                # through the strict local-file normalizer; it validates every
                                # citation, rejects foreign/global ranges and reconstructs the
                                # exact quote from the transmitted source.
                                try:
                                    retry_entries = contract_normalize_source_coverage_response(
                                        retry_answer, part, files
                                    )
                                except ValueError as fallback_exc:
                                    validation_issues = [
                                        str(structured_exc),
                                        "Source coverage retry candidate normalization failed: " + str(fallback_exc)
                                    ]
                                else:
                                    validation_issues = []
                            else:
                                validation_issues = []
                            if not validation_issues:
                                part_entries = retry_entries

                if validation_issues:
                    repair_metadata["source_coverage_followup"] = coverage_metadata + [{
                        "requested_part": part,
                        "first_finish_reason": part_finish_reason or "UNKNOWN",
                        "first_answer": part_answer,
                        "retry_used": retry_used,
                        "retry_finish_reason": retry_finish_reason or "NOT_ATTEMPTED",
                        "retry_answer": retry_answer,
                        "validation_issues": validation_issues,
                        "status": "REJECTED"
                    }]
                    coverage_diagnostic = "\n\n".join(x for x in coverage_raw_answers if x)
                    write_contract_failure_diagnostics(
                        number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                        answer_text, initial_finish_reason, usage_first,
                        ["Source coverage failed strict validation for " + part + ": " + "; ".join(validation_issues)],
                        "\n\n".join(x for x in (repair_answer, coverage_diagnostic) if x),
                        retry_finish_reason or part_finish_reason, repair_usage, repair_metadata
                    )
                    raise ValueError(
                        "CONTRACT_REVIEW_QUALITY_GATE: source coverage не подтверждено для " + part + "."
                    )
                coverage_entries.extend(part_entries)
                coverage_metadata.append({
                    "requested_part": part,
                    "finish_reason": part_finish_reason,
                    "usage": part_usage,
                    "retry_used": retry_used,
                    "retry_finish_reason": retry_finish_reason or "NOT_USED",
                    "retry_usage": retry_usage,
                    "status": "RETRY_PASSED" if retry_used else "PASSED",
                    "citation": part_entries[0].splitlines()[1]
                })

            coverage_addendum = contract_format_source_coverage_addendum(coverage_entries)
            if coverage_addendum:
                answer_text = answer_text + "\n\n" + coverage_addendum
                coverage_answer = "\n\n".join(coverage_raw_answers)
                repair_answer = (
                    repair_answer + "\n\n" + coverage_answer + "\n\n" + coverage_addendum
                    if repair_answer else coverage_answer + "\n\n" + coverage_addendum
                )
                coverage_finish_reason = "stop"
                repair_finish_reason = repair_finish_reason or coverage_finish_reason
                repair_metadata["source_coverage_followup"] = coverage_metadata

            repair_metadata["coverage_usage"] = coverage_usage
            remaining_issues = contract_output_issues(answer_text, files)
            if remaining_issues:
                write_contract_failure_diagnostics(
                    number, token, marker, source_repo, sha, ref, model, files, prompt_tokens,
                    answer_text, initial_finish_reason, usage_first, remaining_issues,
                    repair_answer, repair_finish_reason, repair_usage, repair_metadata
                )
                raise ValueError("CONTRACT_REVIEW_QUALITY_GATE: " + "; ".join(remaining_issues))
            usage = {
                key: (usage_first.get(key, 0) if isinstance(usage_first.get(key, 0), int) else 0)
                     + (repair_usage.get(key, 0) if isinstance(repair_usage.get(key, 0), int) else 0)
                     + (coverage_usage.get(key, 0) if isinstance(coverage_usage.get(key, 0), int) else 0)
                for key in ("prompt_tokens", "completion_tokens", "total_tokens")
            }
            prompt_tokens += repair_tokens + coverage_tokens
        else:
            usage = usage_first
    else:
        usage = usage_first
    missing_list = "\n".join("- " + p for p in missing) or "- Нет"
    excluded_list = "\n".join("- " + p for p in excluded) or "- Нет"
    review_status = (
        "**Статус:** READ_ONLY_REVIEW_GENERATED; **Runtime tests:** NOT EXECUTED; **Per-case oracle verdicts:** NOT ISSUED by this runner.\n\n"
        if mode == "implementation_review"
        else "**Статус:** SEMANTIC_CASE_REVIEW_GENERATED; **Normative/owner acceptance:** NOT ISSUED.\n\n"
        if mode == "semantic_case_review"
        else "**Статус:** CONTRACT_REVIEW_GENERATED; **Normative acceptance:** NOT ISSUED.\n\n"
    )
    report = (
        marker + "\n## GigaChat: результат инженерного анализа\n\n"
        f"**Режим:** {mode}  \n{review_status}**Исходный репозиторий:** {source_repo}  \n**Ветка:** {ref}  \n**Commit:** {sha}  \n"
        f"**Файлов передано:** {len(files)}  \n**Входные токены:** {prompt_tokens} (API /tokens/count)  \n"
        f"**Фактический usage:** prompt {usage.get('prompt_tokens', 'UNKNOWN')}, "
        f"completion {usage.get('completion_tokens', 'UNKNOWN')}, total {usage.get('total_tokens', 'UNKNOWN')}\n\n"
        f"### Анализ\n\n{answer_text}\n\n### Переданные файлы\n{file_manifest}\n\n"
        f"### Запрошенные, но не найденные файлы\n{missing_list}\n\n### Исключённые файлы\n{excluded_list}\n\n"
        "_READ-ONLY: репозиторий не изменялся. Выводы относятся только к указанному commit и перечисленным файлам._"
    )
    if len(report) > 60000:
        report = report[:59000] + "\n\n[Ответ сокращён до лимита комментария GitHub.]"
    if auto_continue:
        run_id = os.environ.get("GITHUB_RUN_ID", "")
        if not run_id or not root_run_id:
            raise ValueError("CONTRACT_CONTINUATION_CONTEXT_MISSING: run/root run ID unavailable.")
        stage_marker = (
            "<!-- nagaplas-contract-stage-success:" + str(number) + ":"
            + str(root_run_id) + ":" + str(run_id) + " -->"
        )
        report_marker = (
            "<!-- nagaplas-contract-batch-report:" + str(number) + ":"
            + str(root_run_id) + ":" + str(run_id) + ":" + sha + " -->"
        )
        report += "\n\n" + stage_marker + "\n" + report_marker
    comment(repo, number, token, report)
    if auto_continue:
        next_issue = contract_batch_next_issue(number)
        if next_issue is not None:
            dispatch_contract_workflow(
                repo, token, next_issue, root_issue_number, root_run_id, run_id, number
            )
            print(
                "CONTRACT_CONTINUATION=DISPATCHED; "
                + f"completed_issue={number}; next_issue={next_issue}; root_run={root_run_id}"
            )
        else:
            raise ValueError("CONTRACT_CONTINUATION_SEQUENCE_INVALID: batch stage has no configured successor.")
    print(f"GIGACHAT=REVIEW_GENERATED; issue={number}; mode={mode}; model={model}; source_sha={sha}; files={len(files)}")
    print("RUNTIME_TESTS=NOT_EXECUTED; PER_CASE_ORACLE_VERDICTS=NOT_ISSUED")
    print("TOKEN_USAGE=" + json.dumps(usage, ensure_ascii=False, sort_keys=True))


def error_name(exc):
    if isinstance(exc, HTTPError):
        return "HTTP " + str(exc.code)
    if isinstance(exc, URLError):
        return "network/TLS " + type(exc.reason).__name__
    return type(exc).__name__


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--check-trigger"]:
            event = event_data()
            event_name = effective_event_name()
            repository = os.environ.get("GITHUB_REPOSITORY", "")
            if event_name == "workflow_dispatch":
                token = os.environ.get("GITHUB_TOKEN", "")
                triggered = bool(token) and is_authorized_workflow_continuation(
                    event, repository, token, os.environ.get("GITHUB_ACTOR", "")
                )
            else:
                triggered = is_authorized_trigger(event, event_name, repository)
            write_trigger_output(triggered)
        else:
            main()
    except Exception as exc:
        print("GIGACHAT=FAIL; error=" + error_name(exc))
        try:
            event = event_data()
            number = (event.get("issue") or {}).get("number")
            repo = os.environ.get("GITHUB_REPOSITORY", "")
            token = os.environ.get("GITHUB_TOKEN", "")
            if number and repo and token:
                comment(repo, number, token,
                        "**GigaChat Bridge: ошибка выполнения.**\n\nТип ошибки: "
                        + error_name(exc) + ". Секреты и тела ответов API не публикуются.")
        except Exception:
            pass
        raise
