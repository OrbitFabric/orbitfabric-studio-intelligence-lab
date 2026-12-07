"""Render a self-contained offline monitor from a LAB-02 benchmark report."""
import argparse
import json
from pathlib import Path

from .baseline import INTENTS

HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OrbitFabric Intelligence Lab | Replay Monitor</title>
<style>
:root{color-scheme:dark;--bg:#181e26;--panel:#222b36;--line:#3a4655;--text:#dce4ef;--muted:#a1afc0;--gold:#d8b576}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:28px}h1{font-size:24px;color:var(--gold);margin:0}h2{font-size:17px;margin:0 0 14px}p{line-height:1.55}.muted{color:var(--muted);font-size:13px}
header{margin-bottom:20px}.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:20px;margin:14px 0}
.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
label{display:flex;flex-direction:column;gap:7px;color:var(--muted);font-size:13px}
select,button{background:#303c4b;border:1px solid #536176;border-radius:6px;color:var(--text);padding:10px;font:inherit;max-width:100%}button:disabled{opacity:.45}input[type=range]{width:100%;accent-color:var(--gold)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(275px,1fr));gap:14px}.grid .panel{margin:0}
.barline{display:flex;justify-content:space-between;margin:13px 0 5px;gap:12px}.track{background:#131a22;height:8px;border-radius:5px;overflow:hidden}.bar{height:100%;border-radius:5px}.decision{font-size:18px;color:var(--gold);font-weight:600;overflow-wrap:anywhere}
code{overflow-wrap:anywhere}ul{padding-left:20px}li{margin:5px 0}.nav{display:flex;gap:10px;align-items:center;margin-top:12px}.nav span{flex:1;text-align:center}.notice{border-left:3px solid var(--gold);padding-left:12px}
</style></head>
<body><main>
<header><div class="muted">ORBITFABRIC / INTELLIGENCE LAB / __GATE__</div><h1>Intelligence Monitor</h1><p class="muted">Offline synthetic investigation replay. Relative scores or model posteriors, not calibrated human intent probabilities. No live Studio integration.</p></header>
<section class="panel controls">
<label>Algorithm<select id="algorithm"><option value="last_event">Last event</option><option value="weighted_history" selected>Weighted history</option>__HMM_OPTION__</select></label>
<label>Dataset<select id="split"><option value="development">Development</option><option value="validation">Validation</option>__HELD_OPTION__</select></label>
<label>Investigation<select id="trace"></select></label>
</section>
<section class="panel"><div class="muted" id="position"></div><h2 id="target"></h2><p id="kind" class="muted"></p><label>Event replay<input type="range" id="step" min="0" value="0"></label><div class="nav"><button id="prev">Previous</button><span id="counter"></span><button id="next">Next</button></div></section>
<div class="grid"><section class="panel"><h2>Estimated investigative intent</h2><p id="weight-kind" class="muted"></p><div id="bars"></div></section>
<section class="panel"><h2>Model decision</h2><div id="prediction" class="decision"></div><p id="expected" class="muted"></p><h2>Context signals</h2><ul id="cues"></ul><p id="config" class="muted"></p></section></div>
<section class="panel"><h2>Split metrics</h2><p id="metrics"></p><p class="notice muted">Labels are synthetic author judgments. Held-out: __HELD_STATUS__. The monitor exposes model signals, not causal explanations.</p><div class="muted">Corpus SHA-256: <code id="digest"></code></div></section>
</main><script id="report" type="application/json">__REPORT__</script>
<script>
"use strict";
const report=JSON.parse(document.getElementById("report").textContent);
const $=id=>document.getElementById(id);
const names={system:"System understanding",operations:"Operations / FDIR",verification:"Verification / Evidence",integration:"Integration / Projection",data_product:"Data product analysis"};
const colors=["#729fcf","#d8b576","#69b49d","#aa96d3","#c987a6"];
const set=(id,value)=>{$(id).textContent=value};
const pct=value=>value===null?"N/A":(100*value).toFixed(1)+"%";
function selected(){return report.algorithms[$("algorithm").value][$("split").value]}
function refreshTraces(){
 const traces=selected().traces; $("trace").replaceChildren();
 for(const trace of traces){const opt=document.createElement("option");opt.value=trace.id;opt.textContent=trace.id;$("trace").append(opt)}
 $("step").value=0;render();
}
function render(){
 const a=report.algorithms[$("algorithm").value], split=selected();
 const trace=split.traces.find(t=>t.id===$("trace").value);
 if(!trace)return;
 $("step").max=trace.rows.length-1;
 const i=Math.min(Number($("step").value),trace.rows.length-1), row=trace.rows[i];
 set("position",trace.id);set("target",row.target);set("kind",row.kind);
 set("counter",(i+1)+" / "+trace.rows.length);$("prev").disabled=i===0;$("next").disabled=i===trace.rows.length-1;
 $("bars").replaceChildren();
 Object.keys(names).forEach((key,j)=>{
 const line=document.createElement("div");line.className="barline";
 const title=document.createElement("span");title.textContent=names[key];
 const value=document.createElement("span");value.textContent=pct(row.scores[key]);line.append(title,value);
 const track=document.createElement("div");track.className="track";const bar=document.createElement("div");bar.className="bar";bar.style.width=(100*row.scores[key])+"%";bar.style.background=colors[j];track.append(bar);$("bars").append(line,track);
 });
 set("prediction",row.prediction?names[row.prediction]:"Abstain / no recommendation");
 set("expected","Acceptable synthetic labels: "+row.acceptable_intents.map(k=>names[k]).join(", "));
 $("cues").replaceChildren();
 for(const cue of row.cues.length?row.cues:["No informative lexical cue"]){const li=document.createElement("li");li.textContent=cue;$("cues").append(li)}
 set("weight-kind",row.weight_kind==="model_posterior"?"Model posterior (uncalibrated)":"Relative scores (not probabilities)");
 set("config",(a.config.algorithm==="hmm"?"Persistence: "+a.config.persistence+" | Emission strength: "+a.config.emission_strength:"Retention: "+a.config.retention)+" | Margin: "+a.config.margin+" | "+report.feature_version);
 const m=split.metrics;
 set("metrics","Correct: "+m.correct+" | Incorrect: "+m.incorrect+" | Abstained: "+m.abstained+" | Coverage: "+pct(m.coverage)+" | Selective accuracy: "+pct(m.selective_accuracy));
 set("digest",report.corpus_sha256);
}
$("algorithm").addEventListener("change",refreshTraces);$("split").addEventListener("change",refreshTraces);
$("trace").addEventListener("change",()=>{$("step").value=0;render()});
$("step").addEventListener("input",render);
$("prev").addEventListener("click",()=>{$("step").stepDown();render()});
$("next").addEventListener("click",()=>{$("step").stepUp();render()});
refreshTraces();
</script></body></html>'''


def render_report(report):
    is_lab03 = report.get("protocol") == "LAB-03-v0.1" and report.get("held_out") == "RUN"
    if not is_lab03 and report.get("held_out") != "NOT RUN":
        raise ValueError("LAB-02 monitor requires a development/validation report")
    splits = ("development", "validation", "held_out") if is_lab03 else ("development", "validation")
    if is_lab03 and set(report["algorithms"]) != {"last_event", "weighted_history", "hmm"}:
        raise ValueError("Missing LAB-03 algorithms")
    for result in report["algorithms"].values():
        if not is_lab03 and "held_out" in result:
            raise ValueError("Held-out content is not allowed")
        for split in splits:
            for trace in result[split]["traces"]:
                for row in trace["rows"]:
                    if set(row["scores"]) != set(INTENTS):
                        raise ValueError("Unexpected intent score keys")
    payload = json.dumps(report, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    return (HTML.replace("__GATE__", "LAB-03" if is_lab03 else "LAB-02")
            .replace("__HMM_OPTION__", '<option value="hmm">HMM</option>' if is_lab03 else "")
            .replace("__HELD_OPTION__", '<option value="held_out">Held-out</option>' if is_lab03 else "")
            .replace("__HELD_STATUS__", report["held_out"])
            .replace("__REPORT__", payload))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("artifacts/lab02-report.json"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/lab02-monitor.html"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_report(json.loads(args.report.read_text(encoding="utf-8"))), encoding="utf-8")
    print("Monitor:", args.output)


if __name__ == "__main__":
    main()
