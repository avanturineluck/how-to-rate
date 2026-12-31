# SPDX-License-Identifier: MIT-0
"""Offline chapter instruments. Rational payloads travel as strings."""

import json
import sys
from dataclasses import asdict
from fractions import Fraction as _Q
from html import escape
from pathlib import Path
from typing import Any

_root = str(Path(__file__).resolve().parents[1])
if _root not in sys.path:
    sys.path.insert(0, _root)
import how_to_rate as rating

__all__ = ("PLAYGROUND_KINDS", "LAB_STYLE", "LAB_SCRIPT", "playground_html")
PLAYGROUND_KINDS: tuple[str, ...] = ("budget", "claim", "scaling", "loupe", "waterfall", "auditor")


def _buttons(key: str, values: str, labels: str = "") -> str:
    names = labels.split("|") if labels else [v.replace("_", " ").title() for v in values.split()]
    return "".join(f'<button type="button" data-{key}="{v}" aria-pressed="{str(i == 0).lower()}">{name}</button>'
                   for i, (v, name) in enumerate(zip(values.split(), names, strict=True)))


def _slider(key: str, label: str, low: int, high: int, value: int, step: int = 1) -> str:
    return (f'<label>{label} <input type="range" data-{key} min="{low}" max="{high}" value="{value}" step="{step}">'
            f'<output data-value="{key}">{value}</output></label>')


def _checks(key: str, options: dict[str, str]) -> str:
    return "".join(f'<label><input type="checkbox" data-{key}="{value}"> {label}</label>'
                   for value, label in options.items())


def _svg(kind: str, title: str, art: str) -> str:
    return (f'<!--[SCOUT:VISUAL kind=svg id=svg-{kind} title={title}]-->'
            f'<svg id="svg-{kind}" viewBox="0 0 540 310" role="img" aria-label="{title}">'
            f'<title>{title}</title><g data-plot="">{art}</g></svg>')


def _budget() -> tuple[dict[str, Any], str, str, str]:
    presets: dict[str, tuple[list[int], dict[str, list[int]]]] = {
        "balanced": ([6, 6], {"Fast": [2, 9], "Balanced": [6, 6], "Small": [9, 2]}),
        "quality": ([6, 6, 3], {"Copy": [1, 1, 30], "Service": [6, 5, 3], "Spare": [5, 6, 2]}),
        "width": ([10, 4], {"Wide": [3, 8], "Narrow": [8, 4], "Slow": [10, 4]}),
        "shrincs": ([4121, 5024], {"Boundary": [4121, 5024], "Beyond": [4122, 5024], "Lean": [4120, 5025]}),
        "commit": ([3, 6], {"Quick": [2, 6], "Compact": [3, 4]}),
    }

    def fields(keys: str) -> rating.Fields:
        return tuple(sorted((k, "na") for k in keys.split()))

    contract = rating.Contract("illustration", fields("workload users lifetime state inputs"),
                               fields("correctness security resources evidence"),
                               fields("oracle counter cache tariff hardware sampling"), None)
    axes = tuple(rating.Axis(k, "units", rating.Direction.MIN, "total") for k in ("w", "s"))
    limits, rows = presets["balanced"]
    target = tuple(map(_Q, limits))
    entries = {name: rating.Entry(contract, ("demo",), axes, (tuple(map(_Q, row)),)) for name, row in rows.items()}
    front = rating.frontier(tuple(entries.values()), (target,))
    names = [name for name, entry in entries.items() if entry in front]
    ratios = {name: str(rating.chebyshev(e.values[0], target, (_Q(0),) * len(target))) for name, e in entries.items()}
    controls = (_buttons("preset", "balanced quality width shrincs commit", "Crate (6×6)|Quality floor|Width cap|Signature|Commitment")
                + '<p data-signature-note hidden>The Signature preset uses an illustrative box. '
                'A smaller signature size S tightens both the cycle limit and the compression limit.</p>'
                + '<div data-receivers>' + _buttons("receiver", "6x6 3x9 9x3", "Limits 6×6|Limits 3×9|Limits 9×3") + '</div>'
                + _buttons("lens", "box linear product")
                + _slider("tariff", "Checking work weight / size weight", 1, 10, 1)
                + "".join(_slider("axis", label, 1, maximum, value).replace("data-axis ", f'data-axis="{key}" ').replace('data-value="axis"', f'data-value="{key}"')
                          for key, label, maximum, value in (("w", "Checking work", 12, 6), ("s", "Size", 12, 6)))
                + '<div data-gamma-row hidden>' + _slider("gamma", "Loss limit", 1, 30, 3).replace("data-gamma ", 'data-axis="gamma" ')
                + '</div><div data-candidates>' + _buttons("pick", "Balanced Fast Small")
                + '</div><label><input type="checkbox" data-place-custom> Place custom point</label>')
    art = ('<rect data-box="" x="45" y="145" width="225" height="125" fill="#c6e8df"/>'
           '<path d="M45 10V270H495M45 270L270 145" stroke="#126476" fill="none"/>'
           '<circle cx="270" cy="145" r="10" fill="#bd8226"/><text x="52" y="30">Checking work × Size</text>'
           '<text x="270" text-anchor="middle" y="240">Fast (2,9) · Balanced (6,6) · Small (9,2)</text>')
    return ({"presets": presets, "frontier": names, "ratios": ratios}, art, controls,
            (f"Fast and Small tie for the lowest product at 18. Only {', '.join(names)} fits all limits with product 36.\n"
             f"Frontier · {', '.join(names)}. Chebyshev · " + " · ".join(f"{k} {v}" for k, v in ratios.items()) +
             "\nWhat still holds: each limit must pass separately."))


def _loupe() -> tuple[dict[str, Any], str, str, str]:
    cases: dict[str, Any] = {}
    for key, a, b, x, y, power, summary in (
        ("148", _Q(262144) + _Q(2, 10**18), _Q(262144) + _Q(1, 10**18), 2880, 2888, -34, "262144.00000000006"),
        ("3741", _Q(56392931679990097728), _Q(56392931679990100000), 1, 1, 13, ""),
        ("tolerance", 1 + _Q(1, 10**17), 1 + _Q(2, 10**17), "1/2", "1/4", -52, "1.0000000000000002"),
        ("collision", _Q(131548924696047410, 10**17), _Q(131548924696047411, 10**17), 1, 1, -52, "1.3154892469604742"),
    ):
        step = _Q(2**max(power, 0), 2**max(-power, 0))
        cases[key] = {"values": [str(a), str(b)], "axes": [x, y], "step": str(step), "summary": summary,
                      "gap": str(abs(a - b)), "rounded": [str(round(v / step) * step) for v in (a, b)]}
    controls = (_buttons("issue", "148 3741 tolerance collision", "Same printout|Large gap|Tolerance|Collision")
                + _buttons("view", "summary exact") + _slider("grid-step", "Grid exponent relative to ULP", -12, 4, 0)
                + _slider("nudge", "Move A in sixteenths of an ULP", -32, 32, 0))
    art = ('<path d="M30 90H510M30 205H510M270 50V250" stroke="#146075"/>'
           '<text x="30" y="74">A · S 2880</text><text x="30" y="189">B · S 2888</text>')
    return cases, art, controls, ("A uses eight fewer bits, but B has the smaller length factor. The printout hides that trade.\n"
                                 "false_strict · 2880 vs 2888 bits · " + cases["148"]["summary"] +
                                 "\nWhat still holds: use the original fractions for decisions.")


def _waterfall() -> tuple[dict[str, Any], str, str, str]:
    levels = [[10, 20], [9, 19], [7, 15], [6, 15], [5, 13]]
    result = rating.attribute(tuple(((_Q(a),), (_Q(b),)) for a, b in levels), 0)
    deltas = [[int(row[0]) for row in grid] for grid in
              (result.model, result.structure, result.point, result.realization)]
    art = '<line data-control="" x1="258" x2="362" y1="85" y2="85" stroke="#a56b12"/>'
    colors = ("#126476", "#b65128")
    for i, pair in enumerate(levels):
        for j, v in enumerate(pair):
            art += f'<rect x="{35+100*i+35*j}" y="{250-11*v}" width="30" height="{11*v}" fill="{colors[j]}"/>'
    controls = (_buttons("step", "0 1 2 3 4", "Baseline|Model|Structure|Target tuning|Realization")
                + _slider("stage", "Stage", 0, 4, 0) + _buttons("chart", "levels deltas")
                + _slider("companion-drift", "Companion at tuning", 12, 18, 15)
                + _slider("count", "Final count", 1, 10, 5) + _slider("price", "Final price", 1, 2, 1)
                + '<button type="button" data-order aria-pressed="false">Reverse order</button>'
                '<p data-ledger>Count first · 10×2 → 5×2 → 5×1. Count saves 10 and price saves 5.</p>')
    return {"levels": levels, "deltas": deltas}, art, controls, (
        "The cost falls from 10 to 5. The other workload stays at 15 during tuning.\n"
        "Baseline · 10 and 20 · off_target_zero\n"
        "What still holds: tuning saves one unit with the other workload fixed.")


def _auditor() -> tuple[dict[str, Any], str, str, str]:
    def pareto(name: str, *axes: str) -> dict[str, Any]:
        return {"name": name, "mode": "pareto", "direction": "-",
                "objectives": [{"name": a, "direction": "-"} for a in axes]}

    # Reduced layouts follow tests/test_layr_cases.py and the revisions in rating.cases().
    samples: dict[str, Any] = {
        "ecdsafail": {"schemaVersion": 1, "name": "ecadd-challenge-test", "direction": "-",
                      "description": "qubit-toffoli product. Adds a quantum elliptic curve point to a classical elliptic curve point."},
        "shrincs": {"schemaVersion": 2, "name": "shrincspl.us", "tracks": [
            {"name": "full", "direction": "-", "description": "signature bytes, breaking ties under ceilings"}]},
        "recursion": {"schemaVersion": 2, "name": "recursion-fast", "tracks": [
            dict(pareto(k, "score", "prover_time_s", "proof_size_bytes"), hardware="r7a.2xlarge",
                 description="their product") for k in ("final", "max")]},
        "hermite": {"schemaVersion": 3, "name": "hermite-svp-pareto", "indexedTracks": {
            "index": {"min": 2, "max": 1024, "resultField": "metrics.n"}, "nameTemplate": "dim-${index}",
            "trackTemplate": pareto("cutoff", "W", "S", "gamma")}},
        "pir": {"schemaVersion": 2, "name": "doubly-efficient-pir", "tracks": [
            dict(pareto("main", "probe_growth"), paretoPolicies={"scoring": {"version": "pir-server-work-v1"}})]},
    }
    audits = {k: [asdict(f) for f in rating.audit_yukon_manifest(v).findings] for k, v in samples.items()}
    controls = (_buttons("manifest", "ecdsafail shrincs recursion hermite pir", "ECDSAfail|SHRINCS|Recursion|Hermite|PIR")
                + _checks("fix", {"pareto": "Pareto", "panel": "Panel", "companion_axis": "Companion Axis",
                                  "exact_payload": "Exact Payload"})
                + '<p data-evidence>Evidence checklist · panel, companion axis and exact payload pending.</p>')
    art = '<text x="20" y="65">v1 · /description</text><path d="M20 88H490" stroke="#146075"/>'
    return ({"samples": samples, "audits": audits}, art, controls,
            "The score combines two costs. Can the circuit fit the available space?\n"
            + " · ".join(f["code"] for f in audits["ecdsafail"]) +
            "\nWhat still holds: the score alone cannot settle a width limit.")


def _claim() -> tuple[dict[str, Any], str, str, str]:
    goals = ["Truth without trust", "Real-world deployment fitness", "Cumulative, reusable science",
             "Honest attribution of progress"]
    stations = ["Proof", "Receiver Budget", "Pinned Interface", "Matched Controls"]
    controls = (_buttons("scenario", "sound unverified overbudget unpinned confounded")
                + _checks("claim-toggle", {"proof": "Missing verification", "budget": "Extra work (+6)",
                                           "interface": "Unpinned interface", "controls": "Unmatched controls"})
                + _slider("receiver-cap", "Receiver cap", 1, 12, 8))
    art = "".join(f'<text x="30" y="{50+i*65}">{i+1}. {title} ✓</text>'
                  for i, title in enumerate(stations))
    return {"goals": goals, "stations": stations}, art, controls, (
        "The packet passes all four checks and uses 6 of 8 units.\n"
        "ACCEPTED · 6 / 8 units\nWhat still holds: the claim covers this receiver and these rules.")


def _scaling() -> tuple[dict[str, Any], str, str, str]:
    controls = (_buttons("family", "pir fan batch", "PIR|Fan|Batch")
                + _slider("factor", "Factor", 1, 64, 1) + _slider("overhead", "Setup", 0, 2048, 0)
                + _slider("n1", "First cutoff", 16, 4096, 128) + _slider("n2", "Second cutoff", 16, 4096, 2048))
    art = ('<path d="M40 20V260H510M40 255L510 35" fill="none" stroke="#126476"/>'
           '<text x="52" y="45">log³₂ n versus n</text><text x="52" y="290">16 → 4096</text>')
    return {"domain": [16, 4096]}, art, controls, (
        "The cheaper method changes between the two sizes.\n"
        "INCOMPARABLE · panel_extension_splits · 343 vs 128, 1331 vs 2048\n"
        "What still holds: each comparison covers just the two sizes shown.")


def playground_html(kind: str) -> str:
    """Render a chapter lab with a readable offline snapshot."""
    if kind not in PLAYGROUND_KINDS:
        raise ValueError(kind)
    title, build = {
        "budget": ("Which offer fits your limits?", _budget),
        "claim": ("Can this receiver accept the claim?", _claim),
        "scaling": ("When does the cheaper method change?", _scaling),
        "loupe": ("Did rounding hide a difference?", _loupe),
        "waterfall": ("Which change saved the work?", _waterfall),
        "auditor": ("What does the score leave out?", _auditor),
    }[kind]
    config, art, controls, result = build()
    payload = escape(json.dumps({"kind": kind, "initial": result, "data": config}, ensure_ascii=False))
    stage = _svg(kind, title, art)
    hints = {
        "budget": "Drag the brass corner or use the sliders. Product and linear scores use only the first two costs.",
        "claim": "Change one promise or lower the receiver limit to locate the first failed check.",
        "scaling": "Drag the cutoffs to compare costs at two sizes. The first two curves cross at most once in this range. For k log₂³ n versus n, set the factor to 64 and overhead to zero. The crossover then falls between 262144 and 524288, beyond the sliders (16–4096).",
        "loupe": "Keep exact integer units or fractions for decisions. A rounded decimal printout can hide a gap.",
        "waterfall": "How much time does one short proof save when you verify a long history? Replay that history with every check enabled. Separate the effects of a better method, a larger cache and a faster build.",
        "auditor": "Choose a sample and mark the evidence you can supply. Open the source below to inspect the fields.",
    }
    extra = ""
    if kind == "waterfall":
        extra = '<details><summary>Count times price</summary>' + _svg("waterfall-area", "Count times price",
                      '<rect x="30" y="30" width="480" height="240" fill="#f3d9ac"/>'
                      '<rect x="30" y="150" width="240" height="120" fill="#146075"/>') + '</details>'
    if kind == "auditor":
        extra = '<details><summary>Inspect the manifest</summary><pre><code data-manifest-json>' + escape(json.dumps(config["samples"]["ecdsafail"], indent=2)) + '</code></pre></details>'
    return (f'<!--[SCOUT:VISUAL kind=interactive id=play-{kind} title={title}]-->'
            f'<section class="lab" data-playground="{kind}" id="play-{kind}" data-lab-config="{payload}">'
            f'<strong>{title}</strong><div class="lab-body"><div>{stage}<p>{hints[kind]}</p></div><div>{controls}'
            f'<button type="button" data-reset>Reset</button><output data-result aria-live="polite">{escape(result)}</output>'
            f'{extra}</div></div></section>')


LAB_STYLE: str = """
.atlas .lab{color:var(--theme-ink, #183640);background:var(--theme-wash, #f8faf6);
border-top:5px solid var(--theme-strip, #b67729);container-type:inline-size}
.lab>strong{font:700 1.5rem/1.3 system-ui}
.lab-body{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:1rem;margin-top:1rem}
.lab-body>div{min-width:0;overflow-wrap:anywhere}
.atlas .lab .lab-body svg{display:block;width:100%;min-width:0;height:auto;background:#fffdf6;
border:1px solid var(--theme-glow, #dbc699);border-radius:1rem;margin-bottom:.6rem;touch-action:pan-y}
.atlas .lab .lab-body svg [data-drag]{touch-action:none;cursor:crosshair}
.atlas .lab .lab-body svg[data-placing]{touch-action:none}
.lab details summary{cursor:pointer;font-weight:700;padding:.5rem}
.lab details summary:focus-visible{outline:3px solid currentColor}
.lab svg text{font:16px system-ui;fill:#173744}
.lab svg [data-index]{cursor:pointer}
.lab [data-candidates]{display:flex;flex-wrap:wrap}
.lab input[type=checkbox]{width:1.15rem;height:1.15rem}
.lab button{margin:.16rem;min-height:2.6rem}
.atlas .lab button[aria-pressed=true]{background:var(--theme-ink, #183640);color:white}
.lab [hidden]{display:none!important}
.lab [data-result]{display:block;white-space:pre-line;margin:.7rem 0;padding:.85rem;border-left:4px solid var(--theme-accent, #10576a)}
.lab input{accent-color:var(--theme-accent, #10576a)}
.lab label{display:flex;align-items:center;gap:.45rem;flex-wrap:wrap;padding:.32rem;font:600 .94rem system-ui}
.lab input[type=range]{flex:1;min-width:5rem}
.lab output{font-variant-numeric:tabular-nums;white-space:pre-line}
.lab label output{color:var(--theme-ink, #183640);background:var(--theme-num, #f8faf6);padding:.1rem .35rem}
.lab pre{max-height:22rem;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}
@container(max-width:48rem){.lab-body{grid-template-columns:1fr}}
@media print{.lab details>*{display:block}.lab details::details-content{content-visibility:visible}.lab-body{display:block}.lab pre{max-height:none}.lab button,.lab label{break-inside:avoid}}
"""
LAB_SCRIPT: str = r"""
(() => {
  "use strict";
  class Q {
    constructor(n, d = 1n) {
      n = BigInt(n);
      d = BigInt(d);
      if (!d) throw new RangeError("zero denominator");
      if (d < 0n) { n = -n; d = -d; }
      let a = n < 0n ? -n : n, b = d;
      while (b) [a,b] = [b,a%b];
      this.n = n/a;
      this.d = d/a;
      Object.freeze(this);
    }
    add(v) { return new Q(this.n*v.d+v.n*this.d,this.d*v.d); }
    sub(v) { return new Q(this.n*v.d-v.n*this.d,this.d*v.d); }
    mul(v) { return new Q(this.n*v.n,this.d*v.d); }
    div(v) { return new Q(this.n*v.d,this.d*v.n); }
    cmp(v) {
      const d = this.n * v.d - v.n * this.d;
      return d > 0n ? 1 : d < 0n ? -1 : 0;
    }
    toString() { return String(this.n)+(this.d === 1n ? "" : "/"+this.d); }
    pixel() {
      if (this.d > 10n**15n || this.n > 10n**15n || this.n < -(10n**15n)) {
        return Number((this.n * 1_000_000n) / this.d) / 1e6;
      }
      return Number(this.n) / Number(this.d);
    }
  }
  const q = value => new Q(...String(value).split("/"));
  function roundEvenGrid(n, spacing) {
    const {n:a,d:b} = n.div(spacing);
    const floor = a/b - (a%b < 0n ? 1n : 0n);
    const twice = 2n*(a-floor*b);
    return spacing.mul(q(twice > b || (twice === b && floor%2n) ? floor+1n : floor));
  }
  // The instruments share one fixed contract per comparison and minimize each coordinate.
  function compare(a,b) {
    const signs = a.map((v,i)=>v.cmp(b[i]));
    const up = signs.includes(1), down = signs.includes(-1);
    return up ? (down ? "INCOMPARABLE" : "DOMINATED") : (down ? "DOMINATES" : "EQUIVALENT");
  }
  function frontier(rows,limits) {
    const feasible = rows.filter(r=>r.every((v,i)=>v.cmp(limits[i])<=0));
    return feasible.filter(r=>!feasible.some(s=>compare(r,s)==="DOMINATED"));
  }
  const chebyshev = (x,t,z) => x.map((v,i)=>v.sub(z[i]).div(t[i].sub(z[i])))
    .reduce((a,b)=>a.cmp(b)>0?a:b);
  const linear = (x,w) => x.reduce((s,v,i)=>s.add(v.mul(w[i])),q(0));
  const product = (x,p) => x.reduce((s,v,i)=>s.mul(new Q(v.n**BigInt(p[i]),v.d**BigInt(p[i]))),q(1));
  const slack = (x,t) => t.sub(x).div(t);
  function attribute(states,target) {
    if (states[2].some((v,i)=>i!==target && v.cmp(states[3][i]))) throw new Error("off-target change");
    return states.slice(1).map((row,i)=>row.map((v,j)=>states[i][j].sub(v)));
  }

  function clientToSvgPoint(svg,event) {
    return new DOMPoint(event.clientX,event.clientY).matrixTransform(svg.getScreenCTM().inverse());
  }
  function bindPointerDrag(svg,start,move) {
    let active;
    svg.addEventListener("pointerdown",e=>{
      if (active || e.button!==0) return;
      const point = clientToSvgPoint(svg,e);
      const key = start(point,e.target);
      if (key == null) return;
      active = {id:e.pointerId,key};
      svg.setPointerCapture(e.pointerId);
      move(key,point);
    });
    svg.addEventListener("pointermove",e=>{
      if (active?.id===e.pointerId) move(active.key,clientToSvgPoint(svg,e));
    });
    svg.addEventListener("lostpointercapture",e=>{ if (active?.id===e.pointerId) active=null; });
  }
  const sea="#11667a", rust="#b34b27", gold="#b17b20", pale="#d6eae4";
  const clamp = (x,a,b)=>Math.max(a,Math.min(x,b));
  function draw(group) {
    group.replaceChildren();
    function node(tag,attrs,content="") {
      const item=document.createElementNS("http://www.w3.org/2000/svg",tag);
      for (const [k,v] of Object.entries(attrs)) item.setAttribute(k,String(v));
      item.textContent=content;
      group.append(item);
      return item;
    }
    return {
      line:(x1,y1,x2,y2,stroke=sea,width=2)=>node("line",{x1,y1,x2,y2,stroke,"stroke-width":width}),
      dot:(cx,cy,r,fill)=>node("circle",{cx,cy,r,fill}),
      rect:(x,y,width,height,fill)=>node("rect",{x,y,width,height,fill}),
      text:(x,y,value,anchor="middle")=>node("text",{x,y,"text-anchor":anchor},value),
      path:(points,stroke=sea,width=3)=>node("polyline",{points:points.map(p=>p.join(",")).join(" "),
        stroke,"stroke-width":width,fill:"none"})
    };
  }
  function budget(ui) {
    const {data,svg,num,one,all,selected,set,report}=ui;
    const axes=all("[data-axis]");
    let rows, limits, pick;
    const fits=(name,caps)=>rows[name].every((cost,j)=>cost<=caps[j]);
    function preset() {
      const [bounds,points]=data.presets[selected("preset")];
      limits=bounds;
      rows=structuredClone(points);
      one("[data-place-custom]").checked=false;
      one("[data-gamma-row]").hidden=bounds.length===2;
      axes.forEach((input,i)=>{
        const zoom=selected("preset")==="shrincs" && i<2;
        input.min=zoom ? bounds[i]-3 : 1;
        input.max=zoom ? bounds[i]+3 : i===2 ? 30 : 12;
        input.value=bounds[i]??3;
      });
      one("[data-receivers]").hidden=selected("preset")!=="balanced";
      one("[data-signature-note]").hidden=selected("preset")!=="shrincs";
      const offers=Object.keys(rows);
      pick=offers.find(name=>fits(name,bounds))??offers[0];
    }
    const max=i=>Number(axes[i].max);
    const min=i=>Number(axes[i].min);
    const base=i=>min(i)-1, span=i=>max(i)-base(i);
    const X=w=>45+450*(w-base(0))/span(0), Y=s=>270-250*(s-base(1))/span(1);
    bindPointerDrag(svg,(p,target)=>{
      if (Math.hypot(p.x-X(num("w")),p.y-Y(num("s")))<=12) return "corner";
      if (one("[data-place-custom]").checked) return "Custom";
      if (target.hasAttribute("data-index")) {
        pick=target.dataset.index;
        render();
        return null;
      }
      return null;
    },(key,p)=>{
      const pair=[clamp(base(0)+Math.round((p.x-45)*span(0)/450),min(0),max(0)),
                  clamp(base(1)+Math.round((270-p.y)*span(1)/250),min(1),max(1))];
      if (key==="Custom") {
        rows.Custom=limits.length===3?[...pair,num("gamma")]:pair;
        pick="Custom";
      } else pair.forEach((v,i)=>{axes[i].value=v;});
      render();
    });
    function render() {
      svg.toggleAttribute("data-placing",one("[data-place-custom]").checked);
      if (selected("preset")==="balanced") {
        set("receiver",axes.slice(0,2).map(input=>input.value).join("x"));
      }
      const caps=axes.slice(0,limits.length).map(a=>Number(a.value));
      const [w,s]=caps, weights=[q(num("tariff")),q(1)];
      const target=caps.map(q), names=Object.keys(rows), vectors=Object.values(rows).map(row=>row.map(q));
      const front=frontier(vectors,target);
      const g=draw(one("[data-plot]"));
      for (const [a,b,c] of Object.values(rows)) {
        if (c===undefined || c<=caps[2]) g.rect(X(a),20,495-X(a),Y(b)-20,"#c15b281c");
      }
      g.rect(45,Y(s),X(w)-45,270-Y(s),"#a9d8c944").setAttribute("data-box","");
      g.rect(45,Y(s),X(w)-45,270-Y(s),"none").setAttribute("stroke",sea);
      g.path([[45,20],[45,270],[495,270]]);
      g.text(270,297,"Checking work · "+w+"     Size · "+s);
      const stairs=[];
      let prior=20;
      // Project the feasible frontier onto W and S, retaining the best S at each W.
      const projected=[...front].sort((a,b)=>a[0].cmp(b[0]) || a[1].cmp(b[1]));
      for (const row of projected) {
        const x=X(row[0].pixel()), y=Y(row[1].pixel());
        if (y<=prior) continue;
        stairs.push([x,prior],[x,y]);
        prior=y;
      }
      if (stairs.length) g.path([...stairs,[495,prior]],sea,4);
      const lens=selected("lens");
      if (lens==="box") g.line(45,270,X(w),Y(s),gold,3);
      else {
        const curve=[];
        for (let i=1;i<=360;i++) {
          const a=base(0)+span(0)*i/360;
          const b=lens==="linear"?s+(w-a)*num("tariff"):w*s/a;
          if (b>=base(1) && b<=max(1)) curve.push([X(a),Y(b)]);
        }
        g.path(curve,gold);
      }
      const buttons=one("[data-candidates]");
      const focused=document.activeElement?.dataset.pick;
      buttons.replaceChildren();
      const lines=[], products=[], hidden=[];
      const fitting=names.filter(name=>fits(name,caps));
      names.forEach((name,i)=>{
        const [a,b,c]=rows[name], picked=name===pick;
        const button=document.createElement("button");
        button.type="button";
        button.dataset.pick=name;
        button.textContent=name+" ("+rows[name].join(", ")+")";
        button.setAttribute("aria-pressed",String(picked));
        buttons.append(button);
        if (c!==undefined && c>caps[2]) hidden.push(name+" is off the chart (loss "+c+", limit "+caps[2]+").");
        if (c===undefined || c<=caps[2]) {
          g.dot(X(a),Y(b),picked?10:7,front.includes(vectors[i])?sea:rust).setAttribute("data-index",name);
          g.text(X(a),Y(b)+(i%2?25:-14),name).setAttribute("data-index",name);
        }
        const v=vectors[i], pair=v.slice(0,2);
        const score=lens==="box"?chebyshev(v,target,v.map(()=>q(0))):
          lens==="linear"?linear(pair,weights):product(pair,[1,1]);
        lines.push(name+" "+score);
        products.push(a*b);
      });
      if (focused) buttons.querySelector("[aria-pressed=true]")?.focus({preventScroll:true});
      const handle=g.dot(X(w),Y(s),10,gold);
      handle.setAttribute("stroke","#563617");
      handle.setAttribute("data-drag","");
      const best=Math.min(...products);
      const winners=names.filter((name,j)=>products[j]===best);
      const winnerText=winners.join(" and ")+(winners.length>1?" tie for the lowest product at ":" has the lowest product at ")+best+". ";
      const fitText=fitting.length===1?"Only "+fitting[0]+" fits all limits with product "+products[names.indexOf(fitting[0])]+".":
        fitting.length?fitting.join(" and ")+" fit the limits.":"No offer fits the limits.";
      const i=names.indexOf(pick), v=vectors[i];
      const saved=names.filter((name,j)=>front.includes(vectors[j])).join(", ")||"empty";
      report(winnerText+fitText+(hidden.length?" "+hidden.join(" "):"")+
        "\nFrontier · "+saved+". "+(lens==="box"?"Chebyshev":lens)+" · "+lines.join(" · ")+
        "\nWhat still holds: each limit must pass separately."+
        "\n"+names[i]+" slack · "+v.map((x,j)=>slack(x,target[j])).join(", ")+"\n"+
        names.flatMap((k,j)=>i===j?[]:[compare(v,vectors[j])+" "+k]).join(" · "));
    }
    return key=>{
      if (key==="preset" || key==="reset") preset();
      if (key==="pick") pick=selected("pick");
      if (key==="receiver") {
        selected("receiver").split("x").forEach((value,i)=>{ axes[i].value=value; });
      }
      if (["placeCustom","axis","receiver"].includes(key) && one("[data-place-custom]").checked) {
        rows.Custom=axes.slice(0,limits.length).map(a=>Number(a.value));
        pick="Custom";
      }
      render();
    };
  }

  function claim({data,one,all,num,selected,report}) {
    const stations=data.stations;
    const flags=all("[data-claim-toggle]");
    return key=>{
      if (key==="scenario" || key==="reset") {
        const i=["sound","unverified","overbudget","unpinned","confounded"].indexOf(selected("scenario"));
        flags.forEach((f,j)=>{f.checked=j+1===i;});
        one("[data-receiver-cap]").value=8;
      }
      const cap=num("receiver-cap"), work=flags[1].checked?12:6;
      const faults=[flags[0].checked,work>cap,flags[2].checked,flags[3].checked];
      const g=draw(one("[data-plot]"));
      g.rect(0,260,540,50,pale);
      g.path([[16,260],[30,95],[60,95],[75,260],[16,260]],sea,5);
      g.rect(24,78,42,18,gold);
      g.path([[423,245],[504,245],[483,271],[444,271],[423,245]],sea,6);
      g.path([[460,239],[460,146],[500,235],[460,235]],rust);
      const stop=faults.indexOf(true);
      const destination=stop<0?3:stop;
      if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
        g.dot(105+119*destination,105+30*destination,6,gold).animate(
          [{transform:"translate("+(-119*destination-60)+"px,"+(-30*destination-15)+"px)"},{transform:"translate(0,0)"}],
          {duration:450,easing:"ease-out"});
      }
      stations.forEach((name,i)=>{
        const x=105+119*i, y=105+i*30;
        g.line(x-60,y-15,x,y,stop<0||i<=stop?sea:"#bbb");
        g.dot(x,y,13,faults[i]?rust:sea);
        g.text(x,32+i%2*28,(i+1)+" "+name);
        if (i===stop || (stop<0 && i===3)) g.rect(x-8,y-7,16,14,"#ffdc86");
      });
      report((stop<0?"The packet passes all four checks.":"The packet stops at "+stations[stop]+".")+
        "\n"+(stop<0?"ACCEPTED":"STOPPED")+" · "+work+" / "+cap+" units\n"+
        "What still holds: "+(stop<0?"the claim covers this receiver and these rules.":
        "the packet uses "+work+" units. These checks failed: "+stations.filter((label,i)=>faults[i]).join(", ")+".")+
        "\n"+data.goals.map((goal,i)=>(faults[i]?"✕ ":"✓ ")+goal).join("\n"));
    };
  }

  function scaling({one,num,selected,svg,report}) {
    const X=n=>40+460*(Math.log2(n)-4)/8;
    bindPointerDrag(svg,p=>{
      const first=Math.abs(X(num("n1"))-p.x), second=Math.abs(X(num("n2"))-p.x);
      return Math.min(first,second)<=12?(first<second?"n1":"n2"):null;
    },
      (key,p)=>{
        one("[data-"+key+"]").value=Math.round(2**(4+8*(p.x-40)/460));
        render();
      });
    function render() {
      const k=num("factor"), h=num("overhead"), a=num("n1"), b=num("n2");
      const family=selected("family");
      const curves=family==="pir"?[n=>k*Math.log2(n)**3+h,n=>n]:
        family==="fan"?[n=>128*k+h,n=>n,n=>n*n/128]:[n=>k+(512+h)/n,n=>4];
      const g=draw(one("[data-plot]"));
      const Y=v=>265-13*Math.log2(v);
      g.path([[40,18],[40,265],[505,265]]);
      const names=family==="pir"?["k log₂³ n + h","n"]:family==="fan"?["128k + h","n","n²/128"]:["k + (512+h)/n","4"];
      curves.forEach((f,i)=>{
        const color=[sea,rust,gold][i];
        g.path(Array.from({length:161},(_,j)=>[40+460*j/160,Y(f(2**(4+j/20)))]),color);
        const x=40+160*i;
        g.line(x,295,x+24,295,color,5);
        g.text(x+30,301,names[i],"start");
      });
      for (const n of [a,b]) {
        g.line(X(n),22,X(n),265,gold).setAttribute("data-drag","");
        g.text(X(n),18,n);
        curves.forEach(f=>g.dot(X(n),Y(f(n)),6,sea));
      }
      const pairs=curves.map(f=>[f(a),f(b)]);
      const minA=Math.min(...pairs.map(([x])=>x)), minB=Math.min(...pairs.map(([,y])=>y));
      const cheapestStays=pairs.some(([x,y])=>x===minA && y===minB);
      const split=pairs.some(([x,y],i)=>pairs.slice(i+1).some(([u,v])=>(x-u)*(y-v)<0));
      const tied=[0,1].some(j=>pairs.every(p=>p[j]===pairs[0][j]));
      const partial=pairs.some(([x,y],i)=>pairs.slice(i+1).some(([u,v])=>x===u || y===v));
      const crossings=[];
      for (let n=16;n<=4096;n++) {
        const gap=curves[0](n)-curves[1](n);
        if (!gap || (n<4096 && gap*(curves[0](n+1)-curves[1](n+1))<0)) {
          crossings.push(gap?n+"…"+(n+1):String(n));
          g.dot(X(n),Y(curves[1](n)),8,"none").setAttribute("stroke",rust);
        }
      }
      const reversal=cheapestStays?"The cheapest method stays the same, but two others swap places.":
        "The cheaper method changes between the two sizes.";
      const answer=a===b?"Both cutoffs select the same size. Move one to compare two sizes.":
        split?reversal+(partial?" At least one pair ties at a cutoff.":""):
        tied?"All methods tie at one or both cutoffs.":
        partial?"Some methods tie at a cutoff. No pair reverses order.":"The order holds at both cutoffs.";
      report(answer+"\n"+(a===b||tied?"SINGLE-POINT COLLAPSE · ":"")+
        (split?"INCOMPARABLE · panel_extension_splits":"No reversal observed")+
        "\n"+pairs.map((row,i)=>names[i]+" · "+row.map(v=>+v.toFixed(3)).join(" → ")).join("\n")+
        "\nWhat still holds: "+(a===b?"only the selected size was checked.":"the comparison covers these two sizes.")+"\nlimsup exponents · "+({pir:"0, 1",fan:"0, 1, 2",batch:"0, 0"})[family]+
        " · log axes, n = 16…4096. First pair crossover · "+(crossings.join(", ")||"none in range"));
    }
    return render;
  }
  function loupe({data,one,num,selected,report}) {
    return key=>{
      if (key==="issue") {
        one("[data-grid-step]").value=0;
        one("[data-nudge]").value=0;
      }
      const issue=selected("issue"), c=data[issue], ulp=q(c.step);
      const step=ulp.mul(new Q(2n**BigInt(num("grid-step")+13),8192n));
      const values=c.values.map(q);
      values[0]=values[0].add(ulp.mul(new Q(num("nudge"),16)));
      const snapped=values.map(v=>roundEvenGrid(v,step));
      const published=c.summary && !num("nudge") && !num("grid-step");
      const summary=published?[c.summary,c.summary]:snapped;
      const shown=selected("view")==="exact"?values:summary;
      const gap=values[0].sub(values[1]);
      const origin=roundEvenGrid(values[1],step);
      const span=Math.max(2,...values.map(v=>Math.abs(v.sub(origin).div(step).pixel())+1));
      const X=v=>270+220*v.sub(origin).div(step).pixel()/span;
      const g=draw(one("[data-plot]"));
      for (let i=-Math.floor(span);i<=span;i+=Math.max(1,Math.ceil(span/6))) {
        const center=origin.add(step.mul(q(i))), wall=X(center.add(step.div(q(2))));
        g.line(X(center),50,X(center),254,pale,4);
        g.line(wall,50,wall,254,gold).setAttribute("stroke-dasharray","4 6");
      }
      values.forEach((v,i)=>{
        const y=95+115*i, x=X(v), end=X(snapped[i]);
        g.line(22,y,516,y);
        g.text(22,y-33,(i?"B":"A")+" · second axis "+(issue==="tolerance"?"loss ":"")+c.axes[i],"start");
        g.dot(x,y,8,rust);
        g.line(x,y+21,end,y+21,gold,3);
        g.text(end,y+26,x>end?"◀":"▶");
        g.dot(end,y,5,sea);
        g.dot(X(selected("view")==="exact"?v:snapped[i]),y,13,"none").setAttribute("stroke",sea);
      });
      g.text(270,291,"Exact •   |   midpoint ⋮   |   grid •   |   ties to even");
      const relation=row=>compare([row[0],q(c.axes[0])],[row[1],q(c.axes[1])]);
      const exact=relation(values), grid=relation(snapped);
      g.text(270,29,"Exact "+exact+"    |    Grid "+grid);
      const theorem=gap.n===0n?"equal inputs":
        exact==="INCOMPARABLE"?(grid===exact?"tradeoff":"false_strict"):
        grid!==exact?"collision_tie":
        snapped[0].cmp(snapped[1])===0?"mono_pair":"reflect_lt on this pair";
      const story=theorem==="false_strict"?"Each candidate wins one exact comparison. Rounding hides that trade.":
        "Compare the exact costs and the rounded costs below.";
      const fixture=published?"\nPublished pair · "+relation([q(0),q(0)])+" (shared first coordinate)":"";
      report(story+"\nExact · "+exact+"\nGrid · "+grid+" · "+theorem+fixture+
        "\nA − B = "+gap+" · spacing "+step+"\n"+selected("view")+" · "+shown.join(" vs ")+
        "\nWhat still holds: decide from the original fractions.\nResiduals · "+values.map((v,i)=>v.sub(snapped[i])).join(", ")+
        (c.summary?"\nPublished fixture · "+c.summary+" (before nudging)":"\nBinary64 ULP · 8192"));
    };
  }

  function waterfall({data,one,num,set,selected,report}) {
    let reversed=false;
    return key=>{
      if (key==="reset") reversed=false;
      if (key==="order") reversed=!reversed;
      one("[data-order]").setAttribute("aria-pressed", String(reversed));
      if (key==="step") one("[data-stage]").value=selected("step");
      const stage=num("stage");
      set("step",String(stage));
      const levels=structuredClone(data.levels);
      levels[3][1]=num("companion-drift");
      const g=draw(one("[data-plot]")), stack=selected("chart")==="deltas";
      const names=["Baseline","Model","Structure","Target tuning","Realization"];
      g.rect(18+stage*102,12,96,270,"#f8eaca");
      g.line(258,85,362,85,gold,3).setAttribute("data-control","");
      levels.forEach((pair,i)=>{
        g.text(66+102*i,292,names[i]);
        pair.forEach((v,j)=>{
          const x=28+102*i+40*j, prev=i?levels[i-1][j]:v;
          const y=250-11*(stack?Math.max(prev,v):v);
          g.rect(x,y,34,11*(stack?Math.abs(prev-v):v),j?rust:sea);
          if (i) g.path([[x-28,250-11*prev],[x-3,250-11*prev],[x-3,250-11*v]],gold);
          g.text(x+17,y-5,stack && i?prev-v:v);
        });
      });
      let guard;
      try {
        const changes=attribute(levels.map(row=>row.map(q)),0);
        guard="off_target_zero ✓\nΔM + ΔA + Δθ₀ + ΔI · "+changes.map(row=>"("+row.join(",")+")").join(" + ");
      } catch (e) { guard=e.message+" · attribution blocked"; }
      const a=draw(one("#svg-waterfall-area [data-plot]")), n=num("count"), p=num("price");
      a.rect(30,30,480,240,"#f9dfae");
      a.rect(30,270-120*p,48*n,120*p,sea);
      a.rect(30,30,48*(reversed?10:n),120*(2-p),gold);
      a.rect(30+48*n,reversed?270-120*p:30,48*(10-n),120*(reversed?p:2),rust);
      const count=(10-n)*(reversed?p:2), price=(2-p)*(reversed?10:n);
      a.text(270,296,"Count (coral) · Price (gold) · Remaining "+n*p);
      one("[data-ledger]").textContent=(reversed?"Price":"Count")+" first · 10×2 → "+
        (reversed?"10×"+p:n+"×2")+" → "+n+"×"+p+". Count saves "+count+", price saves "+price+
        ". Corner "+(10-n)*(2-p)+" belongs to "+(reversed?"price":"count")+".";
      report((levels[3][1]===15?"The cost falls from 10 to 5. The other workload stays at 15 during tuning.":
        "The companion changed during tuning. We cannot isolate the effect on the target.")+
        "\n"+names[stage]+" · "+levels[stage].join(" and ")+" · "+guard+
        "\nWhat still holds: "+(levels[3][1]===15?"tuning saves one unit with the other workload fixed.":
        "the total saving is five units."));
    };
  }

  // Closed manifest editor. Compile finding text and ordering from the same Python auditor.
  function audit_yukon_manifest(manifest,catalog) {
    const {schemaVersion:v,name}=manifest;
    const tracks=v===1?[[manifest,"",name]]:v===2?manifest.tracks.map((t,i)=>[t,"/tracks/"+i,t.name]):
      [[manifest.indexedTracks.trackTemplate,"/indexedTracks/trackTemplate",manifest.indexedTracks.nameTemplate]];
    return tracks.flatMap(([t,root,track])=>{
      const axes=(t.objectives??[]).map(o=>o.name), desc=t.description??"";
      const codes=[];
      if (root==="" && t.mode!=="pareto") {
        const d=desc.toLowerCase();
        if (d.includes("qubit-toffoli product")) codes.push("PRODUCT_SCALAR");
        if (d.includes("adds a quantum elliptic curve point to a classical elliptic curve point")) {
          codes.push("SINGLE_POINT");
          if (codes.includes("PRODUCT_SCALAR") && !d.includes("depth")) codes.push("UNSCORED_DIMENSION");
        }
      }
      if (v===3) codes.push("INDEX_RANGE");
      if (name==="shrincspl.us" && track==="full") {
        codes.push("SINGLE_POINT");
        if (!axes.length && desc.includes("signature bytes") && !desc.includes("key bytes")) codes.push("KEY_UNSCORED");
      }
      if (desc.includes("breaking ties") && desc.includes("ceilings")) codes.push("CLIFF_RISK");
      if (name==="recursion-fast" && axes.join(",")==="score,prover_time_s,proof_size_bytes") {
        codes.push("VERIFIER_UNSCORED");
        if (desc.includes("their product")) codes.push("REDUNDANT_IF_EXACT");
      }
      if (t.hardware && axes.includes("prover_time_s")) codes.push("HARDWARE_TIME");
      if (axes.join(",")==="W,S,gamma" || axes.includes("prover_time_s") || axes.includes("probe_growth"))
        codes.push("PRECISION_RISK");
      if (axes.includes("probe_growth") && t.paretoPolicies?.scoring?.version==="pir-server-work-v1")
        codes.push("POLICY_CONTEXT");
      return codes.sort().map(code=>catalog.find(f=>f.track===track && f.code===code));
    });
  }
  function auditor({data,one,all,selected,report}) {
    return key=>{
      const id=selected("manifest"), item=structuredClone(data.samples[id]);
      const checks=all("[data-fix]");
      if (key==="manifest") checks.forEach(c=>{c.checked=false;});
      const scalar=id==="ecdsafail" || id==="shrincs";
      checks[0].disabled=!scalar;
      if (checks[0].checked && scalar) {
        const track=item.tracks?.[0]??item;
        track.mode="pareto";
        track.objectives=(id==="shrincs"?["signatureBytes","keyBytes"]:["qubits","toffoli"])
          .map(name=>({name,direction:"-"}));
      }
      const findings=audit_yukon_manifest(item,data.audits[id]);
      one("[data-manifest-json]").textContent=JSON.stringify(item,null,2);
      const g=draw(one("[data-plot]"));
      g.text(270,35,"Yukon v"+item.schemaVersion+" · "+item.name);
      const paths=[...new Set(findings.map(f=>f.path))];
      paths.forEach((path,i)=>{
        const y=76+i*32;
        g.line(20,y-25,20,y,rust);
        g.line(20,y,46,y,rust);
        g.dot(46,y,6,gold);
        g.text(62,y+5,path,"start");
      });
      g.text(270,282,findings.length+" findings · "+paths.length+" pointers");
      one("[data-evidence]").textContent="Evidence only · "+checks.slice(1).map(c=>
        c.dataset.fix.replaceAll("_"," ")+(c.checked?" marked supplied":" pending")).join(" · ");
      const width=findings.some(f=>f.code==="PRODUCT_SCALAR");
      const codes=findings.map(f=>f.code).join(" · ")||"No matching heuristic";
      const pareto=id==="ecdsafail" && checks[0].checked;
      report((width?"The score combines two costs. Can the circuit fit the available space?":
        findings.length?"Review the flagged fields before choosing a winner.":"The sample clears these checks.")+
        "\n"+codes+"\nWhat still holds: "+(width?"the score alone cannot settle a width limit.":
        pareto?"Check workload coverage and circuit depth separately.":
        "a manifest describes the rules. Measurements need separate evidence.")+
        "\n"+findings.map(f=>f.track+" · "+f.path+" · "+f.detail).join("\n"));
    };
  }

  const controllers={budget,claim,scaling,loupe,waterfall,auditor};
  function mount(root,controller) {
    const one = s=>root.querySelector(s), all=s=>Array.from(root.querySelectorAll(s));
    const selected=k=>one("[data-"+k+"][aria-pressed=true]")?.dataset[k];
    function set(k,value) {
      for (const b of all("button[data-"+k+"]")) b.setAttribute("aria-pressed",String(b.dataset[k]===value));
    }
    const inputs=all("input"), buttons=all("button[aria-pressed=true]");
    function restoreDefaults() {
      inputs.forEach(input=>{input.value=input.defaultValue; input.checked=input.defaultChecked;});
      for (const button of buttons) {
        const key=Object.keys(button.dataset)[0];
        set(key,button.dataset[key]);
      }
    }
    const config=JSON.parse(root.dataset.labConfig);
    let initial=true;
    const render=controller({one,all,selected,set,svg:one("svg"),data:config.data,
      num:k=>Number(one("[data-axis='"+k+"']")?.value??one("[data-"+k+"]").value),
      report:value=>{
        one("[data-result]").textContent=initial?config.initial:value;
        initial=false;
        for (const input of inputs) {
          const output = input.closest("label")?.querySelector("output");
          if (output) output.textContent=input.value;
        }
      }});
    root.addEventListener("click",event=>{
      const button=event.target.closest("button");
      if (!button || !root.contains(button)) return;
      const key=Object.keys(button.dataset)[0];
      if (key==="reset") restoreDefaults();
      else if (button.hasAttribute("aria-pressed")) set(key,button.dataset[key]);
      initial=key==="reset";
      render(key);
    });
    root.addEventListener("input",e=>{
      const key=Object.keys(e.target.dataset)[0];
      render(key);
    });
    restoreDefaults();
    render("reset");
  }
  const openedForPrint=[];
  window.addEventListener("beforeprint",()=>{
    for (const panel of document.querySelectorAll(".lab details:not([open])")) {
      openedForPrint.push(panel);
      panel.open=true;
    }
  });
  window.addEventListener("afterprint",()=>{
    for (const panel of openedForPrint) panel.open=false;
    openedForPrint.length=0;
  });
  for (const [kind,controller] of Object.entries(controllers)) {
    document.querySelectorAll('[data-playground="'+kind+'"]').forEach(root=>mount(root,controller));
  }
})();
"""
