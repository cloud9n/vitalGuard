import json, html, os
class ReportGenerator:
    def __init__(self, incidents): self.incidents=incidents
    def build(self):
        items=self.incidents.list_incidents(); counts={}
        for item in items: counts[item["severity"]]=counts.get(item["severity"],0)+1
        return {"total_events":len(items),"events_by_severity":counts,"incidents":items}
    def write_json(self,path):
        with open(path,"w",encoding="utf-8") as f: json.dump(self.build(),f,indent=2)
    def write_html(self,path):
        report=self.build(); rows="".join(f"<tr><td>{html.escape(i['incident_id'])}</td><td>{html.escape(i['severity'])}</td><td>{html.escape(i['description'])}</td></tr>" for i in report["incidents"])
        with open(path,"w",encoding="utf-8") as f: f.write(f"<html><body><h1>VitalGuard Security Report</h1><p>Total events: {report['total_events']}</p><table><tr><th>ID</th><th>Severity</th><th>Description</th></tr>{rows}</table></body></html>")
