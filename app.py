import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request
from implement_input_in_code.core import InputProcessor
from implement_input_in_code.policy import InputPolicy
from implement_input_in_code.recovery import RECOVERY

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024
policy = InputPolicy()
evidence_path = os.environ.get("EVIDENCE_PATH", "/tmp/input-boundary-evidence.jsonl")
processor = InputProcessor(evidence_path=evidence_path)

PAGE = r"""
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Agent | Trusted Input Boundary</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#19263b;font:15px system-ui,Segoe UI,sans-serif}
main{max-width:1100px;margin:auto;padding:28px 18px 60px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.brand{font-size:20px;font-weight:750}.muted{color:#718096;font-size:13px}.health{background:#e5f7ed;color:#17643a;padding:7px 12px;border-radius:30px;font-size:12px;font-weight:700}
.hero{margin:22px 0;background:linear-gradient(120deg,#172b4d,#365b8d);color:white;padding:25px;border-radius:16px}.hero h1{margin:0 0 8px;font-size:26px}.hero p{margin:0;color:#dce7f5;line-height:1.5}
nav{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.tab{padding:10px 15px;border:1px solid #d7dfeb;border-radius:9px;background:white;color:#45546a;font-weight:650;cursor:pointer}.tab.active{background:#254773;color:white}
.panel{display:none}.panel.active{display:block}.card{background:white;border:1px solid #e1e7f0;border-radius:14px;padding:20px;margin-bottom:15px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.metric{background:#f5f7fb;padding:15px;border-radius:10px}.metric b{font-size:22px;display:block}
h2{font-size:18px;margin:0 0 14px}textarea{width:100%;min-height:185px;padding:13px;border:1px solid #cbd5e1;border-radius:9px;font:13px ui-monospace,monospace}
.primary{margin-top:12px;background:#2e5b96;color:white;border:0;border-radius:8px;padding:11px 16px;font-weight:700;cursor:pointer}
.result{margin-top:15px;padding:14px;border-radius:9px;background:#f1f5fa;overflow-wrap:anywhere}.completed{border-left:4px solid #23965c}.blocked,.failed{border-left:4px solid #c44}.unresolved{border-left:4px solid #d29a2c}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f7fa;padding:12px;border-radius:8px;font-size:12px}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{text-align:left;padding:10px;border-bottom:1px solid #edf0f5;vertical-align:top}
.note{font-size:12px;color:#68778d;line-height:1.5}.pill{background:#edf2fa;padding:4px 8px;border-radius:20px;font-size:11px}
@media(max-width:650px){.grid{grid-template-columns:1fr}.top{align-items:flex-start;flex-direction:column}.hero h1{font-size:22px}}
</style></head><body><main>
<header class="top"><div><div class="brand">AI Agent · Implement Input in Code</div><div class="muted">Trusted input validation and normalization console</div></div><span class="health">SERVICE READY</span></header>
<section class="hero"><h1>Validate before an agent can act.</h1><p>A deterministic trust boundary that checks input shape, authorization context, size limits, hostile markers and replay conditions before returning a typed case.</p></section>
<nav>
<button class="tab active" data-tab="overview">Overview</button><button class="tab" data-tab="validate">Input Validation</button><button class="tab" data-tab="policy">Policy</button><button class="tab" data-tab="evidence">Evidence Log</button><button class="tab" data-tab="recovery">Recovery</button>
</nav>
<section id="overview" class="panel active"><div class="card"><h2>System overview</h2><div class="grid"><div class="metric"><b>4</b><span class="muted">Terminal outcomes</span></div><div class="metric"><b>3</b><span class="muted">Maximum processing steps</span></div><div class="metric"><b>0</b><span class="muted">External actions performed</span></div></div><p class="note">Flow: untrusted payload → authorization and size gates → schema/type checks → hostile-input screening → normalization → typed case.</p></div>
<div class="card"><h2>Implemented controls</h2><ul><li>Typed contract and required fields</li><li>Role and scope authorization gate</li><li>Payload and request size budgets</li><li>Unicode NFKC and whitespace normalization</li><li>Hostile-marker screening and duplicate case rejection</li><li>Redacted evidence records and recovery guidance</li></ul></div></section>
<section id="validate" class="panel"><div class="card"><h2>Submit input payload</h2><p class="muted">Enter a JSON object. No LLM or external tool is called.</p>
<form method="post" action="/process"><textarea name="payload">{{ submitted or '{\n  "case_id": "SUP-1002",\n  "request": "Please help me check the status of my return.",\n  "locale": "en-IN",\n  "category": "returns"\n}' }}</textarea><br><button class="primary">Validate input</button></form>
{% if result %}<div class="result {{ result.status }}"><b>Outcome: {{ result.status|upper }}</b><p>{{ result.reason }}</p><pre>{{ result|tojson(indent=2) }}</pre></div>{% endif %}
</div></section>
<section id="policy" class="panel"><div class="card"><h2>Active input policy</h2><table>
<tr><th>Max request</th><td>{{ policy.max_request_chars }} characters</td></tr><tr><th>Max payload</th><td>{{ policy.max_payload_bytes }} bytes</td></tr><tr><th>Max input age</th><td>{{ policy.max_input_age_seconds }} seconds</td></tr><tr><th>Max steps</th><td>{{ policy.max_steps }}</td></tr><tr><th>Retries</th><td>{{ policy.max_retries }}</td></tr><tr><th>Cost budget</th><td>{{ policy.max_cost_units }} abstract unit</td></tr><tr><th>Allowed roles</th><td>{{ policy.allowed_roles|join(', ') }}</td></tr><tr><th>Allowed scopes</th><td>{{ policy.allowed_scopes|join(', ') }}</td></tr><tr><th>Locales</th><td>{{ policy.supported_locales|join(', ') }}</td></tr></table>
<p class="note">This demo uses a fixed support-agent role, not real authentication. Production identity must be injected by trusted middleware.</p></div></section>
<section id="evidence" class="panel"><div class="card"><h2>Redacted evidence log</h2><p class="muted">Latest 30 records. Raw request text is not stored.</p>
{% if evidence %}<table><tr><th>Status</th><th>Reason code</th><th>Evidence ID</th><th>Timestamp (UTC)</th></tr>{% for e in evidence %}<tr><td><span class="pill">{{ e.status }}</span></td><td>{{ e.reason_code }}</td><td>{{ e.evidence_id }}</td><td>{{ e.timestamp_utc }}</td></tr>{% endfor %}</table>{% else %}<p class="muted">No evidence records yet. Submit a payload first.</p>{% endif %}
<p class="note">Evidence uses the service temporary filesystem and may reset on restart or redeploy.</p></div></section>
<section id="recovery" class="panel"><div class="card"><h2>Recovery guidance</h2>{% for status, guidance in recovery.items() %}<p><b>{{ status.value|upper }}</b><br><span class="muted">{{ guidance }}</span></p>{% endfor %}</div></section>
</main><script>
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.tab,.panel').forEach(x=>x.classList.remove('active'));b.classList.add('active');document.getElementById(b.dataset.tab).classList.add('active')}));
</script></body></html>
"""

def evidence_records():
    p = Path(evidence_path)
    if not p.exists():
        return []
    try:
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()[-30:]][::-1]
    except (OSError, json.JSONDecodeError):
        return []

@app.get("/")
def index():
    return render_template_string(PAGE, policy=policy, recovery=RECOVERY, evidence=evidence_records(), result=None, submitted="")

@app.post("/process")
def process():
    raw = request.form.get("payload", "")
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("JSON input must be an object.")
    except (json.JSONDecodeError, ValueError) as exc:
        return render_template_string(PAGE, policy=policy, recovery=RECOVERY, evidence=evidence_records(), result={"status":"failed","reason":str(exc)}, submitted=raw), 400
    result = processor.process(payload, role="support_agent", scope="case:create")
    return render_template_string(PAGE, policy=policy, recovery=RECOVERY, evidence=evidence_records(), result=result.to_dict(), submitted=raw)

@app.get("/healthz")
def healthz():
    return jsonify({"status":"ok","service":"input-boundary-demo"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
