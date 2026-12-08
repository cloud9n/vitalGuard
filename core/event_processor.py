class EventProcessor:
    def __init__(self, detector, response): self.detector, self.response = detector, response
    def process(self, event, approved=False):
        incident = self.detector.process(event)
        return self.response.handle(incident, approved) if incident else None
