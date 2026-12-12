#!/usr/bin/env python3
"""Evidence-bounded final synthesis of the five ADR-006 GigaChat batch reports."""
import json
import os
import re
import ssl
import sys
import uuid
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import gigachat_issue_runner as runner

BATCH_PARTS = {
    3: tuple(f"PART-{i:03d}.md" for i in range(1, 5)),
    5: tuple(f"PART-{i:03d}.md" for i in range(5, 9)),
    6: tuple(f"PART-{i:03d}.md" for i in range(9, 13)),
    7: tuple(f"PART-{i:03d}.md" for i in range(13, 17)),
    8: tuple(f"PART-{i:03d}.md" for i in range(17, 20)),
}
REPORT_MARKER = re.compile(
    r"<!-- nagaplas-contract-batch-report:(\d+):(\d+):(\d+):([0-9a-f]{40}) -->"
)
REQUIRED_HEADINGS = (
    "COMPLETE CLAUSE REGISTER",
    "CONSOLIDATED FINDINGS REGISTER",
    "ADR-006 CANDIDATE CONTRACT REV 2.1",
    "MATHEMATICAL PROOF DOSSIER",
    "NUMERICAL ASSURANCE CONTRACT",
    "FINITE ACCEPTANCE TEST REGISTER",
    "OWNER DECISION REGISTER",
    "COMPLETION / READINESS GATE REPORT",
)
SYSTEM = (
    "Ты выполняешь финальный межчастевой синтез пяти ограниченных аудитов ADR-006. "
    "Ты НЕ являешься независимым внешним аудитором: это синтез GigaChat по отчётам GigaChat. "
    "Не считай прохождение Quality Gate доказательством истинности всех выводов. "
    "Сопоставь все пять отчётов, устрани дубли Findings, выяви противоречия и зависимости, "
    "сохрани стабильные ID и не придумывай отсутствующие требования, решения владельца, доказательства или тестовые результаты. "
    "Используй только точные PART-NNN.md:строка-строка ссылки, которые буквально встречаются в пяти переданных отчётах. "
    "Не создавай новые диапазоны строк. Если доказательство или межчастевой контекст отсутствует, укажи UNKNOWN/UNDERSPECIFIED. "
    "Обязательно включи все R-07…R-29 по отдельности и все PART-001.md…PART-019.md в матрицу покрытия. "
    "Сформируй восемь deliverables с точными заголовками, перечисленными в задании. "
    "В математике отделяй PROVEN от VERIFIED, REPORTED, INFERRED, HYPOTHESIS, UNDERSPECIFIED, UNKNOWN и CONTRADICTED. "
    "Все тесты, для которых нет прямых логов выполнения, помечай NOT EXECUTED. "
    "Не объявляй ADR-006 APPROVED и не открывай Implementation Gate. "
    "Candidate Contract должен быть цельным нормативным проектом с явными unresolved clauses и owner decisions, а не списком советов. "
    "Финальный статус может быть CANDIDATE CONTRACT COMPLETE / DESIGN REVIEW COMPLETE только если выполнены все десять критериев Issue #9; "
    "иначе используй INCOMPLETE / BLOCKED и перечисли точные причины. Отвечай по-русски, предметно."
)


def extract_batch_report(issue_number, comments, root_run_id):
    """Return one report tied to this exact root chain and its successful stage marker."""
    matches = []
    for item in comments if isinstance(comments, list) else []:
        body = item.get("body") or ""
        marker = REPORT_MARKER.search(body)
        if not marker:
            continue
        found_issue, found_root, run_id, source_sha = marker.groups()
        if int(found_issue) != issue_number or int(found_root) != int(root_run_id):
            continue
        stage_marker = (
            "<!-- nagaplas-contract-stage-success:"
            + str(issue_number) + ":" + str(root_run_id) + ":" + run_id + " -->"
        )
        expected_manifest = body.split("### Переданные файлы", 1)
        if len(expected_manifest) != 2:
            continue
        manifest = expected_manifest[1].split("### Запрошенные, но не найденные файлы", 1)[0]
        if (
            item.get("user", {}).get("login") != "github-actions[bot]"
            or "## GigaChat: результат инженерного анализа" not in body
            or "**Режим:** contract_review" not in body
            or stage_marker not in body
            or ("**Commit:** " + source_sha) not in body
            or any(part not in manifest for part in BATCH_PARTS[issue_number])
        ):
            continue
        matches.append({
            "issue": issue_number,
            "run_id": int(run_id),
            "source_sha": source_sha,
            "body": body,
            "comment_id": item.get("id"),
            "created_at": item.get("created_at"),
        })
    if len(matches) != 1:
        raise ValueError(
            "ADR006_SYNTHESIS_INPUT: для Issue #" + str(issue_number)
            + " ожидался ровно один успешный отчёт текущей root-цепочки; найдено "
            + str(len(matches)) + "."
        )
    return matches[0]


def validate_batch_reports(reports):
    if len(reports) != 5:
        raise ValueError("ADR006_SYNTHESIS_INPUT: требуется ровно пять batch reports.")
    expected_issues = (3, 5, 6, 7, 8)
    if tuple(item.get("issue") for item in reports) != expected_issues:
        raise ValueError("ADR006_SYNTHESIS_INPUT: порядок пяти batch reports нарушен.")
    source_shas = {item.get("source_sha") for item in reports}
    if len(source_shas) != 1 or not re.fullmatch(r"[0-9a-f]{40}", next(iter(source_shas), "")):
        raise ValueError("ADR006_SYNTHESIS_INPUT: отчёты относятся к разным или неизвестным source commits.")
    combined = "\n".join(item.get("body", "") for item in reports)
    for issue_number, parts in BATCH_PARTS.items():
        report = next(item for item in reports if item["issue"] == issue_number)
        if any(part not in report["body"] for part in parts):
            raise ValueError("ADR006_SYNTHESIS_INPUT: отчёт Issue #" + str(issue_number) + " не подтверждает полный список частей.")
    citations = set(re.findall(r"\bPART-\d{3}\.md:\d+[-–]\d+\b", combined))
    if not citations:
        raise ValueError("ADR006_SYNTHESIS_INPUT: batch reports не содержат проверяемых source citations.")
    return next(iter(source_shas)), citations


def synthesis_output_issues(answer, source_citations):
    answer = answer or ""
    issues = []
    heading_positions = []
    for heading in REQUIRED_HEADINGS:
        position = answer.casefold().find(heading.casefold())
        if position < 0:
            issues.append("Отсутствует обязательный deliverable: " + heading)
        heading_positions.append(position)
    present_positions = [position for position in heading_positions if position >= 0]
    if len(present_positions) == len(REQUIRED_HEADINGS) and present_positions != sorted(present_positions):
        issues.append("Восемь обязательных deliverables расположены не в нормативном порядке.")
    missing_requirements = [
        f"R-{number:02d}" for number in range(7, 30)
        if not re.search(r"\bR-" + f"{number:02d}" + r"\b", answer)
    ]
    if missing_requirements:
        issues.append("В синтезе пропущены требования: " + ", ".join(missing_requirements))
    missing_parts = [
        f"PART-{number:03d}.md" for number in range(1, 20)
        if f"PART-{number:03d}.md" not in answer
    ]
    if missing_parts:
        issues.append("В синтезе отсутствуют части в матрице покрытия: " + ", ".join(missing_parts))
    output_citations = set(re.findall(r"\bPART-\d{3}\.md:\d+[-–]\d+\b", answer))
    unsupported = sorted(output_citations - set(source_citations))
    if unsupported:
        issues.append("Синтез содержит ссылки, отсутствующие в пакетных отчётах: " + ", ".join(unsupported))
    if "NOT EXECUTED" not in answer:
        issues.append("Реестр тестов не содержит явной маркировки NOT EXECUTED.")
    if not re.search(r"Implementation Gate[\s\S]{0,180}NOT AUTHORIZED|NOT AUTHORIZED[\s\S]{0,180}Implementation Gate", answer, re.I):
        issues.append("Не подтверждён статус Implementation Gate: NOT AUTHORIZED.")
    if not re.search(r"CANDIDATE CONTRACT COMPLETE / DESIGN REVIEW COMPLETE|INCOMPLETE / BLOCKED", answer):
        issues.append("Не указан один из допустимых итоговых статусов синтеза.")
    if re.search(
        r"(?im)^\s*(?:(?:IMPLEMENTATION\s+GATE|STATUS|СТАТУС)\s*[:：—-]\s*)?IMPLEMENTATION\s+AUTHORIZED\s*$",
        answer,
    ):
        issues.append("Синтез недопустимо утверждает IMPLEMENTATION AUTHORIZED.")
    if runner.secret_findings(answer):
        issues.append("Финальный синтез не прошёл credential scan; публикация запрещена.")
    return issues


def collect_batch_reports(repository, token, root_run_id):
    reports = []
    for issue_number in (3, 5, 6, 7, 8):
        comments = runner.gh(
            repository, f"issues/{issue_number}/comments?per_page=100", token
        )
        reports.append(extract_batch_report(issue_number, comments, root_run_id))
    source_sha, citations = validate_batch_reports(reports)
    return reports, source_sha, citations


def oauth_access_token(auth_key, tls, scope):
    request = Request(
        "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
        data=urlencode({"scope": scope}).encode("ascii"),
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": "Basic " + auth_key,
            "User-Agent": "NAGAPLAS-GigaChat-Bridge/1.1",
        },
        method="POST",
    )
    with urlopen(request, timeout=30, context=tls) as response:
        access = json.load(response).get("access_token")
    if not access:
        raise ValueError("ADR006_SYNTHESIS_AUTH: OAuth не вернул Access Token.")
    return access


def write_diagnostics(payload):
    def safe_text(value):
        value = value or ""
        if runner.secret_findings(value):
            return "[REDACTED: output matched the credential scanner]"
        return value
    payload["initial_answer"] = safe_text(payload.get("initial_answer"))
    payload["retry_answer"] = safe_text(payload.get("retry_answer"))
    path = os.path.join(
        os.environ.get("RUNNER_TEMP", "."),
        "gigachat-contract-review-diagnostics.json",
    )
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print("DIAGNOSTIC_ARTIFACT=" + path)


def main():
    event = runner.event_data()
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    actor = os.environ.get("GITHUB_ACTOR", "")
    context = runner.contract_dispatch_context(event, actor)
    if (
        not token
        or not context
        or context["issue_number"] != 9
        or not runner.is_authorized_workflow_continuation(event, repository, token, actor)
    ):
        print("TRIGGER=IGNORED")
        return

    issue_data = runner.gh(repository, "issues/9", token)
    root_run_id = context["root_run_id"]
    run_id = int(os.environ.get("GITHUB_RUN_ID", "0"))
    if not run_id:
        raise ValueError("ADR006_SYNTHESIS_CONTEXT: GITHUB_RUN_ID отсутствует.")
    reports, source_sha, source_citations = collect_batch_reports(
        repository, token, root_run_id
    )
    auth_key = os.environ.get("GIGACHAT_AUTH_KEY", "")
    if not auth_key:
        raise ValueError("Не задан Secret GIGACHAT_AUTH_KEY.")
    ca_bundle = os.environ.get("GIGACHAT_CA_BUNDLE", "")
    if not ca_bundle:
        raise ValueError("Не задан GIGACHAT_CA_BUNDLE.")
    tls = ssl.create_default_context(cafile=ca_bundle)
    access = oauth_access_token(
        auth_key, tls, os.environ.get("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
    )
    models = runner.request_json(
        f"{runner.GIGA}/v1/models",
        headers={"Authorization": f"Bearer {access}"},
        context=tls,
    )
    model_ids = [
        item.get("id") for item in models.get("data", [])
        if isinstance(item, dict) and item.get("id")
    ]
    preferred = os.environ.get("GIGACHAT_MODEL", "")
    if preferred and preferred not in model_ids:
        raise ValueError("GIGACHAT_MODEL отсутствует в каталоге доступных моделей.")
    model = preferred or ("GigaChat" if "GigaChat" in model_ids else (model_ids[0] if model_ids else ""))
    if not model:
        raise ValueError("Каталог GigaChat не содержит моделей.")

    report_context = "\n\n".join(
        "===== ACCEPTED BATCH REPORT: ISSUE #" + str(item["issue"])
        + "; RUN " + str(item["run_id"]) + "; SOURCE SHA " + item["source_sha"]
        + " =====\n" + item["body"]
        for item in reports
    )
    user_text = (
        "GITHUB ISSUE #9 — MASTER MISSION AND REQUIRED ACCEPTANCE CRITERIA:\n"
        + (issue_data.get("body") or "")
        + "\n\nVERIFIED COMMON SOURCE COMMIT: " + source_sha
        + "\nOWNER-AUTHORIZED ROOT RUN: " + str(root_run_id)
        + "\n\nFIVE ACCEPTED BATCH REPORTS, IN SOURCE ORDER:\n"
        + report_context
        + "\n\nSYNTHESIS REQUIREMENTS:\n"
        + "1. Reconcile all five reports; do not concatenate them.\n"
        + "2. Use exactly these eight top-level deliverable headings:\n"
        + "\n".join("- " + heading for heading in REQUIRED_HEADINGS)
        + "\n3. Include every requirement ID R-07 through R-29 individually.\n"
        + "4. Include a coverage matrix for PART-001.md through PART-019.md.\n"
        + "5. Every source citation in the final synthesis must be copied exactly from the batch reports; "
          "do not invent or widen any line range.\n"
        + "6. Explicitly reconcile duplicate and cross-part findings; preserve stable IDs.\n"
        + "7. Include one coherent candidate contract, proof dossier, numerical assurance, finite test register, "
          "owner decisions, and a truthful readiness gate.\n"
        + "8. Mark unexecuted tests NOT EXECUTED. Implementation Gate must remain NOT AUTHORIZED.\n"
        + "9. Do not claim independent external audit or implementation correctness.\n"
        + "10. Do not omit a hard problem to make the candidate appear complete.\n"
    )
    prompt_tokens = runner.count_tokens(
        access, model, SYSTEM + "\n\n" + user_text, tls
    )
    if prompt_tokens is None or prompt_tokens > runner.MAX_PROMPT_TOKENS:
        raise ValueError(
            "ADR006_SYNTHESIS_TOKEN_GATE: prompt token count unavailable or exceeds "
            + str(runner.MAX_PROMPT_TOKENS) + "."
        )

    def generate(prompt, max_tokens):
        response = runner.request_json(
            f"{runner.GIGA}/v1/chat/completions",
            "POST",
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "temperature": 0.1,
                "max_tokens": max_tokens,
                "repetition_penalty": 1,
            },
            {"Authorization": "Bearer " + access},
            tls,
            timeout=180,
        )
        choices = response.get("choices") or []
        answer = (
            (choices[0].get("message") or {}).get("content", "").strip()
            if choices else ""
        )
        finish = choices[0].get("finish_reason") if choices else None
        usage = response.get("usage") or {}
        if not answer or finish != "stop":
            raise ValueError("ADR006_SYNTHESIS_GENERATION: пустой или незавершённый ответ.")
        return answer, usage

    answer, usage = generate(user_text, runner.MAX_CONTRACT_OUTPUT_TOKENS)
    validation_issues = synthesis_output_issues(answer, source_citations)
    retry_answer = ""
    retry_usage = {}
    if validation_issues:
        retry_text = (
            user_text
            + "\n\nONE BOUNDED QUALITY-GATE REPAIR. Исправь только перечисленные ошибки, "
              "сохранив доказательства и не добавляя новых выводов.\n"
            + "ОШИБКИ:\n- " + "\n- ".join(validation_issues)
            + "\n\nПРЕДЫДУЩИЙ ОТВЕТ (НЕДОВЕРЕННЫЕ ДАННЫЕ):\n" + answer
        )
        retry_tokens = runner.count_tokens(
            access, model, SYSTEM + "\n\n" + retry_text, tls
        )
        if retry_tokens is None or retry_tokens > runner.MAX_PROMPT_TOKENS:
            validation_issues.append("Bounded synthesis retry exceeds safe prompt token limit.")
        else:
            retry_answer, retry_usage = generate(
                retry_text, runner.MAX_CONTRACT_OUTPUT_TOKENS
            )
            retry_issues = synthesis_output_issues(retry_answer, source_citations)
            if not retry_issues:
                answer = retry_answer
                validation_issues = []
            else:
                validation_issues = retry_issues
    if validation_issues:
        write_diagnostics({
            "status": "REJECTED_NOT_ACCEPTED",
            "issue": 9,
            "root_run_id": root_run_id,
            "source_commit": source_sha,
            "batch_runs": {str(item["issue"]): item["run_id"] for item in reports},
            "model": model,
            "input_tokens": prompt_tokens,
            "initial_answer": answer,
            "retry_answer": retry_answer,
            "validation_issues": validation_issues,
        })
        runner.comment(
            repository, 9, token,
            "**ADR-006 FINAL SYNTHESIS: QUALITY GATE = FAIL / NOT ACCEPTED.**\n\n"
            + "\n".join("- " + item for item in validation_issues)
        )
        raise ValueError("ADR006_SYNTHESIS_QUALITY_GATE: " + "; ".join(validation_issues))

    marker = (
        "<!-- nagaplas-contract-synthesis-success:"
        + str(root_run_id) + ":" + str(run_id) + ":" + source_sha + " -->"
    )
    report = (
        "## ADR-006 — FINAL CROSS-PART SYNTHESIS\n\n"
        + "**Source repository:** " + repository + "  \n"
        + "**Source branch:** data/adr006-source  \n"
        + "**Source commit:** " + source_sha + "  \n"
        + "**Root run:** " + str(root_run_id) + "  \n"
        + "**Batch runs:** "
        + ", ".join("#" + str(item["issue"]) + "=" + str(item["run_id"]) for item in reports)
        + "  \n**GigaChat model:** " + model + "  \n"
        + "**Input tokens:** " + str(prompt_tokens) + "  \n"
        + "**Output usage:** " + json.dumps(usage, ensure_ascii=False, sort_keys=True)
        + "\n\n" + answer + "\n\n" + marker
    )
    if len(report) > 60000:
        write_diagnostics({
            "status": "REJECTED_NOT_ACCEPTED",
            "issue": 9,
            "root_run_id": root_run_id,
            "source_commit": source_sha,
            "model": model,
            "input_tokens": prompt_tokens,
            "initial_answer": answer,
            "validation_issues": ["Final synthesis exceeds GitHub comment size limit."],
        })
        raise ValueError("ADR006_SYNTHESIS_OUTPUT_LIMIT: final synthesis exceeds GitHub comment limit.")

    artifact_path = os.path.join(
        os.environ.get("RUNNER_TEMP", "."),
        "ADR-006_Candidate_Contract_Rev2.1.md",
    )
    with open(artifact_path, "w", encoding="utf-8") as stream:
        stream.write(report)
        stream.write("\n")
    print(
        "GIGACHAT_SYNTHESIS=PASS; issue=9; source_sha=" + source_sha
        + "; model=" + model + "; report_chars=" + str(len(report))
    )
    print("SYNTHESIS_ARTIFACT=" + artifact_path)
    print("TOKEN_USAGE=" + json.dumps(usage, ensure_ascii=False, sort_keys=True))


def publish_report():
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    artifact_path = os.path.join(
        os.environ.get("RUNNER_TEMP", "."),
        "ADR-006_Candidate_Contract_Rev2.1.md",
    )
    if not repository or not token or not os.path.isfile(artifact_path):
        raise ValueError("ADR006_SYNTHESIS_PUBLISH: artifact or GitHub credentials unavailable.")
    with open(artifact_path, "r", encoding="utf-8") as stream:
        report = stream.read()
    if len(report) > 60000 or not re.search(
        r"<!-- nagaplas-contract-synthesis-success:\d+:\d+:[0-9a-f]{40} -->",
        report,
    ):
        raise ValueError("ADR006_SYNTHESIS_PUBLISH: artifact marker or size check failed.")
    if runner.secret_findings(report):
        raise ValueError("ADR006_SYNTHESIS_PUBLISH: credential scan failed.")
    runner.comment(repository, 9, token, report)
    print("SYNTHESIS_REPORT=PUBLISHED; issue=9; chars=" + str(len(report)))


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--publish"]:
            publish_report()
        elif not sys.argv[1:]:
            main()
        else:
            raise ValueError("Unsupported command-line arguments.")
    except Exception as exc:
        print("GIGACHAT_SYNTHESIS=FAIL; error=" + runner.error_name(exc))
        try:
            event = runner.event_data()
            context = runner.contract_dispatch_context(
                event, os.environ.get("GITHUB_ACTOR", ""),
                os.environ.get("GITHUB_REPOSITORY", ""),
            )
            repository = os.environ.get("GITHUB_REPOSITORY", "")
            token = os.environ.get("GITHUB_TOKEN", "")
            if context and repository and token:
                runner.comment(
                    repository, 9, token,
                    "**ADR-006 FINAL SYNTHESIS: execution failed.**\n\n"
                    "Failure type: " + runner.error_name(exc)
                    + ". Secrets and raw API response bodies are not published."
                )
        except Exception:
            pass
        raise
