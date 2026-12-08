from task1.common import count_tokens

SYSTEM_BUDGET = 500
HISTORY_BUDGET = 3000
OUTPUT_BUDGET = 1000

class Conversation:
    def __init__(self, system_prompt="You are a helpful assistant.", history_budget=HISTORY_BUDGET):
        self.system_prompt = system_prompt
        self.messages = [{"role": "system", "content": system_prompt}]
        self.history_budget = history_budget
        self.summary = ""

    def add(self, role, content):
        self.messages.append({"role": role, "content": content})
        self._trim_history()

    def _trim_history(self):
        # Keep recent turns. Older messages are compacted into a simple running summary.
        while count_tokens(self.messages[1:]) > self.history_budget and len(self.messages) > 3:
            old = self.messages.pop(1)
            if old["role"] == "user":
                self.summary += " " + old["content"]
            elif old["role"] == "assistant":
                self.summary += " Assistant said: " + old["content"]
            self.summary = self.summary[-3000:]
        if self.summary:
            summary_message = {"role": "system", "content": "Conversation summary: " + self.summary}
            if len(self.messages) > 1 and self.messages[1].get("role") == "system":
                self.messages[1] = summary_message
            else:
                self.messages.insert(1, summary_message)

    def get_messages(self):
        return [dict(message) for message in self.messages]

    def token_report(self):
        return {"system_budget": SYSTEM_BUDGET, "history_budget": self.history_budget,
                "output_budget": OUTPUT_BUDGET, "history_tokens": count_tokens(self.messages)}
