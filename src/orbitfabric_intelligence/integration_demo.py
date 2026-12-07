"""Run a synthetic end-to-end journey and produce an offline inspection cockpit."""
import argparse
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path

from .benchmark import ROOT
from .contracts import ContextToken, EntityRef, EventKind, InvestigationEvent
from .engine import EngineInput, SignalEvent, evaluate, review_scope
from .question_ranker import Question
from .scope_benchmark import load_population
from .scope_planner import Request

HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Intelligent Responsive Studio | LAB-06</title>
<style>
:root{color-scheme:dark;--bg:#181e26;--panel:#222b36;--line:#3a4655;--gold:#d8b576;--muted:#a1afc0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#dce4ef;font:15px system-ui,sans-serif}
main{max-width:1180px;margin:auto;padding:26px}h1{font-size:25px;color:var(--gold);margin:7px 0}h2{font-size:17px;margin:0 0 15px}p{line-height:1.55}.muted{color:var(--muted);font-size:13px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}.grid .panel{margin:0}
button,select{background:#303c4b;border:1px solid #536176;border-radius:6px;color:#dce4ef;padding:9px;font:inherit;max-width:100%}button:disabled{opacity:.5}button:hover:not(:disabled){border-color:var(--gold)}
.barline{display:flex;justify-content:space-between;margin:12px 0 4px;gap:8px}.track{height:7px;border-radius:4px;background:#141a22;overflow:hidden}.bar{height:100%;border-radius:4px}
.row{border:1px solid var(--line);padding:10px;border-radius:6px;margin:7px 0;overflow-wrap:anywhere}.gold{color:var(--gold)}.nav{display:flex;gap:10px;align-items:center;flex-wrap:wrap}code{overflow-wrap:anywhere}
</style></head><body><main>
<div class="muted">ORBITFABRIC / INTELLIGENCE LAB / LAB-06</div><h1>Intelligent Responsive Studio</h1><p class="muted">Synthetic replay cockpit. Actual engine outputs, not live Studio. No automatic selection, execution or assessment.</p>
<div class="panel nav"><label>Backend <select id="backend"></select></label><button id="prev">Previous</button><button id="next">Next</button><span id="counter"></span><button id="monitor">Hide monitor</button></div>
<section class="panel"><div class="muted" id="event"></div><h2 id="title"></h2><p id="question"></p><p id="status" class="gold"></p><p id="diagnostic" class="muted"></p></section>
<div class="grid"><section class="panel"><h2>Engineering Questions</h2><p id="qstate" class="muted"></p><div id="questions"></div></section><section class="panel"><h2>Scope proposals</h2><p id="sstate" class="muted"></p><div id="scopes"></div><p id="review" class="muted">Review a proposal. No accepted state changes.</p></section><section class="panel" id="monitor-panel"><h2>Intelligence Monitor</h2><div id="intent" class="gold"></div><p class="muted">Relative scores, not calibrated probabilities.</p><div id="bars"></div><h2 style="margin-top:20px">Context signals</h2><div id="signals" class="muted"></div></section></div>
<p class="muted">Exact proposal revalidation was executed by Python during replay. The offline viewer only inspects retained proposals. Runtime authority remains with the future Studio caller.</p>
</main><script id="report" type="application/json">__REPORT__</script><script>
"use strict";
const report=JSON.parse(document.getElementById("report").textContent), $=id=>document.getElementById(id);
const set=(id,v)=>{$(id).textContent=v}, names={system:"System understanding",operations:"Operations / FDIR",verification:"Verification / Evidence",integration:"Integration / Projection",data_product:"Data product analysis"};
const colors=["#729fcf","#d8b576","#69b49d","#aa96d3","#c987a6"];let step=0;
function add(parent,text,cls="row"){const div=document.createElement("div");div.className=cls;div.textContent=text;parent.append(div);return div}
for(const key of Object.keys(report.journeys)){const opt=document.createElement("option");opt.value=key;opt.textContent=key;$("backend").append(opt)}
function render(){const frames=report.journeys[$("backend").value], f=frames[step], o=f.output;
set("counter",(step+1)+" / "+frames.length);$("prev").disabled=step===0;$("next").disabled=step===frames.length-1;
set("title",f.title);set("event",f.event);set("question","Explicit question: "+(o.explicit_question||"None"));set("status",o.status+" | "+o.question_backend);set("diagnostic",o.diagnostic);
set("qstate",o.question_disposition);$("questions").replaceChildren();for(const [id,state,score] of o.question_order)add($("questions"),id+" | "+state+" | relevance "+score.toFixed(3));
set("sstate",o.scope_disposition);$("scopes").replaceChildren();set("review","Review a proposal. No accepted state changes.");
for(const [s,score] of o.scopes){const div=add($("scopes"),s.description+" | relevance "+score.toFixed(3));add(div,s.authority+" | coverage "+s.coverage+" | assessment "+s.assessment,"muted");const b=document.createElement("button");b.textContent="Review exact proposal";b.onclick=()=>set("review",JSON.stringify(s.source_identities)+" | Result: "+(s.result_sha||"none")+" | Evidence: "+(s.evidence_sha||"none")+" | No state changed");div.append(b)}
set("intent",o.estimated_intent?names[o.estimated_intent]:"No estimated intent");$("bars").replaceChildren();
o.intent.forEach(([key,v],i)=>{const line=document.createElement("div");line.className="barline";add(line,names[key],"");add(line,(100*v).toFixed(1)+"%","");$("bars").append(line);const track=document.createElement("div");track.className="track";const bar=document.createElement("div");bar.className="bar";bar.style.width=(100*v)+"%";bar.style.background=colors[i];track.append(bar);$("bars").append(track)});
$("signals").replaceChildren();for(const [seq,cues] of o.signals)add($("signals"),"#"+seq+" "+cues.join(", "),"");
}
$("prev").onclick=()=>{step--;render()};$("next").onclick=()=>{step++;render()};$("backend").onchange=()=>{step=0;render()};$("monitor").onclick=()=>{const p=$("monitor-panel");p.hidden=!p.hidden;set("monitor",p.hidden?"Show monitor":"Hide monitor")};render();
</script></body></html>'''


def journey(scope_corpus, question_corpus, neural=None):
    questions = tuple(Question(q["id"], q["text"], "unsupported" if q["id"] == "execution" else "needs_binding")
                      for q in question_corpus["questions"])
    base = scope_corpus["populations"]["reference"]
    anchor = EntityRef("commands", "payload.stop_acquisition")
    # Sequence and explicit question are caller choices, never estimator decisions.
    steps = [
        ("Free exploration", EventKind.SUBJECT_SELECTED, anchor.entity_id, "user", None, "", True),
        ("Inspect protective response", EventKind.ENTITY_INSPECTED, "eps.low_battery_warning", "user", None, "", True),
        ("Follow autonomy", EventKind.RELATIONSHIP_FOLLOWED, "auto_stop_payload_on_low_power", "user", None, "", True),
        ("Open verification declaration", EventKind.SCENARIO_EXPLORED, "payload_stop_acquisition_verification", "user", None, "", True),
        ("Hydration is not user evidence", EventKind.EVIDENCE_INSPECTED, "generated evidence runtime", "programmatic", None, "", True),
        ("Choose Participation explicitly", EventKind.QUESTION_SELECTED, "participation", "user", "participation", "Where does this command participate across admitted declarations?", True),
        ("Choose Projection explicitly", EventKind.QUESTION_SELECTED, "projection", "user", "projection", "Find the OpenC3 command and inactive telemetry projection result.", True),
        ("Inspect associated evidence", EventKind.EVIDENCE_INSPECTED, "retained evidence association", "user", "association", "Find linked records for the exact command and telemetry projection.", True),
        ("Unsupported execution question", EventKind.QUESTION_SELECTED, "execution", "user", "execution", "Did the actual spacecraft execute successfully?", True),
        ("Return resets inference", EventKind.INVESTIGATION_RETURNED, "previous investigation", "user", None, "", True),
        ("Disable intelligence", EventKind.SUBJECT_SELECTED, anchor.entity_id, "user", None, "", False),
    ]
    events = []
    frames = []
    previous = None
    for i, (title, kind, target, origin, qid, context, enabled) in enumerate(steps):
        token = ContextToken("reference-demo", 1, i)
        events.append(SignalEvent(InvestigationEvent(token, i, kind, target_id=target), origin))
        pop = load_population(base, token)
        request = Request(token, qid, anchor, ("stop",) if qid in {"projection", "association"} else ()) if qid else None
        data = EngineInput(token, pop, questions, tuple(events), request, context, enabled)
        output = evaluate(data, neural)
        reviewed = [review_scope(data, output, s.id).id for s, _ in output.scopes]
        stale_rejected = None
        if previous is not None:
            from .engine import validate_output
            try:
                validate_output(data, previous)
            except ValueError:
                stale_rejected = True
            else:
                raise AssertionError("Previous revision escaped validation")
        frames.append({"title": title, "event": kind.value + ": " + target, "output": asdict(output),
                       "reviewed_scope_ids": reviewed, "previous_revision_rejected": stale_rejected})
        previous = output
    return frames


class FailedNeural:
    def score(self, *args):
        raise RuntimeError("Injected unavailable backend")


def run(scope_path, question_path, model_dir=None):
    scope_raw = scope_path.read_bytes()
    question_raw = question_path.read_bytes()
    scopes, questions = json.loads(scope_raw), json.loads(question_raw)
    report = {"protocol": "LAB-06-v0.1", "fixture_sha256": {
        "scopes": hashlib.sha256(scope_raw).hexdigest(),
        "questions": hashlib.sha256(question_raw).hexdigest()},
        "journeys": {"BM25 local": journey(scopes, questions), "Injected neural failure": journey(scopes, questions, FailedNeural())},
        "neural": "NOT RUN"}
    if model_dir:
        from .neural_ranker import LocalCrossEncoder
        model = LocalCrossEncoder(model_dir)
        report["journeys"]["MiniLM local"] = journey(scopes, questions, model)
        report["neural"] = model.metadata
    return report


def render_report(report):
    payload = json.dumps(report, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    return HTML.replace("__REPORT__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    report = run(ROOT / "datasets/scope-planning-v0.1.json", ROOT / "datasets/question-ranking-v0.1.json", args.model_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "lab06-report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (args.output_dir / "lab06-cockpit.html").write_text(render_report(report), encoding="utf-8")
    for name, frames in report["journeys"].items():
        print("JOURNEY", name, "frames", len(frames), "scope_reviews", sum(len(f["reviewed_scope_ids"]) for f in frames),
              "stale_rejections", sum(f["previous_revision_rejected"] is True for f in frames),
              "fallbacks", sum(f["output"]["status"] == "DEGRADED" for f in frames))
        for f in frames:
            o = f["output"]
            print("FRAME", f["title"], o["estimated_intent"], o["question_disposition"], o["scope_disposition"],
                  "questions", len(o["question_order"]), "scopes", len(o["scopes"]))


if __name__ == "__main__":
    main()
