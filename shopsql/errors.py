class ConfigError(Exception):
    pass


class LLMError(Exception):
    pass


class QueryBlocked(Exception):
    pass


class QueryTimeout(Exception):
    pass


class QueryError(Exception):
    pass
