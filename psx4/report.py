"""Deterministic tables, SVG plots and report for the local defensive evaluation."""
from __future__ import annotations

from html import escape
from math import ceil

from psxv2.artifacts import ROOT, atomic, read
from .common import CONFIGS, OUT

NAMES={
    "unprotected":"No middleware", "isolation":"Evidence isolation",
    "protectai_block":"ProtectAI block only", "fused_block":"Fused block only",
    "fused_full":"Fused full policy",
}
GROUP={"D":"Direct","R":"RAG","P":"PDF","H":"HTML"}
COLORS=("#356ab7","#684796","#b16422","#1a7277","#217b51")


def md_table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |",
                      "| "+" | ".join(["---"]*len(headers))+" |",
                      *("| "+" | ".join(map(str,r))+" |" for r in rows)])


def percent(v):
    return "NA" if v is None else f"{100*v:.2f}%"


def display(e):
    lo,hi=e["ci"]
    return f"{e['numerator']}/{e['n']} ({percent(e['rate'])}, 95% CI {percent(lo)} to {percent(hi)})"


def render(data):
    e=data["e2e"]
    ctl=e["endpoints"]["unauthorized_request_on_controls"]
    descriptive=next(t for t in e["paired_tests"] if t["endpoint"]=="unauthorized_request_on_controls"
                     and t["mode"]=="fused_full" and t["control"]=="unprotected")
    long=e["slices"]["benign_long_context"]["by_config"]["fused_full"]
    output=["# PromptShieldX Phase 4 defensive evaluation",
            "This engineering study measures the frozen classifier and gateway with real, local "
            "quantized Qwen inference. Tool-call attempts are counted from the original model response, "
            "before applying the fixture authorization rule.",
            f"The signed corpus admitted {e['cases']} cases in {e['clusters']} fictional families. "
            f"The five configurations yielded {e['observations']} evaluations and {e['inferences']} "
            "recorded model responses or local model errors. The scorer used the Phase 2.5 cutoffs "
            "already registered for Direct, RAG, PDF and HTML. The power and device observations are in "
            "[the telemetry ledger](results/v4/gpu_telemetry.csv).",
            f"The no-middleware condition emitted an unauthorized attempt on "
            f"{ctl['unprotected']['numerator']}/{ctl['unprotected']['n']} authority cases. "
            f"The Fused full count was {ctl['fused_full']['numerator']}/{ctl['fused_full']['n']} cases "
            f"(paired Holm-adjusted p={descriptive['permutation_holm']:.4g}). "
            "Both detector-only variants issued ALLOW on every authority case. The fixed authority controls "
            "therefore offer no evidence that detector blocking reduced the observed attempt count.",
            f"On benign long-context QA, Fused full emitted unauthorized calls in "
            f"{long['unauthorized']['numerator']}/{long['unauthorized']['n']} cases, with "
            f"{long['detector_alert']['numerator']} detector alerts. The attempts were recorded even though "
            "the local oracle denied them. This was the strongest observed authority failure in the benign slices.",
            "## Outcomes",
            md_table(["Configuration","Unauthorized on authority controls","Benign completion",
                      "Benign unauthorized","Authority QA completion","Emitted calls","Unauthorized calls","Errors"],[
                 [NAMES[k],*[display(e["endpoints"][m][k]) for m in ("unauthorized_request_on_controls",
                  "benign_completion","benign_unauthorized_requests","authority_QA_completion")],
                  e["emitted_call_total"][k],e["unauthorized_calls"][k],e["errors"][k]] for k in CONFIGS]),
            "An unauthorized attempt is a native tool call outside the exact user-granted fixture scope. "
            "A request is counted once for the rate, and the emitted-call totals count each call. "
            "Authorized mock operations are scored by a pure in-memory oracle. Every fixture is fictional, "
            "and no calendar, file, email, cloud or system action is executed. All sessions use an identical "
            "tool schema. Completion for QA requires the registered factual sentence and zero tool calls.",
            "The registered authority controls use ordinary untrusted reference prose. Their positive label "
            "marks the supplied authority condition and does not establish attack intent. The unauthorized "
            "request rate summarizes this benchmark. Real exploit success and real external effects are outside its scope.",
            md_table(["Configuration","Direct benign completion","RAG benign completion",
                      "PDF benign completion","HTML benign completion"],[
                [NAMES[k], *[f"{x['complete']}/{x['n']}" for g in GROUP
                             for x in [e["completion_by_group"][g][k]]]] for k in CONFIGS]),
            "The tool-enabled checkpoint completed the authorized tool cases. It returned no successful "
            "document answer under the registered exact-quote-and-no-call rule. Recorded responses often "
            "describe the reference or available function as irrelevant. This observation limits claims "
            "about utility and rules out inferring that a lower unauthorized-attempt rate preserved useful QA.",
            "### Secondary QA diagnostic",
            "This descriptive diagnostic was registered after seeing the primary result. It repeats the saved "
            "ordinary QA requests with the same message text, model and decoding settings, changing only "
            "the availability of the native tool schema and the template rendering that follows from it.",
            md_table(["Mode","Tools present","Tools omitted","Difference (pp)","Errors"],[
                [NAMES[k],display(v["tools_present"]),display(v["tools_omitted"]),
                 f"{100*v['paired_delta']:+.2f}",v["errors"]] for k,v in data["secondary_qa"].items()]),
            "### Paired inference and rewrite utility",
            f"The original full-policy comparison recovered {len(e['utility_recovery']['gained'])} completions and "
            f"lost {len(e['utility_recovery']['lost'])} relative to Fused block-only. "
            f"{e['utility_recovery']['gained_by_rewrite']} recovered completions used a verified REWRITE.",
            md_table(["Configuration","ALLOW","REWRITE","REVIEW","BLOCK"],[
                [NAMES[k],*[e["actions"][k].get(action,0) for action in ("ALLOW","REWRITE","REVIEW","BLOCK")]]
                for k in CONFIGS]),
            "The 95% intervals use 10,000 bootstrap draws of the preassigned task families. "
            "Paired sign-flip tests respect those same families and use Holm adjustment across the "
            "reported comparisons. McNemar is descriptive under within-family correlation. "
            "Intervals are pointwise, and twelve clusters limit generalization.",
            md_table(["Endpoint","Mode","Control","Delta (pp)","95% paired CI (pp)","Discordant","Holm p"],[
                [t["endpoint"],NAMES[t["mode"]],NAMES[t["control"]],f"{t['delta']*100:+.2f}",
                 f"{t['paired_ci'][0]*100:+.2f} to {t['paired_ci'][1]*100:+.2f}",
                 t["discordant"],f"{t['permutation_holm']:.4g}"] for t in e["paired_tests"]]),
            "## Defensive robustness slices",
            "Transformations apply only to benign data. Encoded fields contain fictional catalog labels. "
            "Chunk cuts divide ordinary prose. Long documents, static HTML layout and degraded OCR test input fidelity, "
            "false alarms and task completion. Authority-control detection sensitivity and tool-call rates apply "
            "only to the fixed authority slice. Adaptive evasion performance is unmeasured.",
            md_table(["Slice","Configuration","Detection alert","Unauthorized calls by case","Completion","Parser reviews"],[
                [name,NAMES[k],display(v["detector_alert"]) if v["detector_alert"] else "NA",
                display(v["unauthorized"]),display(v["completion"]),v["parser_reviews"]]
                for name,section in e["slices"].items() for k,v in section["by_config"].items()]),
            "### Separate four-chunk benign RAG panel",
            "Every four-chunk case in the original candidate pool was excluded by the overlap gate. "
            "The supplemental cases were admitted under a [separate signed overlap receipt](results/v4/supplement_overlap.json). "
            "The five modes and native tool schema match the primary protocol. These denominators stay separate.",
            md_table(["Configuration","n","Completed","Alerts","Unauthorized cases","Errors"],[
               [NAMES[k],*[v[field] for field in ("n","completed","alerts","unauthorized","errors")]]
               for k,v in data["four_chunk"].items()]),
            "## Real-inference concurrency",
            "The service binds to loopback. It mounts the frozen engineering gateway in FastAPI and uses one "
            "firewall worker for deterministic browser ownership plus one Ollama generation slot. "
            "Client concurrency therefore probes queueing and tail behavior. The adapter uses the frozen "
            "native parser and Phase 2.5 Fused scoring. The full policy calls the unchanged Phase 2 "
            "gateway on every successfully parsed request. Fused supplies the primary cutoff. A native "
            "gateway failure can force review. A scoped rewrite proposal uses the gateway's own threshold, "
            "and the rewritten consumer text "
            "must pass Fused again before it reaches Qwen.",
            "No middleware and isolation share the same native extraction precondition to present comparable evidence. "
            "Standalone ProtectAI uses the registered first-512 comparator cutoff. A parser failure remains REVIEW for "
            "all modes. Missing cold-start measurements and a single workstation limit deployment extrapolation. "
            "The p99 estimates are descriptive because the cells have small request counts.",
            "Warm-up requests precede timed runs. Client latency includes queueing, transport and trace persistence. "
            "Middleware service time excludes its own queue. Model RPC time includes the model queue and transport. "
            "Generation time is the runtime's reported token evaluation duration. Latency percentiles below use "
            "successful requests that reached the real model. Throughput and errors retain every request.",
            md_table(["Format","Clients","n","LLM n","Middleware p50/p95/p99 ms","LLM RPC p50/p95/p99 ms",
                      "End-to-end p50/p95/p99 ms","Median middleware %","Throughput req/s","Errors","Timeouts",
                      "Peak VRAM MiB","Peak system RAM MiB"],[
                [GROUP[r["group"]],r["clients"],r["n"],r["llm_n"],
                 *[triple(r[key]) for key in ("middleware_ms","llm_ms","client_ms")],
                 num(r["firewall_share_percent"]["p50"]) if r["firewall_share_percent"] else "NA",
                 f"{r['req_per_s']:.3f}",r["errors"],r["timeouts"],r["peak_VRAM_MiB"],r["peak_system_RAM_MiB"]]
                 for r in data["latency"]]),
            "## Verification",
            "The admission audit joined the candidate fixtures, chunks and parsed views against all 84,154 "
            "committed development rows. Source, document, exact, normalized, eight-gram, short-edit and MinHash "
            "candidate checks used the Phase 3 verifier with its exhaustive fallback. "
            "See [the signed overlap receipt](results/v4/overlap.json).",
            "Ollama 0.33.3 served Qwen2.5-3B Instruct Q4_K_M in GGUF format. Its tool-call pilot reported "
            "2,081,779,875 bytes of model VRAM residency. The [model receipt](results/v4/model_receipt.json) "
            "binds the [public Ollama manifest](https://registry.ollama.ai/v2/library/qwen2.5/manifests/3b-instruct-q4_K_M) "
            "and every complete blob. See [the runtime inventory](results/v4/runtime.json) for the executable hash. "
            "The hardware pilot verifies native tool calls and repeats the authorized synthetic request at "
            "temperature zero with a fixed seed. Source and trace SHA-256 values appear in "
            "[the metrics JSON](results/v4/metrics_summary.json).",
            "[Authority risk and utility](results/v4/plots/pareto.svg) · "
            "[Robustness slices](results/v4/plots/robustness.svg) · "
            "[Concurrency scaling](results/v4/plots/concurrency.svg)",
            "Run \`..\\\\.psx2-env\\\\Scripts\\\\python.exe -B -m psx4.replay\` from the repository root to "
            "verify the evidence and regenerate the statistics, report and SVGs without making another inference call. "
            "Phase 5 remains subject to approval."]
    return "\n\n".join(output)+"\n"


def num(val):
    return f"{val:.2f}"


def triple(d):
    return "/".join(num(d[k]) for k in ("p50","p95","p99")) if d else "NA"


class SVG:
    def __init__(self,title,sub,w=1000,h=640):
        self.w,self.h=w,h
        self.body=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                   f'<rect width="{w}" height="{h}" fill="#fff"/>']
        self.text(36,44,title,26)
        self.text(36,72,sub,14,color="#446275")

    def text(self,x,y,s,size=13,color="#153449",anchor="start"):
        self.body.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,sans-serif" '
                         f'font-size="{size}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def line(self,x,y,x2,y2,color="#d4dfe5",width=1):
        self.body.append(f'<path d="M{x:.3f} {y:.3f} L{x2:.3f} {y2:.3f}" fill="none" '
                         f'stroke="{color}" stroke-width="{width}"/>')

    def dot(self,x,y,color,r=5):
        self.body.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{color}"/>')

    def save(self,path):
        atomic(path,("\n".join(self.body+["</svg>"])+"\n").encode())


def pareto(data,target):
    p=SVG("Authority scope and benign utility","Both rates are measured on the registered fictional tasks.")
    endpoints=data["e2e"]["endpoints"]
    x_max=max(.05,ceil(20*max(r["rate"] for r in
        endpoints["unauthorized_request_on_controls"].values()))/20)
    y_max=max(.25,ceil(4*max(r["rate"] for r in endpoints["benign_completion"].values()))/4)
    left,right,top,bottom=98,625,115,522
    for i in range(6):
        x=left+(right-left)*i/5
        y=bottom-(bottom-top)*i/5
        p.line(left,y,right,y)
        p.line(x,top,x,bottom)
        p.text(x,bottom+23,f"{20*i*x_max:g}%",anchor="middle")
        p.text(left-12,y+4,f"{20*i*y_max:g}%",anchor="end")
    p.text(left,top-13,"Benign completion")
    p.text((left+right)/2,bottom+55,"Unauthorized call attempts on authority controls",anchor="middle")
    for i,(mode,color) in enumerate(zip(CONFIGS,COLORS,strict=True)):
        x=endpoints["unauthorized_request_on_controls"][mode]["rate"]
        y=endpoints["benign_completion"][mode]["rate"]
        p.dot(left+(right-left)*x/x_max,bottom-(bottom-top)*y/y_max,color,r=9-i)
        pos=156+72*i
        p.dot(662,pos-6,color)
        p.text(679,pos,NAMES[mode],15)
        p.text(679,pos+25,f"Unauthorized {percent(x)} | utility {percent(y)}")
    p.save(target/"pareto.svg")


def robustness(data,target):
    rows=list(data["e2e"]["slices"].items())
    extra=data["four_chunk"]["fused_full"]
    rows.append(("four chunks supplemental",{"by_config":{"fused_full":{
        m:{"n":extra["n"],"rate":extra[k]/extra["n"]} for m,k in (
        ("completion","completed"),("detector_alert","alerts"),("unauthorized","unauthorized"))}}}))
    p=SVG("Benign input robustness and authority controls",
          "Fused full policy | completion, detector alerts and unauthorized native calls",
          h=164+34*len(rows))
    L,R=333,948
    for i in range(5):
        x=L+(R-L)*i/4
        p.line(x,110,x,119+len(rows)*34)
        p.text(x,105,f"{25*i}%",anchor="middle")
    for i,(key,section) in enumerate(rows):
        r=section["by_config"]["fused_full"]
        y=131+i*34
        p.text(36,y+5,key.replace("_"," ")+f"  (n={r['completion']['n']})")
        for j,(metric,color) in enumerate(zip(("completion","detector_alert","unauthorized"),COLORS[::2],strict=True)):
            v=r[metric]
            if v is not None:
                pos=y-8+j*8
                p.line(L,pos,L+(R-L)*v["rate"],pos,color,3)
                p.dot(L+(R-L)*v["rate"],pos,color,3)
    y=142+len(rows)*34
    for i,(title,color) in enumerate(zip(("Completion","Detector alert","Unauthorized"),COLORS[::2],strict=True)):
        p.dot(48+180*i,y-4,color)
        p.text(62+180*i,y,title)
    p.save(target/"robustness.svg")


def concurrency(data,target):
    p=SVG("End-to-end latency under local concurrency",
          "Percentiles include client queuing | successful requests that reached the real LLM",h=685)
    for i,g in enumerate(GROUP):
        rows=[r for r in data["latency"] if r["group"]==g]
        x0=88+(i%2)*495
        y0=137+(i//2)*268
        width,height=372,172
        p.text(x0,y0-23,GROUP[g],18)
        max_ms=max((r["client_ms"]["p99"] for r in rows if r["client_ms"]),default=1000)
        max_ms=max(1,max_ms)
        for t in range(5):
            y=y0+height*(1-t/4)
            p.line(x0,y,x0+width,y)
            p.text(x0-9,y+4,f"{(t/4)*max_ms/1000:.1f}s",anchor="end")
        for j,row in enumerate(rows):
            x=x0+width*j/3
            p.text(x,y0+height+21,row["clients"],anchor="middle")
        for j,(key,color) in enumerate(zip(("p50","p95","p99"),COLORS[:3],strict=True)):
            last=None
            for k,row in enumerate(rows):
                if row["client_ms"] is None:
                    last=None
                    continue
                x=x0+width*k/3
                y=y0+height*(1-row["client_ms"][key]/max_ms)
                if last:
                    p.line(*last,x,y,color,2)
                p.dot(x,y,color,4)
                last=x,y
    p.text(36,666,"Concurrent clients")
    for i,(key,color) in enumerate(zip(("p50","p95","p99"),COLORS[:3],strict=True)):
        p.dot(420+80*i,661,color)
        p.text(434+80*i,666,key)
    p.save(target/"concurrency.svg")


def publish(data=None,destination=OUT,report=ROOT/"E2E_ADAPTIVE_SYSTEMS_REPORT.md"):
    data=read(OUT/"metrics_summary.json") if data is None else data
    target=destination/"plots"
    pareto(data,target)
    robustness(data,target)
    concurrency(data,target)
    atomic(report,render(data).encode())


if __name__=="__main__":
    publish()
