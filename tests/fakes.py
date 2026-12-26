from types import SimpleNamespace


class FakeClient:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []
        self.models = self

    def generate_content(self, model, contents):
        self.prompts.append(contents)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(text=reply)
