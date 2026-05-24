class Bus:
    def __init__(self):
        self.subscribers = {}
    def subscribe(self, topic, handler):
        self.subscribers.setdefault(topic, []).append(handler)
    def emit(self, topic, payload):
        print(f"[BUS] {topic}: {payload if isinstance(payload, str) else '...'}")
        for handler in self.subscribers.get(topic, []):
            handler(payload)
