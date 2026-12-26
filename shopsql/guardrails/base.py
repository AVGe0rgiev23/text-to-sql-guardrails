def run_checks(subject, checks):
    results = []
    for check in checks:
        result = check(subject)
        results.append(result)
        if not result.passed:
            break
    return results
