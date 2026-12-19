        "locator_claims", "locator_independent_semantic_verdicts", "status"
    )}, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 2

if __name__ == "__main__":
    raise SystemExit(main())
