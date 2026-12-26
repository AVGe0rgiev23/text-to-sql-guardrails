from shopsql.models import QueryResult


class FakeLLM:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class FakeDatabase:
    def __init__(self, *results):
        self.results = list(results) or [QueryResult(["total"], [(200,)])]
        self.queries = []

    def run(self, sql):
        self.queries.append(sql)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


class MemoryAudit:
    def __init__(self):
        self.records = []

    def write(self, record):
        self.records.append(record)
