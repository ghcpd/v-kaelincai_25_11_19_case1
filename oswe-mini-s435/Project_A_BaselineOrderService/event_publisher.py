# Mock event publisher for Project A baseline

class MockEventPublisher:
    def __init__(self):
        self.events = []
        self.logs = []

    def publish(self, event):
        self.events.append(event)

    def log(self, line):
        self.logs.append(line)

    def get_events(self):
        return list(self.events)

    def get_logs(self):
        return list(self.logs)
