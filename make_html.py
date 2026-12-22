import json
from pathlib import Path

base = Path(r"D:\TGB_HC")

html_path = base / "index.html"
data_path = base / "data.json"
fn_path   = base / "filenames.txt"
out_path  = base / "TGB_Health_Cards_Offline.html"

html = html_path.read_text(encoding="utf-8")
data_text = data_path.read_text(encoding="utf-8")
filenames = []
if fn_path.exists():
    filenames = [line.strip() for line in fn_path.read_text(encoding="utf-8").splitlines() if line.strip()]

# Embed data.json and filenames.txt directly inside the HTML
inject_script = f"""
<script>
  window.EMBEDDED_DATA = {data_text};
  window.EMBEDDED_FILENAMES = {json.dumps(filenames)};
</script>
"""

# Put embedded data right before the main <script>
html = html.replace("<script>", inject_script + "\n  <script>", 1)

# Replace fetch("data.json") and fetch("filenames.txt") to read from embedded variables
old_loader = '''    async function loadData() {
      try {
        const dataRes = await fetch("data.json");
        if (!dataRes.ok) throw new Error("Could not load data.json");
        const data = await dataRes.json();'''

new_loader = '''    async function loadData() {
      try {
        const data = window.EMBEDDED_DATA;
        if (!data) throw new Error("Embedded data missing");'''

html = html.replace(old_loader, new_loader)

old_fn = '''        let pdfCount = 0;
        try {
          const fnRes = await fetch("filenames.txt");
          if (fnRes.ok) {
            const text = await fnRes.text();
            text.split(/\\r?\\n/).forEach(line => {
              const clean = line.trim();
              if (clean) {
                pdfFiles.add(clean.toLowerCase());
                pdfCount++;
              }
            });
          }
        } catch (_) {}'''

new_fn = '''        let pdfCount = 0;
        if (Array.isArray(window.EMBEDDED_FILENAMES)) {
          window.EMBEDDED_FILENAMES.forEach(clean => {
            if (clean) {
              pdfFiles.add(clean.toLowerCase());
              pdfCount++;
            }
          });
        }'''

html = html.replace(old_fn, new_fn)

out_path.write_text(html, encoding="utf-8")
print(f"Done! Created: {out_path}")