class Monitor:
    def __init__(self, collectors, processor): self.collectors, self.processor = collectors, processor
    def run_once(self):
        results = []
        for collector in self.collectors:
            for event in collector.collect():
                result = self.processor.process(event)
                if result: results.append(result)
        return results
