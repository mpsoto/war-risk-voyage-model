"""Inline coast, zones and the current snapshot into one self-contained HTML file (for previews)."""
import json, pathlib, sys
web = pathlib.Path(__file__).parent
html = (web / "index.html").read_text()
data = {k: json.loads((web / p).read_text()) for k, p in
        [("coast", "static/coast.json"), ("zones", "static/zones.json"), ("snapshot", "data/snapshot.json"),
         ("routes", "static/routes.json"), ("rates", "static/rates.json")]}
if (web / "data/brief.json").exists():
    data["brief"] = json.loads((web / "data/brief.json").read_text())
blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
model = (web / "model.js").read_text().replace("</", "<\\/")
html = html.replace('<script src="model.js"></script>', f"<script>{model}</script>", 1)
html = html.replace("<script>\n{", f"<script>window.__INLINE__={blob};</script>\n<script>\n{{", 1)
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else web / "preview.html")
out.write_text(html)
print(out, len(html))
