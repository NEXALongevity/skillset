#!/usr/bin/env python3
"""Build the static site in docs/ (served by GitHub Pages at skills.nxlongevity.com).

Usage: python scripts/build_site.py
Requires: pyyaml, markdown
"""
import collections
import datetime
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n_data import GUIDE_COUNTRIES, LINKEDIN_URL, LOCAL_GUIDANCE, UI_I18N
from trace_data import TRACE_CASES

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
REPO = "https://github.com/NEXALongevity/skillset"
RAW_REPO = "https://raw.githubusercontent.com/NEXALongevity/skillset/main"
SITE_URL = "https://skills.nxlongevity.com"
# The catalog release and MCP server have independent version histories.
VERSION = "v" + json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
MCP_VERSION = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))["version"]
MCP_URL = "https://mcp.nxlongevity.com/mcp"

STAGES = [
    ("learn", "01", "了解", "Learn"),
    ("assess", "02", "评估", "Assess"),
    ("match", "03", "匹配", "Match"),
    ("travel", "04", "就医", "Travel"),
    ("recover", "05", "康复", "Recover"),
]
CROSS = ("cross-cutting", "∞", "全程", "Always on")
STAGE_INFO = {s[0]: s for s in STAGES + [CROSS]}

# 7 Core Specialties + 1 Rotatable Featured Spotlight (8 Centers of Excellence)
SPOTLIGHT_DIRECTION = "hematology"
SPOTLIGHT_LABEL = "阶段重点 · Seasonal Spotlight"

DIRECTIONS = [
    ("oncology", "肿瘤专科", "Oncology", "复旦 2023 · 肿瘤学"),
    ("cardio-cerebrovascular", "心脑血管专科", "Cardio & Cerebrovascular", "复旦 2023 · 心血管病"),
    ("reproductive", "生殖医学", "Reproductive Medicine", "复旦 2023 · 生殖医学"),
    ("checkup-longevity", "体检与长寿医学", "Check-ups & Longevity", "复旦 2023 · 健康管理"),
    ("orthopedics", "骨科与运动医学", "Orthopedics & Sports Medicine", "复旦 2023 · 骨科"),
    ("aesthetics", "医疗美容与整形", "Medical Aesthetics", "复旦 2023 · 整形外科"),
    ("tcm", "中医·整合与生活方式医学", "Integrative & Lifestyle Medicine (TCM)", "国家中医药局 2025 · 首批 11 家双中心"),
    ("hematology", "血液病专科", "Hematology (Spotlight)", "复旦 2023 · 血液学"),
]

ICON = {  # 24px stroke icons
    "china-healthcare-guide": '<path d="M3 21h18M5 21V8l7-5 7 5v13M9 21v-6h6v6M12 8v4M10 10h4"/>',
    "hospital-search": '<circle cx="10" cy="10" r="7"/><path d="M10 7v6M7 10h6M15 15l6 6"/>',
    "hospital-profile": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M12 6v6M9 9h6M8 15h8M8 18h5"/>',
    "specialty-search": '<circle cx="12" cy="6" r="3"/><path d="M12 9v4M5 17v-4h14v4M12 13v4"/><circle cx="5" cy="19" r="2"/><circle cx="12" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>',
    "medical-terminology": '<path d="M12 6C9 4 6 4 2 5v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1v14M5 9h4M5 13h4M15 9h4M15 13h4"/>',
    "hospital-lookup": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5M11 8v6M8 11h6"/>',
    "medical-record-summary": '<path d="M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6"/>',
    "needs-assessment": '<path d="M4 12h4l2-6 4 12 2-6h4"/>',
    "doctor-matching": '<circle cx="7" cy="7" r="3"/><circle cx="17" cy="17" r="3"/><path d="M10 7h4a3 3 0 0 1 3 3v4M7 10v4a3 3 0 0 0 3 3h4"/>',
    "visa-itinerary": '<path d="M2 16l20-8-4 10-6-3-3 4v-5z"/>',
    "multilingual-communication": '<path d="M4 5h8M8 3v2M6 5c0 4 3 7 6 8M10 5c0 3-3 7-6 8M13 21l4-9 4 9M14.5 18h5"/>',
    "compliance-check": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "visa-entry-policy": '<rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M9 16h6"/>',
    "cost-estimate": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M8 15h2M12 15h2M8 18h8"/>',
    "appointment-booking": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"/>',
    "china-payment-readiness": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    "payment-insurance-claims": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    "medical-record-translation": '<path d="M7 3h7l5 5v13H7zM14 3v5h5"/><path d="M9 13h3M10.5 12v1M10 13c0 2 1 3 2 3M15 17l1.5-4 1.5 4"/>',
    "second-opinion-prep": '<circle cx="9" cy="9" r="5"/><circle cx="15" cy="15" r="5"/>',
    "china-practical-guide": '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "credential-verification": '<circle cx="12" cy="9" r="6"/><path d="m9 9 2 2 4-4M8.5 14 7 21l5-3 5 3-1.5-7"/>',
    "checkup-report-explainer": '<path d="M5 3h14v18H5z"/><path d="M8 8h8M8 12h3M8 16h5M14 13l1.5 1.5L18 12"/>',
    "chronic-care-followup": '<path d="M3 12h4l2-5 3 10 2-5h7"/><circle cx="19" cy="5" r="2"/>',
    "nutrition-exercise": '<path d="M12 21c-4 0-7-3-7-7 0-5 4-9 7-11 3 2 7 6 7 11 0 4-3 7-7 7z"/><path d="M12 21V10"/>',
    "longevity-bioage": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="6"/><path d="M12 9v3l2 2"/>',
    "drug-supplement-interactions": '<rect x="3" y="9" width="11" height="6" rx="3" transform="rotate(-45 8.5 12)"/><circle cx="17" cy="17" r="4"/><path d="M14.2 19.8l5.6-5.6"/>',
    "tcm-constitution": '<circle cx="12" cy="12" r="9"/><path d="M12 3a4.5 4.5 0 0 1 0 9 4.5 4.5 0 0 0 0 9"/><circle cx="12" cy="7.5" r="1"/><circle cx="12" cy="16.5" r="1"/>',
    "tcm-wellness-destinations": '<path d="M3 20l6-10 4 6 3-4 5 8z"/><circle cx="17" cy="6" r="2"/>',
    "aesthetics-compare-verify": '<path d="M12 3l2.5 5.5L20 9l-4 4 1 6-5-3-5 3 1-6-4-4 5.5-.5z"/>',
    "quote-builder": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "multilingual-scripts": '<path d="M4 5h11v8H8l-4 3z"/><path d="M15 9h5v8l-3-2h-6v-2"/>',
    "contract-risk-check": '<path d="M7 3h7l5 5v13H7zM14 3v5h5"/><path d="M12 12v3M12 17.5v.5"/>',
    "partner-hospital-due-diligence": '<path d="M3 21h18M5 21V7h9v14M14 11h5v10M8 10h3M8 14h3"/><circle cx="17" cy="5" r="2.5"/>',
    "post-op-recovery-itinerary": '<path d="M4 18h16M6 18V9h4l3 4h5v5"/><circle cx="8" cy="6" r="2"/>',
    "return-followup-handover": '<path d="M4 12h12M12 8l4 4-4 4M20 4v16"/>',
    "family-companion-guide": '<circle cx="8" cy="7" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 21v-2a5 5 0 0 1 10 0v2M14 21v-1.5a3.5 3.5 0 0 1 7 0V21"/>',
    "treatment-comparison": '<path d="M12 3v18M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>',
    "teleconsult-coordination": '<rect x="2" y="6" width="14" height="12" rx="2"/><path d="m16 10 6-3v10l-6-3"/>',
    "case-review": '<path d="M4 4h16v16H4z"/><path d="M8 9h8M8 13h8M8 17h4"/>',
}

CSS = r"""
:root{
  --bg:#05070d;--bg2:#0a0f1c;--panel:rgba(255,255,255,.035);--panel-b:rgba(255,255,255,.08);
  --fg:#eef2fb;--muted:#8d97ad;--dim:#5b6478;
  --navy:#1d4f91;--blue:#3d8bff;--teal:#2ee6c8;--violet:#9b7bff;--pink:#ff7ac6;
  --grad:linear-gradient(100deg,#3d8bff 0%,#2ee6c8 38%,#9b7bff 72%,#ff7ac6 100%);
  --mono:ui-monospace,"SF Mono","JetBrains Mono",Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 var(--sans);-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit}
::selection{background:rgba(46,230,200,.3)}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
@media(max-width:600px){.wrap{padding:0 16px}}
.mono{font-family:var(--mono)}
.grad{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}

/* nav */
.nav{position:fixed;inset:0 0 auto;z-index:50;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);background:rgba(5,7,13,.68);border-bottom:1px solid var(--panel-b)}
.nav .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;height:64px}
.logo{display:inline-flex;align-items:center;gap:11px;text-decoration:none;flex:none}
.logo-mark{width:34px;height:34px;display:block;flex:none;filter:drop-shadow(0 4px 14px rgba(46,230,200,.24));transition:transform .28s cubic-bezier(.2,.8,.2,1),filter .28s}
.logo:hover .logo-mark{transform:translateY(-1px) scale(1.04);filter:drop-shadow(0 6px 20px rgba(46,230,200,.48))}
.logo-text{display:inline-flex;align-items:center;gap:8px}
.logo-word{font-weight:800;letter-spacing:.18em;font-size:15.5px;background:linear-gradient(180deg,#ffffff 0%,#c7d7f5 100%);-webkit-background-clip:text;background-clip:text;color:transparent;line-height:1}
.logo-pill{font:600 10px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--teal);padding:4px 7px;border-radius:999px;border:1px solid rgba(46,230,200,.3);background:rgba(46,230,200,.07)}
.nav nav{display:flex;gap:18px;align-items:center;font-size:13.5px;white-space:nowrap}
.nav nav a{text-decoration:none;color:var(--muted);transition:color .2s}.nav nav a:hover{color:var(--fg)}
.gh{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--panel-b);padding:6px 12px;border-radius:999px;color:var(--fg)!important;font-size:13px}
.gh:hover{border-color:var(--teal)}
@media(max-width:920px){.nav nav{gap:12px}.logo-pill{display:none}}
@media(max-width:760px){.nav nav a:not(.gh){display:none}}

/* hero */
.hero{position:relative;display:flex;align-items:center;padding:clamp(104px,10vw,152px) 0 clamp(40px,5vw,76px);overflow:hidden}
#ribbons{position:absolute;inset:0;width:100%;height:100%;opacity:.56}
.hero::before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:56px 56px;mask-image:radial-gradient(ellipse 80% 70% at 50% 40%,#000 30%,transparent 80%);-webkit-mask-image:radial-gradient(ellipse 80% 70% at 50% 40%,#000 30%,transparent 80%)}
.hero::after{content:"";position:absolute;inset:auto 0 0;height:200px;background:linear-gradient(transparent,var(--bg))}
.hero .wrap{position:relative;z-index:2;width:100%}
.eyebrow{display:inline-flex;align-items:center;gap:10px;font:12px/1.5 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--teal)}
.dot{flex:none;width:7px;height:7px;border-radius:50%;background:var(--teal);box-shadow:0 0 12px var(--teal);animation:pulse 2s infinite}
@keyframes pulse{50%{opacity:.35}}
.hero h1{font-size:clamp(36px,7vw,88px);line-height:1.09;letter-spacing:-.035em;margin:22px 0;font-weight:700}
.hero h1,h2.title,.band h2,.stat span{text-wrap:balance}
.hero h1:lang(zh),.hero h1:lang(ar){line-height:1.25;letter-spacing:normal}
.hero h1,h2.title,.stat,.card .go,.pg-vis{overflow-wrap:anywhere}
.hero p,.block p,.dir ol li,footer .disc{text-wrap:pretty}
.block[id],#trace,#playground,#roadmap{scroll-margin-top:80px}
.lead{font-size:clamp(16px,1.6vw,19px);color:#b1bccf;margin:0}
.lead b{color:var(--fg);font-weight:600}
.cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:30px}
.cta .btn{justify-content:center;text-align:center;text-wrap:balance}
@media(max-width:760px){
  .cta{display:grid;grid-template-columns:1fr;gap:10px;margin-top:24px}
  .cta .btn{padding:11px 14px}
}
.btn{display:inline-flex;align-items:center;gap:10px;padding:14px 24px;border-radius:12px;text-decoration:none;font-weight:600;font-size:15px;transition:transform .2s,box-shadow .2s}
.btn.primary{background:var(--grad);color:#05070d;box-shadow:0 10px 40px -10px rgba(46,230,200,.5)}
.btn.primary:hover{transform:translateY(-2px);box-shadow:0 16px 50px -10px rgba(46,230,200,.7)}
.btn.ghost{border:1px solid var(--panel-b);background:var(--panel)}
.btn.ghost:hover{border-color:rgba(255,255,255,.25)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;margin-top:clamp(32px,4vw,56px);background:var(--panel-b);border:1px solid var(--panel-b);border-radius:16px;overflow:hidden}
.stat{background:rgba(5,7,13,.75);padding:20px 22px;backdrop-filter:blur(6px)}
.stat b{display:block;font:600 clamp(26px,3vw,34px)/1.2 var(--mono);letter-spacing:-.02em}
.stat span{display:block;margin-top:4px;font-size:13px;line-height:1.45;color:var(--muted)}
@media(max-width:760px){.stats{grid-template-columns:repeat(2,1fr)}.stat{padding:14px}}

/* sections */
section.block{padding:clamp(40px,5vw,76px) 0;position:relative}
.kicker{font:12px/1.5 var(--mono);letter-spacing:.16em;color:var(--teal);text-transform:uppercase;margin-bottom:18px}
.kicker::before{content:"// ";color:var(--dim)}
h2.title{font-size:clamp(30px,4.4vw,54px);line-height:1.1;letter-spacing:-.025em;margin:0 0 18px;font-weight:700}
.sub{color:var(--muted);margin:0 0 clamp(24px,3vw,40px);font-size:17px}

/* pipeline */
.pipe{position:relative;display:grid;grid-template-columns:repeat(5,1fr);gap:16px}
.pipe::before{content:"";position:absolute;top:27px;left:5%;right:5%;height:1px;background:linear-gradient(90deg,transparent,var(--blue),var(--teal),var(--violet),transparent);opacity:.6}
.stage{position:relative}
.node{width:56px;height:56px;border-radius:16px;display:grid;place-items:center;font:600 14px var(--mono);background:var(--bg2);border:1px solid var(--panel-b);position:relative;z-index:1;margin-bottom:18px}
.stage.on .node{border-color:transparent;background:linear-gradient(var(--bg2),var(--bg2)) padding-box,var(--grad) border-box;border:1px solid transparent;box-shadow:0 0 30px -6px rgba(46,230,200,.45)}
.stage h3{margin:0;font-size:20px}.stage h3 small{font:12px var(--mono);color:var(--muted);margin-left:8px;letter-spacing:.06em}
.stage.off{opacity:.45}
.chips{display:flex;flex-direction:column;gap:8px;margin-top:14px}
.chip{display:block;font-size:13px;text-decoration:none;padding:8px 12px;border-radius:10px;background:var(--panel);border:1px solid var(--panel-b);transition:border-color .2s,transform .2s}
.chip:hover{border-color:var(--teal);transform:translateX(3px)}
.chip.soon{color:var(--dim);border-style:dashed}
.always{margin-top:28px;display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding:18px 20px;border-radius:16px;border:1px solid var(--panel-b);background:linear-gradient(90deg,rgba(61,139,255,.06),rgba(155,123,255,.06))}
.always .lbl{font:12px var(--mono);color:var(--violet);letter-spacing:.12em;text-transform:uppercase}
@media(max-width:860px){.pipe{grid-template-columns:1fr 1fr}.pipe::before{display:none}}
@media(max-width:520px){.pipe{grid-template-columns:1fr}}

/* skill cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.card{position:relative;display:flex;flex-direction:column;padding:26px;border-radius:20px;background:var(--panel);border:1px solid var(--panel-b);text-decoration:none;overflow:hidden;transition:transform .3s,border-color .3s}
.card::before{content:"";position:absolute;inset:0;background:radial-gradient(400px circle at var(--mx,50%) var(--my,0%),rgba(46,230,200,.12),transparent 40%);opacity:0;transition:opacity .3s}
.card:hover{transform:translateY(-4px);border-color:rgba(46,230,200,.35)}.card:hover::before{opacity:1}
.card svg{width:26px;height:26px;stroke:url(#g);fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.card .meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:22px}
.tag{font:11px var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);border:1px solid var(--panel-b);padding:4px 8px;border-radius:6px}
.card h3{margin:0 0 4px;font-size:19px}
.card .en{font:12px var(--mono);color:var(--dim);margin-bottom:12px}
.card p{margin:0 0 20px;color:var(--muted);font-size:14px;line-height:1.65}
.card .go{direction:ltr;margin-top:auto;font:12px var(--mono);color:var(--teal)}

/* terminal */
.split{display:grid;grid-template-columns:1fr 1.15fr;gap:56px;align-items:center}
@media(max-width:900px){.split{grid-template-columns:1fr}}
.term{border-radius:18px;border:1px solid var(--panel-b);background:#070b14;box-shadow:0 40px 120px -40px rgba(61,139,255,.35);overflow:hidden;font:13.5px/1.85 var(--mono)}
.term .bar{display:flex;gap:7px;align-items:center;padding:12px 16px;border-bottom:1px solid var(--panel-b);background:rgba(255,255,255,.02)}
.term .bar i{width:11px;height:11px;border-radius:50%;background:#2a3244}
.term .bar span{margin-left:10px;color:var(--dim);font-size:12px}
.term pre{margin:0;padding:22px 22px 26px;direction:ltr;white-space:pre-wrap;overflow-wrap:anywhere}
.c-dim{color:var(--dim)}.c-t{color:var(--teal)}.c-b{color:var(--blue)}.c-v{color:var(--violet)}.c-p{color:var(--pink)}.c-w{color:var(--fg)}
.cursor{display:inline-block;width:8px;height:16px;background:var(--teal);vertical-align:-3px;animation:pulse 1s steps(1) infinite}
.steps{list-style:none;padding:0;margin:0;counter-reset:s}
.steps li{counter-increment:s;padding:0 0 26px 52px;position:relative;color:var(--muted)}
.steps li::before{content:"0" counter(s);position:absolute;left:0;top:0;font:600 13px var(--mono);color:var(--teal);border:1px solid rgba(46,230,200,.3);border-radius:8px;width:36px;height:28px;display:grid;place-items:center}
.steps b{display:block;color:var(--fg);font-size:17px;margin-bottom:2px}
.steps code{font:13px var(--mono);color:var(--fg);background:var(--panel);border:1px solid var(--panel-b);padding:2px 6px;border-radius:6px}

/* data */
.data{display:grid;grid-template-columns:1.4fr 1fr;gap:20px}
@media(max-width:900px){.data{grid-template-columns:1fr}}
.dirs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(230px,100%),1fr));gap:12px}
.dir{padding:20px;border-radius:16px;background:var(--panel);border:1px solid var(--panel-b)}
.dir .top{display:flex;justify-content:space-between;align-items:baseline}
.dir h4{margin:0;font-size:17px}.dir .n{font:600 26px var(--mono)}
.dir .en{font:11px var(--mono);color:var(--dim);letter-spacing:.06em;text-transform:uppercase}
.dir ol{margin:14px 0 0;padding:0;list-style:none;font-size:13px;color:var(--muted)}
.dir ol li{display:flex;gap:10px;padding:3px 0;text-spacing-trim:space-all}
.dir ol li span{font-family:var(--mono);color:var(--dim);width:18px;flex:none}
.dir details{margin-top:6px;font-size:13px;color:var(--muted)}
.dir summary{cursor:pointer;font:12px var(--mono);color:var(--teal);list-style:none}
.dir.soon{border-style:dashed;opacity:.6}
.panel{align-self:start;padding:26px;border-radius:20px;background:var(--panel);border:1px solid var(--panel-b)}
.panel h4{margin:0 0 4px;font-size:17px}.panel .sm{color:var(--muted);font-size:13px;margin-bottom:20px}
.bars{display:flex;flex-direction:column;gap:9px}
.bar-row{display:grid;grid-template-columns:52px 1fr 26px;gap:12px;align-items:center;font-size:13px}
.bar-row .track{height:8px;border-radius:99px;background:rgba(255,255,255,.05);overflow:hidden}
.bar-row .fill{height:100%;border-radius:99px;background:var(--grad);transform-origin:left;transform:scaleX(0);transition:transform 1.2s cubic-bezier(.2,.8,.2,1)}
.in .bar-row .fill{transform:scaleX(1)}
.bar-row .v{font-family:var(--mono);color:var(--muted);text-align:right}
.src{margin-top:22px;font-size:12px;color:var(--dim);line-height:1.6}
.src a{color:var(--muted)}

/* principles */
.prin{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
@media(max-width:900px){.prin{grid-template-columns:1fr 1fr}}@media(max-width:520px){.prin{grid-template-columns:1fr}}
.prin>div{padding:26px;border-radius:18px;border:1px solid var(--panel-b);background:var(--panel)}
.prin .k{font:600 13px var(--mono);color:var(--violet);margin-bottom:14px}
.prin h4{margin:0 0 8px;font-size:18px}.prin p{margin:0;font-size:14px;color:var(--muted)}

/* roadmap */
.road{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:760px){.road{grid-template-columns:1fr}}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 26px}
.filters button{font:12px var(--mono);letter-spacing:.03em;color:var(--muted);background:var(--panel);border:1px solid var(--panel-b);padding:8px 12px;border-radius:999px;cursor:pointer}
.filters button.on,.filters button:hover{color:var(--fg);border-color:var(--teal)}
.card.hide{display:none}
.badge{font:10px var(--mono);letter-spacing:.1em;color:#05070d;background:var(--grad);padding:3px 7px;border-radius:6px;margin-left:6px}
.mcps{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:40px}
@media(max-width:860px){.mcps{grid-template-columns:1fr}}
.mcp{padding:26px;border-radius:20px;background:var(--panel);border:1px solid var(--panel-b);display:flex;flex-direction:column;min-width:0}
.mcp .k{font:11px var(--mono);letter-spacing:.12em;color:var(--teal)}
.mcp h4{margin:10px 0 6px;font-size:20px}.mcp p{color:var(--muted);font-size:14px;line-height:1.65;margin:0 0 14px;flex:1}
.mcp code{display:block;font:12px var(--mono);color:var(--fg);background:#070b14;border:1px solid var(--panel-b);border-radius:10px;padding:10px 12px}
.mcp ul{margin:0 0 14px;padding:0;list-style:none;font:12.5px var(--mono);color:var(--muted)}.mcp li{padding:3px 0}.mcp li::before{content:"→ ";color:var(--violet)}
.road.three{grid-template-columns:repeat(3,1fr)}@media(max-width:900px){.road.three{grid-template-columns:1fr}}
.ver{padding:30px;border-radius:20px;border:1px solid var(--panel-b);background:var(--panel)}
.ver.now{background:linear-gradient(var(--bg2),var(--bg2)) padding-box,var(--grad) border-box;border:1px solid transparent}
.ver .v{font:600 30px var(--mono)}.ver .st{font:12px var(--mono);color:var(--teal);letter-spacing:.1em;text-transform:uppercase;margin-left:10px}
.ver ul{margin:18px 0 0;padding:0;list-style:none;color:var(--muted);font-size:15px}
.ver li{padding:6px 0 6px 26px;position:relative}.ver li::before{content:"▸";position:absolute;left:4px;color:var(--teal)}
.ver:not(.now) li::before{content:"○";color:var(--dim)}

/* cta band + footer */
.band{margin:0 auto;padding:72px 48px;border-radius:28px;text-align:center;position:relative;overflow:hidden;border:1px solid var(--panel-b);background:radial-gradient(800px 300px at 50% 0%,rgba(61,139,255,.25),transparent),radial-gradient(600px 300px at 80% 100%,rgba(155,123,255,.2),transparent),var(--bg2)}
.band h2{line-height:1.2;font-size:clamp(28px,4vw,46px);margin:0 0 14px;letter-spacing:-.02em}
.band p{color:var(--muted);margin:0 auto 28px}
.band p:last-child{margin-bottom:0}
.band .cta{justify-content:center;margin:0}
@media(max-width:600px){.band{padding:48px 20px}}
footer{padding:64px 0 48px;color:var(--dim);font-size:13px}
footer .row{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap;border-top:1px solid var(--panel-b);padding-top:32px}
footer a{color:var(--muted)}
.disc{flex:1 1 420px;line-height:1.7}

/* reveal */
.rv{opacity:0;transform:translateY(24px);transition:opacity .8s,transform .8s}
.rv.in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none}.dot,.cursor{animation:none}html{scroll-behavior:auto}}

/* skill detail page */
.doc-hero{padding:130px 0 48px;border-bottom:1px solid var(--panel-b);position:relative;overflow:hidden}
.doc-hero::before{content:"";position:absolute;inset:0;background:radial-gradient(700px 300px at 20% 0%,rgba(61,139,255,.18),transparent),radial-gradient(500px 260px at 90% 20%,rgba(155,123,255,.14),transparent)}
.doc-hero .wrap{position:relative}
.crumb{font:12px var(--mono);color:var(--dim);margin-bottom:22px}.crumb a{color:var(--muted);text-decoration:none}
.doc-hero h1{font-size:clamp(32px,5vw,56px);line-height:1.1;letter-spacing:-.025em;margin:0 0 10px}
.doc-hero .en{font:14px var(--mono);color:var(--muted)}
.doc-hero .desc{max-width:720px;color:var(--muted);margin-top:18px}
.doc{display:grid;grid-template-columns:240px 1fr;gap:56px;padding:56px 0 40px}
@media(max-width:900px){.doc{grid-template-columns:1fr;gap:24px}}
.side{position:sticky;top:90px;align-self:start;display:flex;flex-direction:column;gap:14px}
@media(max-width:900px){.side{position:static}}
.kv{padding:16px;border-radius:14px;border:1px solid var(--panel-b);background:var(--panel);font-size:13px}
.kv div{display:flex;justify-content:space-between;padding:5px 0;gap:10px}.kv span{color:var(--dim);font-family:var(--mono);font-size:12px}
.kv .pend{color:#ffb86b}
.prose{min-width:0}
.prose h1{display:none}
.prose h2{font-size:22px;margin:44px 0 14px;padding-top:4px;letter-spacing:-.01em}
.prose h2:first-of-type{margin-top:0}
.prose p,.prose li{color:#c5ccdb}.prose strong{color:var(--fg)}
.prose a{color:var(--teal)}
.prose table{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 18px;display:block;overflow-x:auto}
.prose th,.prose td{border-bottom:1px solid var(--panel-b);padding:10px 12px;text-align:left;vertical-align:top}
.prose th{font:12px var(--mono);color:var(--muted);letter-spacing:.05em}
.prose pre{background:#070b14;border:1px solid var(--panel-b);border-radius:14px;padding:18px;overflow-x:auto;font:13px/1.75 var(--mono);color:#cfd6e6}
.prose code{font:.9em var(--mono);background:var(--panel);border:1px solid var(--panel-b);padding:1px 6px;border-radius:6px}
.prose pre code{background:none;border:0;padding:0}
.prose hr{border:0;border-top:1px solid var(--panel-b);margin:36px 0}
.prose blockquote{margin:0 0 16px;padding:10px 16px;border-left:2px solid var(--violet);color:var(--muted);background:var(--panel);border-radius:0 10px 10px 0}
.ex{margin-top:16px;border:1px solid var(--panel-b);border-radius:16px;background:var(--panel)}
.ex summary{cursor:pointer;padding:16px 20px;font-weight:600;list-style:none;display:flex;justify-content:space-between}
.ex summary::after{content:"+";font-family:var(--mono);color:var(--teal)}.ex[open] summary::after{content:"−"}
.ex .body{padding:0 20px 8px}

/* AI-Native additions */
.agent-bar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:22px;font:12px var(--mono);color:var(--muted)}
.agent-bar .lbl{color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
.agent-bar a{direction:ltr;text-decoration:none;padding:4px 10px;border-radius:8px;border:1px solid var(--panel-b);background:rgba(255,255,255,.025);color:var(--teal);transition:border-color .2s}
.agent-bar a:hover{border-color:var(--teal)}
.rbadge{display:inline-flex;align-items:center;gap:5px;font:10.5px var(--mono);padding:3px 7px;border-radius:6px;letter-spacing:.04em}
.rbadge.pend{color:#ffb86b;border:1px solid rgba(255,184,107,.28);background:rgba(255,184,107,.07)}
.rbadge.scope{color:#8ec5ff;border:1px solid rgba(61,139,255,.32);background:rgba(61,139,255,.08)}
.rbadge.ok{color:var(--teal);border:1px solid rgba(46,230,200,.32);background:rgba(46,230,200,.08)}
.card .foot{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.copy-btn{font:12px var(--mono);color:var(--fg);background:var(--panel);border:1px solid var(--panel-b);padding:8px 12px;border-radius:10px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;transition:border-color .2s,color .2s}
.copy-btn:hover{border-color:var(--teal);color:var(--teal)}
.copy-btn.primary{background:var(--grad);color:#05070d;border-color:transparent;font-weight:600}
.copy-btn.primary:hover{color:#05070d;opacity:.92}
.copy-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:10px}

/* Live MCP Playground */
.pg{margin-top:32px;border-radius:20px;border:1px solid var(--panel-b);background:#070b14;overflow:hidden;box-shadow:0 30px 100px -40px rgba(46,230,200,.25)}
.pg-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:14px 20px;border-bottom:1px solid var(--panel-b);background:rgba(255,255,255,.02)}
.pg-title{display:flex;align-items:center;gap:10px;font:600 13px var(--mono);color:var(--fg)}
.pg-tabs{display:flex;gap:6px;flex-wrap:wrap}
.pg-tabs button{font:12px var(--mono);color:var(--muted);background:transparent;border:1px solid var(--panel-b);padding:6px 12px;border-radius:8px;cursor:pointer;transition:all .15s}
.pg-tabs button.on,.pg-tabs button:hover{color:var(--fg);border-color:var(--teal);background:rgba(46,230,200,.08)}
.pg-body{display:grid;grid-template-columns:1fr 1.25fr;border-top:0}
@media(max-width:900px){.pg-body{grid-template-columns:1fr}}
.pg-in{padding:20px;border-right:1px solid var(--panel-b);display:flex;flex-direction:column;gap:14px}
@media(max-width:900px){.pg-in{border-right:0;border-bottom:1px solid var(--panel-b)}}
.pg-field label{display:block;font:11.5px var(--mono);color:var(--muted);margin-bottom:6px;text-transform:uppercase;letter-spacing:.06em}
.pg-field input,.pg-field select,.pg-field textarea{width:100%;padding:10px 12px;border-radius:10px;border:1px solid var(--panel-b);background:rgba(255,255,255,.03);color:var(--fg);font:13.5px var(--mono);outline:none}
.pg-field textarea{min-height:142px;resize:vertical;line-height:1.5;font-size:12px}
.pg-field input:focus,.pg-field select:focus,.pg-field textarea:focus{border-color:var(--teal)}
.pg-field select option{background:#0a0f1c;color:var(--fg)}
#pg-fields>.pg-field+.pg-row{margin-top:10px}
.pg-row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.pg-presets{display:flex;flex-wrap:wrap;gap:6px}
.pg-presets button{font:11.5px var(--mono);color:var(--muted);background:rgba(255,255,255,.03);border:1px solid var(--panel-b);padding:4px 9px;border-radius:999px;cursor:pointer}
.pg-presets button:hover{color:var(--teal);border-color:var(--teal)}
.pg-out{padding:20px;display:flex;flex-direction:column;gap:12px;min-width:0}
.pg-meta{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font:12px var(--mono);color:var(--muted)}
.pg-pill{padding:3px 9px;border-radius:999px;border:1px solid var(--panel-b);font:11.5px var(--mono)}
.pg-pill.ok{color:var(--teal);border-color:rgba(46,230,200,.35);background:rgba(46,230,200,.08)}
.pg-pill.err{color:var(--pink);border-color:rgba(255,122,198,.35);background:rgba(255,122,198,.08)}
.pg-pre{margin:0;padding:14px;border-radius:12px;background:#05070d;border:1px solid var(--panel-b);font:12.5px/1.65 var(--mono);color:#cfd6e6;overflow:auto;max-height:380px;white-space:pre-wrap}
.pg-vis{display:flex;flex-direction:column;gap:12px;max-height:420px;overflow:auto;padding-right:2px}
.v-sum{padding:12px 14px;border-radius:12px;border:1px solid rgba(46,230,200,.35);background:rgba(46,230,200,.06);font-size:14px;line-height:1.55}
.v-sum b{color:var(--teal)}
.v-risk{padding:11px 14px;border-radius:12px;border:1px solid rgba(255,184,107,.4);background:rgba(255,184,107,.07);font-size:13px;color:#ffd8a8;line-height:1.6}
.v-risk ul{margin:6px 0 0;padding-inline-start:18px}
.v-cards{display:grid;grid-template-columns:1fr;gap:8px}
.v-card{padding:12px 14px;border-radius:12px;border:1px solid var(--panel-b);background:#05070d;display:flex;flex-direction:column;gap:5px}
.v-card.ok{border-color:rgba(46,230,200,.35)}
.v-card.warn{border-color:rgba(255,184,107,.35)}
.v-card .top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.v-card h5{margin:0;font-size:14px;color:var(--fg)}
.v-card p{margin:0;font-size:12.5px;color:var(--muted);line-height:1.55}
.v-st{display:inline-flex;align-items:center;padding:2px 8px;border-radius:999px;font:11px var(--mono);border:1px solid var(--panel-b)}
.v-st.ok,.v-st.priced,.v-st.included{color:var(--teal);border-color:rgba(46,230,200,.4);background:rgba(46,230,200,.08)}
.v-st.excluded{color:var(--pink);border-color:rgba(255,122,198,.4);background:rgba(255,122,198,.08)}
.v-st.unpriced,.v-st.warn{color:#ffb86b;border-color:rgba(255,184,107,.4);background:rgba(255,184,107,.08)}
.v-st.missing,.v-st.dim{color:var(--dim);border-color:var(--panel-b);background:rgba(255,255,255,.03)}
.v-tbl{width:100%;border-collapse:collapse;font-size:12.5px;background:#05070d;border:1px solid var(--panel-b);border-radius:10px;overflow:hidden}
.v-tbl th,.v-tbl td{padding:8px 10px;border-bottom:1px solid var(--panel-b);text-align:left;vertical-align:middle}
.v-tbl th{font:11px var(--mono);color:var(--dim);text-transform:uppercase;background:rgba(255,255,255,.02)}
.v-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}
.v-chip{font-size:12px;padding:4px 9px;border-radius:8px;border:1px solid var(--panel-b);background:rgba(255,255,255,.03);color:#d7deee}
.v-meta{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;font:11.5px var(--mono);color:var(--dim);padding-top:4px}
.v-meta a{color:var(--teal);text-decoration:none}
.v-meta a:hover{text-decoration:underline}
.install-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:16px}
@media(max-width:900px){.install-grid{grid-template-columns:1fr}}
.install-box{padding:14px 16px;border-radius:14px;border:1px solid var(--panel-b);background:#070b14;display:flex;flex-direction:column;gap:8px}
.install-box .top{display:flex;justify-content:space-between;align-items:center;gap:8px;font:11px var(--mono);color:var(--teal);text-transform:uppercase;letter-spacing:.06em}
.install-box .copy-btn{flex:none}
.install-box code{font:12px/1.5 var(--mono);color:#dce3f2;background:#05070d;padding:8px 10px;border-radius:8px;border:1px solid var(--panel-b)}
.mcp code,.install-box code,.tr-box pre,.pg-pre{direction:ltr;overflow-wrap:anywhere}
.pg-view-tabs{display:flex;gap:6px;flex-wrap:wrap}
.pg-view-tabs button{font:11.5px var(--mono);color:var(--dim);background:transparent;border:0;padding:4px 8px;cursor:pointer;border-radius:6px}
.pg-view-tabs button.on{color:var(--fg);background:rgba(255,255,255,.07)}

/* Status page */
.status-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:28px}
@media(max-width:860px){.status-grid{grid-template-columns:1fr}}
.stat-card{padding:24px;border-radius:18px;background:var(--panel);border:1px solid var(--panel-b)}
.stat-card .k{font:11.5px var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.stat-card .big{font:600 32px/1.2 var(--mono);margin:10px 0 6px}
.stat-card .sm{font-size:13px;color:var(--muted)}
.progress-track{height:10px;border-radius:999px;background:rgba(255,255,255,.06);overflow:hidden;margin:14px 0 8px}
.progress-fill{height:100%;border-radius:999px;background:var(--grad)}
.tbl{width:100%;border-collapse:collapse;font-size:14px;margin-top:16px}
.tbl th,.tbl td{padding:12px 14px;border-bottom:1px solid var(--panel-b);text-align:left;vertical-align:top}
.tbl th{font:11.5px var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.tbl code{font:12.5px var(--mono);color:var(--teal)}
.tpl-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:22px}
@media(max-width:860px){.tpl-grid{grid-template-columns:1fr}}
.tpl{padding:18px 20px;border-radius:16px;border:1px solid var(--panel-b);background:var(--panel);text-decoration:none;transition:border-color .2s,transform .2s}
.tpl:hover{border-color:var(--teal);transform:translateY(-2px)}
.tpl .k{font:11px var(--mono);color:var(--teal);letter-spacing:.08em;text-transform:uppercase}
.tpl h4{margin:6px 0 4px;font-size:16px}
.tpl p{margin:0;font-size:13px;color:var(--muted)}

/* Compact Language Dropdown & RTL */
.lang-dd{position:relative;display:inline-flex;align-items:center}
.lang-btn{display:inline-flex;align-items:center;gap:6px;font:12px var(--mono);color:var(--fg);background:rgba(255,255,255,.04);border:1px solid var(--panel-b);padding:6px 10px;border-radius:999px;cursor:pointer;transition:border-color .15s,background .15s;line-height:1}
.lang-btn:hover,.lang-dd.open .lang-btn{border-color:var(--teal);background:rgba(46,230,200,.08)}
.lang-btn svg{color:var(--teal);flex:none}
.lang-btn .caret{font-size:10px;color:var(--muted);transition:transform .15s}
.lang-dd.open .lang-btn .caret{transform:rotate(180deg);color:var(--teal)}
.lang-menu{position:absolute;top:calc(100% + 8px);right:0;min-width:176px;padding:6px;border-radius:14px;border:1px solid var(--panel-b);background:rgba(10,15,28,.96);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);box-shadow:0 20px 50px -10px rgba(0,0,0,.75);display:none;flex-direction:column;gap:2px;z-index:80}
.lang-dd.open .lang-menu{display:flex}
.lang-menu button{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;text-align:left;font:13px var(--sans);color:var(--muted);background:transparent;border:0;padding:8px 11px;border-radius:9px;cursor:pointer;transition:all .15s}
.lang-menu button small{font:10.5px var(--mono);color:var(--dim);letter-spacing:.05em}
.lang-menu button:hover{color:var(--fg);background:rgba(255,255,255,.06)}
.lang-menu button.on{color:#05070d;background:var(--teal);font-weight:600}
.lang-menu button.on small{color:#05070d;opacity:.75}
html[dir="rtl"] .lang-menu{right:auto;left:0}
html[dir="rtl"] .lang-menu button{text-align:right}
html[dir="rtl"] .tbl th,html[dir="rtl"] .tbl td{text-align:right}
html[dir="rtl"] .steps li{padding:0 52px 26px 0}
html[dir="rtl"] .steps li::before{left:auto;right:0}
html[dir="rtl"] .ver li{padding:6px 26px 6px 0}
html[dir="rtl"] .ver li::before{left:auto;right:4px}
html[dir="rtl"] .chip:hover{transform:translateX(-3px)}
html[dir="rtl"] .pg-in{border-right:0;border-left:1px solid var(--panel-b)}
@media(max-width:900px){html[dir="rtl"] .pg-in{border-left:0}}

/* Country guides */
.guide-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-top:28px}
.guide-card{display:flex;flex-direction:column;padding:24px;border-radius:18px;background:var(--panel);border:1px solid var(--panel-b);text-decoration:none;transition:transform .2s,border-color .2s}
.guide-card:hover{transform:translateY(-3px);border-color:var(--teal)}
.guide-card .top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}
.guide-card .reg{font:11px var(--mono);color:var(--teal);text-transform:uppercase;letter-spacing:.08em}
.guide-card h3{margin:0 0 4px;font-size:20px}
.guide-card .nat{font-size:14px;color:var(--muted);margin-bottom:12px}
.guide-card p{margin:0 0 16px;font-size:13.5px;color:var(--muted);line-height:1.6}
.guide-card .go{margin-top:auto;font:12px var(--mono);color:var(--teal)}
.route-box{padding:20px 22px;border-radius:16px;border:1px solid var(--panel-b);background:var(--panel);margin-bottom:14px}
.route-box.hi{border-color:rgba(46,230,200,.35);background:rgba(46,230,200,.05)}
.route-box.warn{border-color:rgba(255,184,107,.35);background:rgba(255,184,107,.05)}
.route-box h3{margin:0 0 8px;font-size:18px}
.route-box p{margin:0;color:var(--muted);font-size:14.5px}

/* Agent Journey Trace Viewer */
.trace{margin-top:40px;border-radius:20px;border:1px solid var(--panel-b);background:#070b14;overflow:hidden;box-shadow:0 30px 100px -40px rgba(155,123,255,.28)}
.tr-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:14px 20px;border-bottom:1px solid var(--panel-b);background:rgba(255,255,255,.02)}
.tr-prompt{padding:14px 20px;border-bottom:1px solid var(--panel-b);background:rgba(61,139,255,.04);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:14px}
.tr-prompt b{color:var(--teal);font-family:var(--mono);font-size:12px;margin-right:8px}
.tr-body{display:grid;grid-template-columns:320px 1fr}
@media(max-width:900px){.tr-body{grid-template-columns:1fr}}
.tr-list{border-right:1px solid var(--panel-b);padding:12px;display:flex;flex-direction:column;gap:8px}
@media(max-width:900px){.tr-list{border-right:0;border-bottom:1px solid var(--panel-b)}}
.tr-step{width:100%;text-align:left;padding:12px 14px;border-radius:12px;border:1px solid transparent;background:transparent;color:var(--muted);cursor:pointer;transition:all .15s;display:flex;flex-direction:column;gap:4px}
.tr-step:hover{background:rgba(255,255,255,.03);color:var(--fg)}
.tr-step.done{color:#b6c0d4}
.tr-step.on{border-color:rgba(46,230,200,.4);background:rgba(46,230,200,.07);color:var(--fg)}
.tr-step .top{display:flex;justify-content:space-between;align-items:center;gap:6px;font:11px var(--mono)}
.tr-step .sk{font:600 13.5px var(--mono);color:var(--fg)}
.tr-step .t{font-size:12.5px;color:var(--muted)}
.tr-detail{padding:20px;display:flex;flex-direction:column;gap:14px;min-width:0}
.tr-dhead{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.tr-dhead h4{margin:0;font-size:18px}
.tr-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:700px){.tr-grid{grid-template-columns:1fr}}
.tr-box{background:#05070d;border:1px solid var(--panel-b);border-radius:12px;padding:12px 14px;min-width:0}
.tr-box .lbl{font:11px var(--mono);color:var(--dim);text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px}
.tr-box pre{margin:0;font:12px/1.6 var(--mono);color:#cfd6e6;white-space:pre-wrap;max-height:240px;overflow:auto}
.tr-guard{padding:11px 14px;border-radius:12px;border:1px solid rgba(46,230,200,.3);background:rgba(46,230,200,.06);font:12.5px var(--mono);color:var(--teal);display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.tr-ctrl{display:flex;gap:8px;align-items:center;flex-wrap:wrap}

/* Clean progressive disclosure folds */
details.fold{margin-top:20px;border:1px solid var(--panel-b);border-radius:18px;background:var(--panel);overflow:hidden}
details.fold>summary{cursor:pointer;list-style:none;padding:16px 22px;display:flex;justify-content:space-between;align-items:center;gap:12px;font-weight:600;font-size:15px;color:var(--fg);user-select:none;transition:background .15s}
details.fold>summary::-webkit-details-marker{display:none}
details.fold>summary:hover{background:rgba(255,255,255,.03)}
details.fold>summary::after{content:"+ 展开";font:12px var(--mono);color:var(--teal);flex:none}
details.fold[open]>summary::after{content:"− 收起"}
html[lang="en"] details.fold>summary::after{content:"+ Expand"}
html[lang="en"] details.fold[open]>summary::after{content:"− Collapse"}
html[lang="ar"] details.fold>summary::after{content:"+ عرض"}
html[lang="ar"] details.fold[open]>summary::after{content:"− إخفاء"}
html[lang="ru"] details.fold>summary::after{content:"+ Развернуть"}
html[lang="ru"] details.fold[open]>summary::after{content:"− Свернуть"}
html[lang="es"] details.fold>summary::after{content:"+ Ver más"}
html[lang="es"] details.fold[open]>summary::after{content:"− Ocultar"}
details.fold[open]>summary{border-bottom:1px solid var(--panel-b)}
details.fold>.fold-body{padding:20px 22px}
@media(max-width:520px){
  details.fold>summary,details.fold>.fold-body{padding:16px}
  html[lang] details.fold>summary::after{content:"+";font-size:18px}
  html[lang] details.fold[open]>summary::after{content:"−"}
  .pg-row{grid-template-columns:1fr}
}
"""

JS = r"""
(()=>{
/* Zero-cookie UTM campaign & funnel beacon (prod host only, zero PII) */
const nxTrack=(()=>{
  const PROD=location.hostname==='skills.nxlongevity.com';
  const BEACON='https://mcp.nxlongevity.com/beacon';
  let utm={s:'',c:'',k:''};
  try{
    const usp=new URLSearchParams(location.search);
    const qs=usp.get('utm_source')||'',qc=usp.get('utm_campaign')||'',qk=usp.get('utm_content')||'';
    if(qs||qc||qk){
      utm={s:qs,c:qc,k:qk};
      sessionStorage.setItem('nexa_utm',JSON.stringify(utm));
    }else{
      const saved=sessionStorage.getItem('nexa_utm');
      if(saved){utm=JSON.parse(saved)||utm;}
      else if(document.referrer){
        try{
          const rh=new URL(document.referrer).hostname.replace(/^www\./,'');
          if(rh&&rh!=='skills.nxlongevity.com')utm.s=rh;
        }catch(_){}
      }
    }
  }catch(_){}
  function send(ev){
    if(!PROD)return;
    try{
      const payload=JSON.stringify({event:ev,utm_source:utm.s||'direct',utm_campaign:utm.c||'',utm_content:utm.k||'',path:location.pathname||'/'});
      if(navigator.sendBeacon){navigator.sendBeacon(BEACON,new Blob([payload],{type:'text/plain'}));}
      else{fetch(BEACON,{method:'POST',headers:{'content-type':'text/plain'},body:payload,keepalive:true}).catch(()=>{});}
    }catch(_){}
  }
  send('pageview');
  const cleanTag=v=>String(v||'').trim().toLowerCase().replace(/[^a-z0-9._-]/g,'_').replace(/_+/g,'_').replace(/^_|_$/g,'').slice(0,48);
  const us=cleanTag(utm.s),uc=cleanTag(utm.c);
  if((us&&us!=='direct'&&us!=='none')||(uc&&uc!=='none')){
    document.querySelectorAll('a[href*="mcp.nxlongevity.com/apply"]').forEach(a=>{
      try{
        const u=new URL(a.href);
        if(us&&us!=='direct'&&us!=='none')u.searchParams.set('utm_source',us);
        if(uc&&uc!=='none')u.searchParams.set('utm_campaign',uc);
        a.href=u.toString();
      }catch(_){}
    });
  }
  document.addEventListener('click',e=>{
    const a=e.target&&e.target.closest?e.target.closest('a[href]'):null;
    if(!a)return;
    const href=a.getAttribute('href')||'';
    if(href.includes('mcp.nxlongevity.com/apply')||/(^|\/)partner\.html($|[?#])/.test(href))send('apply_click');
  });
  return send;
})();

document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
document.querySelectorAll('.filters button').forEach(x=>x.classList.toggle('on',x===b));const f=b.dataset.f;
document.querySelectorAll('.grid .card').forEach(c=>{const show=f==='all'||(f==='mcp'?c.dataset.mcp==='1':c.dataset.stage===f);c.classList.toggle('hide',!show);if(show)c.classList.add('in')});}));
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.rv').forEach(el=>io.observe(el));
document.querySelectorAll('.card').forEach(c=>c.addEventListener('pointermove',e=>{const r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')}));

/* Agent Journey Trace Viewer */
const trEl=document.getElementById('agent-trace');
const trDataEl=document.getElementById('trace-data');
if(trEl&&trDataEl){
  const cases=JSON.parse(trDataEl.textContent);
  let cIdx=0,sIdx=0,timer=null,trTracked=false;
  const trackTrace=()=>{if(!trTracked){trTracked=true;nxTrack('trace_interact');}};
  const listEl=trEl.querySelector('#tr-list');
  const promptEl=trEl.querySelector('#tr-prompt');
  const badgeEl=trEl.querySelector('#tr-badge');
  const titleEl=trEl.querySelector('#tr-title');
  const metaEl=trEl.querySelector('#tr-meta');
  const inEl=trEl.querySelector('#tr-in');
  const outEl=trEl.querySelector('#tr-out');
  const guardEl=trEl.querySelector('#tr-guard');
  const linkEl=trEl.querySelector('#tr-link');
  const playBtn=trEl.querySelector('#tr-play');

  function stopPlay(){if(timer){clearInterval(timer);timer=null;}if(playBtn)playBtn.textContent='▶ 自动回放 Play';}
  function renderTrace(){
    const c=cases[cIdx],st=c.steps[sIdx];
    promptEl.innerHTML=`<b>USER PROMPT ›</b>${c.prompt}`;
    badgeEl.textContent=c.badge;
    listEl.innerHTML=c.steps.map((s,i)=>{
      const cls=i===sIdx?'on':(i<sIdx?'done':'');
      const mcpTag=s.mcp?`<span class="badge" style="margin:0">MCP</span>`:'';
      return `<button type="button" class="tr-step ${cls}" data-i="${i}"><div class="top"><span>${s.stage}</span><span>${mcpTag} ${s.ms}ms</span></div><div class="sk">${i<=sIdx?'✓ ':'○ '}${s.skill}</div><div class="t">${s.title}</div></button>`;
    }).join('');
    listEl.querySelectorAll('.tr-step').forEach(b=>b.addEventListener('click',()=>{trackTrace();stopPlay();sIdx=+b.dataset.i;renderTrace();}));
    titleEl.textContent=`Step ${sIdx+1}/${c.steps.length} · ${st.title}`;
    metaEl.innerHTML=(st.mcp?`<span class="badge" style="margin:0">MCP: ${st.mcp}</span> `:'')+`<span class="pg-pill ok">${st.stage} · ${st.ms} ms</span>`;
    inEl.textContent=JSON.stringify(st.input,null,2);
    outEl.textContent=JSON.stringify(st.output,null,2);
    guardEl.textContent='✓ GUARDRAIL · '+st.guardrail;
    linkEl.href=`skills/${st.skill}.html`;
    linkEl.textContent=`查看 ${st.skill} →`;
  }
  trEl.querySelectorAll('.pg-tabs button').forEach((b,i)=>b.addEventListener('click',()=>{
    trackTrace();stopPlay();trEl.querySelectorAll('.pg-tabs button').forEach(x=>x.classList.toggle('on',x===b));
    cIdx=i;sIdx=0;renderTrace();
  }));
  trEl.querySelector('#tr-next').addEventListener('click',()=>{trackTrace();stopPlay();sIdx=(sIdx+1)%cases[cIdx].steps.length;renderTrace();});
  trEl.querySelector('#tr-reset').addEventListener('click',()=>{stopPlay();sIdx=0;renderTrace();});
  playBtn.addEventListener('click',()=>{
    trackTrace();
    if(timer){stopPlay();return;}
    playBtn.textContent='⏸ 暂停 Pause';
    timer=setInterval(()=>{
      if(sIdx<cases[cIdx].steps.length-1){sIdx++;renderTrace();}
      else{stopPlay();}
    },2200);
  });
  const usp=new URLSearchParams(location.search);
  const qCase=usp.get('case');
  if(qCase){
    const idx=cases.findIndex((c,i)=>c.id===qCase||String(i+1)===qCase);
    if(idx>=0){cIdx=idx;trEl.querySelectorAll('.pg-tabs button').forEach((x,i)=>x.classList.toggle('on',i===cIdx));}
  }
  const qStep=parseInt(usp.get('step'),10);
  if(!isNaN(qStep)&&qStep>=1&&qStep<=cases[cIdx].steps.length)sIdx=qStep-1;
  renderTrace();
}

/* 5-language compact dropdown switcher (ZH, EN, AR with RTL, RU, ES) */
const dict=window.NEXA_I18N;
const langDd=document.getElementById('lang-dd');
if(dict&&langDd){
  const btn=document.getElementById('lang-btn');
  const cur=document.getElementById('lang-cur');
  const opts=langDd.querySelectorAll('.lang-menu button');
  function closeMenu(){langDd.classList.remove('open');if(btn)btn.setAttribute('aria-expanded','false');}
  function applyLang(code){
    const d=dict[code]||dict.zh;
    document.documentElement.lang=d.lang;
    document.documentElement.dir=d.dir;
    document.querySelectorAll('[data-i18n]').forEach(el=>{
      const k=el.dataset.i18n;if(d[k]!==undefined)el.textContent=d[k];
    });
    if(cur)cur.textContent=code==='zh'?'中文':(d.short_code||d.label);
    opts.forEach(b=>b.classList.toggle('on',b.dataset.lang===code));
    try{localStorage.setItem('nexa_lang',code);}catch(_){}
    closeMenu();
  }
  if(btn)btn.addEventListener('click',e=>{
    e.stopPropagation();
    const isOpen=langDd.classList.toggle('open');
    btn.setAttribute('aria-expanded',isOpen?'true':'false');
  });
  opts.forEach(b=>b.addEventListener('click',()=>applyLang(b.dataset.lang)));
  document.addEventListener('click',e=>{if(!langDd.contains(e.target))closeMenu();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu();});
  const q=new URLSearchParams(location.search).get('lang');
  const saved=(()=>{try{return localStorage.getItem('nexa_lang');}catch(_){return null;}})();
  const init=(q&&dict[q])?q:((saved&&dict[saved])?saved:'zh');
  if(init!=='zh')applyLang(init);
}

/* Copy buttons */
document.querySelectorAll('[data-copy]').forEach(btn=>btn.addEventListener('click',async()=>{
  const text=btn.dataset.copy;
  try{await navigator.clipboard.writeText(text);const old=btn.textContent;btn.textContent='✓ 已复制 Copied';setTimeout(()=>btn.textContent=old,1600);}
  catch(_){prompt('Copy:',text);}
}));

/* Live MCP Playground */
const pg=document.getElementById('mcp-pg');
if(pg){
  const endpoint=pg.dataset.endpoint;
  let tool='visa_entry_options',view='visual',lastReq=null,lastRes=null;
  const presets={
    visa_entry_options:[
      {label:'France · 28d',v:{nationality:'France',stay_days:28,entry_date:'2027-03-10'}},
      {label:'UAE · 21d',v:{nationality:'United Arab Emirates',stay_days:21,entry_date:'2027-03-10'}},
      {label:'Russia · 14d',v:{nationality:'Russia',stay_days:14,entry_date:'2027-03-10'}},
      {label:'Thailand · 15d',v:{nationality:'Thailand',stay_days:15,entry_date:'2027-03-10'}},
      {label:'USA · 10d',v:{nationality:'United States',stay_days:10,entry_date:'2027-03-10'}}
    ],
    credential_lookup:[
      {label:'复旦肿瘤医院',v:{name:'复旦大学附属肿瘤医院'}},
      {label:'医科院血液病医院',v:{name:'中国医学科学院血液病医院'}},
      {label:'广安门医院(中医)',v:{name:'广安门医院'}},
      {label:'北京协和医院',v:{name:'北京协和医院'}}
    ],
    cost_checklist:[
      {label:'血液病 Hematology ★',v:{direction:'hematology'}},
      {label:'中医整合 TCM',v:{direction:'tcm'}},
      {label:'肿瘤 Oncology',v:{direction:'oncology'}},
      {label:'骨科 Orthopedics',v:{direction:'orthopedics'}},
      {label:'生殖 Reproductive',v:{direction:'reproductive'}}
    ],
    hospital_search:[
      {label:'上海 · 肿瘤',v:{city:'上海',direction:'oncology',limit:5}},
      {label:'北京 · 血液病 ★',v:{city:'北京',direction:'hematology',limit:5}},
      {label:'中医双中心 TCM',v:{city:'',direction:'tcm',limit:5}},
      {label:'广州 · 综合检索',v:{city:'广州',direction:'',limit:5}}
    ],
    compare_quotes:[
      {label:'骨科 A/B（排除复诊 / 康复未定价）',v:{direction:'orthopedics',quotes:[{label:'Quote A',currency:'CNY',items:[{name:'Procedure',amount:80000},{name:'Rehabilitation',included:true},{name:'Follow-up',included:false}]},{label:'Quote B',currency:'CNY',items:[{name:'Procedure',amount:70000},{name:'Rehabilitation'},{name:'Follow-up',included:true}]}]}},
      {label:'混币种 CNY vs USD（Case 02）',v:{direction:'orthopedics',quotes:[{label:'Hospital A',currency:'CNY',items:[{name:'Knee Arthroplasty',amount:95000},{name:'Implant',amount:28000}]},{label:'Hospital B',currency:'USD',items:[{name:'Knee Arthroplasty',amount:14500},{name:'Implant',included:true},{name:'Physiotherapy',included:true},{name:'ICU Contingency'}]}]}}
    ]
  };
  const fieldsEl=pg.querySelector('#pg-fields');
  const presetsEl=pg.querySelector('#pg-presets');
  const outEl=pg.querySelector('#pg-out');
  const visEl=pg.querySelector('#pg-vis');
  const statusEl=pg.querySelector('#pg-status');
  const curlBtn=pg.querySelector('#pg-curl');
  const escH=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeHref=u=>/^https?:\/\//i.test(String(u||''))?escH(u):'#';

  function renderForm(vals){
    if(tool==='visa_entry_options'){
      const v=vals||presets.visa_entry_options[0].v;
      fieldsEl.innerHTML=`<div class="pg-field"><label>Nationality (English name)</label><input id="f-nat" value="${escH(v.nationality||'')}"></div>`+
        `<div class="pg-row"><div class="pg-field"><label>Stay days</label><input id="f-days" type="number" min="1" max="365" value="${escH(v.stay_days||21)}"></div>`+
        `<div class="pg-field"><label>Entry date</label><input id="f-date" type="date" value="${escH(v.entry_date||'2027-03-10')}"></div></div>`;
    }else if(tool==='credential_lookup'){
      const v=vals||presets.credential_lookup[0].v;
      fieldsEl.innerHTML=`<div class="pg-field"><label>Hospital name (中文或英文)</label><input id="f-name" value="${escH(v.name||'')}"></div>`;
    }else if(tool==='hospital_search'){
      const v=vals||presets.hospital_search[0].v;
      const opts=['','oncology','cardio-cerebrovascular','reproductive','checkup-longevity','orthopedics','aesthetics','tcm','hematology'];
      fieldsEl.innerHTML=`<div class="pg-row"><div class="pg-field"><label>City (城市)</label><input id="f-city" value="${escH(v.city||'')}" placeholder="上海 / 北京 / 广州"></div>`+
        `<div class="pg-field"><label>Specialty</label><select id="f-hdir">${opts.map(o=>`<option value="${o}"${o===(v.direction||'')?' selected':''}>${o||'All specialties'}</option>`).join('')}</select></div></div>`;
    }else if(tool==='compare_quotes'){
      const v=vals||presets.compare_quotes[0].v;
      fieldsEl.innerHTML=`<div class="pg-field"><label>Fictional Quotes JSON (可编辑虚构报价输入)</label><textarea id="f-quotes" spellcheck="false"></textarea></div>`;
      const ta=fieldsEl.querySelector('#f-quotes');if(ta)ta.value=JSON.stringify(v,null,2);
    }else{
      const v=vals||presets.cost_checklist[0].v;
      const opts=['oncology','cardio-cerebrovascular','reproductive','checkup-longevity','orthopedics','aesthetics','tcm','hematology'];
      fieldsEl.innerHTML=`<div class="pg-field"><label>Direction</label><select id="f-dir">${opts.map(o=>`<option value="${o}"${o===v.direction?' selected':''}>${o}</option>`).join('')}</select></div>`;
    }
    presetsEl.innerHTML=(presets[tool]||[]).map((p,i)=>`<button type="button" data-p="${i}">${escH(p.label)}</button>`).join('');
    presetsEl.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
      renderForm(presets[tool][+b.dataset.p].v);nxTrack('playground_run');runCall();
    }));
  }

  function buildArgs(){
    if(tool==='visa_entry_options'){
      const a={nationality:(pg.querySelector('#f-nat')?.value||'').trim(),purpose:'medical'};
      const d=parseInt(pg.querySelector('#f-days')?.value,10);if(!isNaN(d))a.stay_days=d;
      const dt=(pg.querySelector('#f-date')?.value||'').trim();if(dt)a.entry_date=dt;
      return a;
    }
    if(tool==='credential_lookup')return{name:(pg.querySelector('#f-name')?.value||'').trim()};
    if(tool==='hospital_search'){
      const a={limit:5};
      const c=(pg.querySelector('#f-city')?.value||'').trim();if(c)a.city=c;
      const d=(pg.querySelector('#f-hdir')?.value||'').trim();if(d)a.direction=d;
      return a;
    }
    if(tool==='compare_quotes'){
      try{return JSON.parse(pg.querySelector('#f-quotes')?.value||'{}');}
      catch(e){throw new Error('Invalid JSON: '+e.message);}
    }
    return{direction:pg.querySelector('#f-dir')?.value||'oncology'};
  }

  function renderVisual(d){
    if(!d||typeof d!=='object')return `<pre class="pg-pre">${escH(String(d||''))}</pre>`;
    if(tool==='visa_entry_options'){
      const opts=(d.options||[]).map(o=>{
        const cls=o.may_apply===true?'ok':(o.may_apply===false?'dim':'warn');
        const lbl=o.may_apply===true?'May apply':(o.may_apply===false?'Does not fit':'Check conditions');
        const detail=[o.max_days?`Max ${o.max_days}d`:'',o.valid_until?`Valid until ${o.valid_until}`:'',o.note||o.conditions||''].filter(Boolean).join(' · ');
        return `<div class="v-card ${cls==='ok'?'ok':(cls==='warn'?'warn':'')}"><div class="top"><h5>${escH(o.route)}</h5><span class="v-st ${cls}">${lbl}</span></div>${detail?`<p>${escH(detail)}</p>`:''}</div>`;
      }).join('');
      const risks=(d.risks||[]).length?`<div class="v-risk"><b>⚠ Medical Travel Risks · 就医风险提示</b><ul>${d.risks.map(r=>`<li>${escH(r)}</li>`).join('')}</ul></div>`:'';
      const srcs=(d.sources||[]).slice(0,3).map(s=>`<a href="${safeHref(s.url||s)}" target="_blank" rel="noopener noreferrer">${escH(s.name||s.title||'Official source')} ↗</a>`).join(' · ');
      return `<div class="v-sum"><b>${escH(d.nationality||'Result')}</b> — ${escH(d.summary||'')}</div><div class="v-cards">${opts}</div>${risks}<div class="v-meta"><span>as_of ${escH(d.as_of||'')}</span><span>${srcs}</span></div>`;
    }
    if(tool==='compare_quotes'){
      const totals=(d.listed_totals||[]).map(t=>`<span class="v-st priced">${escH(t.label)}: ${escH(t.currency||'')} ${escH(t.listed_total)}</span>`).join(' ');
      const warn=d.mixed_currencies?`<div class="v-risk"><b>⚠ Mixed Currencies · 混用币种提醒</b>：不同报价币种不一致，请勿直接按表面数字比总价。</div>`:'';
      const qLabels=(d.listed_totals||[]).map(t=>t.label);
      const rows=(d.table||[]).map(r=>`<tr><td><b>${escH(r.item)}</b></td>${(r.statuses||[]).map((st,i)=>{
        const amt=r.amounts&&r.amounts[i]!=null?` · ${escH(r.amounts[i])}`:'';
        return `<td><span class="v-st ${escH(st)}">${escH(st)}${amt}</span></td>`;
      }).join('')}</tr>`).join('');
      const gaps=(d.gaps||[]).map(g=>{
        const parts=[];
        if((g.excluded_items||[]).length)parts.push(`Excluded: ${g.excluded_items.join(', ')}`);
        if((g.unpriced_items||[]).length)parts.push(`Unpriced: ${g.unpriced_items.join(', ')}`);
        if((g.missing_items||[]).length)parts.push(`Missing: ${g.missing_items.join(', ')}`);
        return parts.length?`<div class="v-card warn"><div class="top"><h5>Ask ${escH(g.label)} · 待向医院确认项</h5><span class="v-st warn">${parts.length} flag(s)</span></div><p>${escH(parts.join(' · '))}</p></div>`:'';
      }).join('');
      return `<div class="v-sum"><b>Line-by-Line Quote Audit · 逐项比价</b><div class="v-chips" style="margin-top:8px">${totals}</div></div>${warn}<table class="v-tbl"><thead><tr><th>Item</th>${qLabels.map(l=>`<th>${escH(l)}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table><div class="v-cards">${gaps}</div>`;
    }
    if(tool==='cost_checklist'){
      const grp=(title,arr)=>arr&&arr.length?`<div class="v-card"><div class="top"><h5>${escH(title)}</h5><span class="v-st dim">${arr.length} items</span></div><div class="v-chips">${arr.map(x=>`<span class="v-chip">${escH(x)}</span>`).join('')}</div></div>`:'';
      const traps=(d.common_hidden_costs||d.hidden_costs||[]);
      const risk=traps.length?`<div class="v-risk"><b>⚠ Common Hidden Costs · 常见漏项/隐性费用</b><ul>${traps.map(x=>`<li>${escH(x)}</li>`).join('')}</ul></div>`:'';
      return `<div class="v-sum"><b>${escH(d.direction||'Checklist')}</b> — Zero fabricated prices; ask hospitals for itemized written quotes.</div><div class="v-cards">${grp('Medical Items · 医疗费用项',d.medical_items)}${grp('Travel & Logistics · 行程与住宿',d.travel_items)}${grp('Support Services · 翻译/陪同等服务',d.service_items)}</div>${risk}<div class="v-meta"><span>as_of ${escH(d.as_of||'')}</span><span>Zero price fabrication</span></div>`;
    }
    if(tool==='hospital_search'){
      const items=(d.results||[]).map(h=>{
        const rks=(h.rankings||[]).map(r=>r.rank?`#${r.rank} ${r.specialty||''}`:(r.source||'Official')).join(' · ');
        return `<div class="v-card ok"><div class="top"><h5>${escH(h.name_zh||h.title||h.name_en)}</h5><span class="v-st ok">${escH(h.city||'')} · ${escH(h.type||'public')}</span></div>${h.name_en?`<p>${escH(h.name_en)}</p>`:''}${rks?`<p style="color:var(--teal)">${escH(rks)}</p>`:''}<div class="v-meta"><span>${escH((h.directions||[]).join(', '))}</span>${h.source_url?`<a href="${safeHref(h.source_url)}" target="_blank" rel="noopener noreferrer">Official source ↗</a>`:''}</div></div>`;
      }).join('')||'<div class="v-card"><p>No matching hospitals in snapshot.</p></div>';
      return `<div class="v-sum"><b>${escH(d.count??(d.results||[]).length)} Hospital(s)</b> · ${escH(d.data_source||'')}</div><div class="v-cards">${items}</div><div class="v-meta"><span>as_of ${escH(d.as_of||'')}</span>${d.consult?`<a href="${safeHref(d.consult)}" target="_blank" rel="noopener noreferrer">Request doctor match via NEXA Care ↗</a>`:''}</div>`;
    }
    if(tool==='credential_lookup'){
      const items=(d.results||[]).map(h=>`<div class="v-card ok"><div class="top"><h5>${escH(h.name_zh||h.name_en)}</h5><span class="v-st ok">${escH(h.city||'')} · ${escH(h.direction||'')}</span></div>${h.name_en?`<p>${escH(h.name_en)}</p>`:''}<p>${escH(h.ranking?.source||'Official directory')}${h.ranking?.rank?` · Rank #${h.ranking.rank}`:''} · Verified ${escH(h.verified_on||'')}</p><div class="v-meta"><span>ID: ${escH(h.id||'')}</span>${h.source_url?`<a href="${safeHref(h.source_url)}" target="_blank" rel="noopener noreferrer">Verify official source ↗</a>`:''}</div></div>`).join('')||'<div class="v-card warn"><p>Not found in the open snapshot. Use verification_guide for official NHC/NMPA lookup channels.</p></div>';
      return `<div class="v-sum"><b>${d.found?'Verified in Open Knowledge Base':'Not in Open Snapshot'}</b></div><div class="v-cards">${items}</div>`;
    }
    return `<pre class="pg-pre">${escH(JSON.stringify(d,null,2))}</pre>`;
  }

  function renderOut(){
    const isVis=view==='visual';
    if(visEl)visEl.style.display=isVis?'flex':'none';
    outEl.style.display=isVis?'none':'block';
    if(view==='req'){outEl.textContent=lastReq?JSON.stringify(lastReq,null,2):'';return;}
    if(view==='raw'){outEl.textContent=lastRes?JSON.stringify(lastRes,null,2):'';return;}
    if(!lastRes){outEl.textContent='';if(visEl)visEl.innerHTML='';return;}
    let parsed=lastRes;
    try{const txt=lastRes?.result?.content?.[0]?.text;parsed=txt?JSON.parse(txt):lastRes;}catch(_){}
    if(isVis&&visEl){visEl.innerHTML=renderVisual(parsed);}
    else{outEl.textContent=JSON.stringify(parsed,null,2);}
  }

  async function runCall(){
    let args;
    try{args=buildArgs();}
    catch(e){statusEl.className='pg-pill err';statusEl.textContent='JSON Error';if(visEl)visEl.innerHTML=`<div class="v-risk">${escH(String(e))}</div>`;outEl.textContent=String(e);return;}
    const payload={jsonrpc:'2.0',id:Date.now(),method:'tools/call',params:{name:tool,arguments:args}};
    lastReq=payload;
    if(curlBtn)curlBtn.dataset.copy=`curl -s -X POST ${endpoint} -H 'content-type: application/json' -H 'accept: application/json, text/event-stream' -d '${JSON.stringify(payload)}'`;
    statusEl.className='pg-pill';statusEl.textContent='Calling live MCP…';
    const t0=performance.now();
    try{
      const r=await fetch(endpoint,{method:'POST',headers:{'content-type':'application/json','accept':'application/json, text/event-stream'},body:JSON.stringify(payload)});
      const ms=Math.round(performance.now()-t0);
      lastRes=await r.json();
      statusEl.className='pg-pill '+(r.ok?'ok':'err');
      statusEl.textContent=`${r.status} ${r.ok?'OK':'ERR'} · ${ms} ms`;
      renderOut();
    }catch(e){
      statusEl.className='pg-pill err';statusEl.textContent='Network error';
      if(visEl)visEl.innerHTML=`<div class="v-risk">${escH(String(e))}</div>`;
      outEl.textContent=String(e);
    }
  }

  pg.querySelectorAll('.pg-tabs button').forEach(b=>b.addEventListener('click',()=>{
    pg.querySelectorAll('.pg-tabs button').forEach(x=>x.classList.toggle('on',x===b));
    tool=b.dataset.tool;renderForm();nxTrack('playground_run');runCall();
  }));
  pg.querySelectorAll('.pg-view-tabs button').forEach(b=>b.addEventListener('click',()=>{
    pg.querySelectorAll('.pg-view-tabs button').forEach(x=>x.classList.toggle('on',x===b));
    view=b.dataset.v;renderOut();
  }));
  pg.querySelector('#pg-run').addEventListener('click',()=>{nxTrack('playground_run');runCall();});
  const qTool=new URLSearchParams(location.search).get('tool');
  if(qTool&&presets[qTool]){
    tool=qTool;
    pg.querySelectorAll('.pg-tabs button').forEach(x=>x.classList.toggle('on',x.dataset.tool===tool));
  }
  renderForm();
  runCall();
}

/* Live MCP Health Probe on /status.html */
const probe=document.getElementById('mcp-probe');
if(probe){
  (async()=>{
    const ep=probe.dataset.endpoint;
    const t0=performance.now();
    try{
      const r=await fetch(ep,{method:'POST',headers:{'content-type':'application/json','accept':'application/json, text/event-stream'},body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/list'})});
      const ms=Math.round(performance.now()-t0);
      const data=await r.json();
      const tools=(data?.result?.tools||[]).map(t=>t.name);
      probe.querySelector('#probe-state').innerHTML=`<span style="color:var(--teal)">● ONLINE</span> · ${ms} ms`;
      probe.querySelector('#probe-detail').textContent=`${tools.length} tools active: ${tools.join(', ')}`;
      try{
        const mr=await fetch(ep.replace(/\/mcp$/,'/metrics'));
        if(mr.ok){
          const m=await mr.json();
          if(typeof m.total_7d==='number'){
            probe.querySelector('#probe-detail').textContent=`${tools.length} tools · 7d calls: ${m.total_7d} (${m.storage})`;
          }
        }
      }catch(_){}
    }catch(e){
      probe.querySelector('#probe-state').innerHTML=`<span style="color:var(--pink)">● UNREACHABLE</span>`;
      probe.querySelector('#probe-detail').textContent=String(e);
    }
  })();
}

const cv=document.getElementById('ribbons');if(!cv)return;
const ctx=cv.getContext('2d');let w,h,dpr=Math.min(devicePixelRatio||1,2),t=0;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const cols=[[61,139,255],[46,230,200],[155,123,255],[255,122,198]];
function size(){w=cv.clientWidth;h=cv.clientHeight;cv.width=w*dpr;cv.height=h*dpr;ctx.setTransform(dpr,0,0,dpr,0,0)}
function draw(){ctx.clearRect(0,0,w,h);ctx.globalCompositeOperation='lighter';
 for(let r=0;r<4;r++){const c=cols[r];
  for(let k=0;k<14;k++){ctx.beginPath();
   const amp=h*(.07+.025*r)+k*1.6,base=h*(.52+.07*(r-1.5)),ph=t*(.35+.08*r)+r*1.7+k*.05;
   for(let x=-20;x<=w+20;x+=14){const y=base+Math.sin(x*.0024+ph)*amp+Math.sin(x*.0011-ph*.6+r)*amp*.6+k*2.2;x<0?ctx.moveTo(x,y):ctx.lineTo(x,y)}
   ctx.strokeStyle=`rgba(${c[0]},${c[1]},${c[2]},${.09+.05*Math.sin(k*.6)})`;ctx.lineWidth=1.1;ctx.stroke()}}
 ctx.globalCompositeOperation='source-over';t+=.006;if(!still)requestAnimationFrame(draw)}
addEventListener('resize',size);size();draw();
})();
"""


def esc(s):
    return html.escape(s, quote=True)


SVG_DEFS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
            '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3d8bff"/>'
            '<stop offset=".5" stop-color="#2ee6c8"/><stop offset="1" stop-color="#9b7bff"/></linearGradient></defs></svg>')


def review_info(meta):
    """Classify medical review status transparently."""
    if not meta.get("medical_review_required"):
        return None
    by = (meta.get("reviewed_by") or "").strip()
    on = str(meta.get("reviewed_on") or "").strip()
    if not by:
        return "pending", "pend", "待 NEXA Care 医学审核", "Pending NEXA Care medical review"
    low = by.lower()
    if "codex" in low or "claude" in low or "source and scope" in low:
        return "scope_reviewed", "scope", "来源/范围复核 · 待 Care 医学审核", f"{by} ({on}) · Pending NEXA Care medical review"
    return "medical_reviewed", "ok", f"已医学审核 · {by}", f"{by} · {on}"


LOGO_MARK_SVG = (
    '<svg class="logo-mark" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<defs>'
    '<radialGradient id="nx-bg" cx="25%" cy="18%" r="90%"><stop offset="0%" stop-color="#14203b"/><stop offset="100%" stop-color="#060913"/></radialGradient>'
    '<linearGradient id="nx-rim" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#3d8bff" stop-opacity=".75"/><stop offset="45%" stop-color="#2ee6c8" stop-opacity=".85"/><stop offset="100%" stop-color="#9b7bff" stop-opacity=".7"/></linearGradient>'
    '<radialGradient id="nx-glow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#2ee6c8" stop-opacity=".32"/><stop offset="100%" stop-color="#2ee6c8" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="nx-a" x1="10" y1="9" x2="30" y2="31" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#3d8bff"/><stop offset="50%" stop-color="#2ee6c8"/><stop offset="100%" stop-color="#9b7bff"/></linearGradient>'
    '<linearGradient id="nx-b" x1="10" y1="22" x2="30" y2="18" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#ff7ac6" stop-opacity=".85"/><stop offset="50%" stop-color="#2ee6c8"/><stop offset="100%" stop-color="#3d8bff" stop-opacity=".85"/></linearGradient>'
    '</defs>'
    '<rect x="1" y="1" width="38" height="38" rx="11" fill="url(#nx-bg)" stroke="url(#nx-rim)" stroke-width="1.25"/>'
    '<circle cx="20" cy="20" r="11" fill="url(#nx-glow)"/>'
    '<path d="M11.5 28.5V13.4C11.5 10.8 14.6 9.9 16.1 12.1L23.9 27.9C25.4 30.1 28.5 29.2 28.5 26.6V11.5" stroke="url(#nx-a)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M11.5 20.4C15.4 14.4 24.6 25.6 28.5 19.6" stroke="url(#nx-b)" stroke-width="2" stroke-linecap="round" opacity=".92"/>'
    '<circle cx="20" cy="20" r="4.4" fill="#2ee6c8" fill-opacity=".22"/>'
    '<circle cx="20" cy="20" r="2.1" fill="#eefcf9"/>'
    '</svg>'
)

FAVICON_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40' fill='none'%3E"
    "%3Cdefs%3E%3ClinearGradient id='a' x1='0' y1='0' x2='40' y2='40' gradientUnits='userSpaceOnUse'%3E"
    "%3Cstop stop-color='%233d8bff'/%3E%3Cstop offset='.5' stop-color='%232ee6c8'/%3E%3Cstop offset='1' stop-color='%239b7bff'/%3E%3C/linearGradient%3E%3C/defs%3E"
    "%3Crect x='1' y='1' width='38' height='38' rx='11' fill='%23080d1a' stroke='url(%23a)' stroke-width='2'/%3E"
    "%3Cpath d='M11.5 28.5V13.4C11.5 10.8 14.6 9.9 16.1 12.1L23.9 27.9C25.4 30.1 28.5 29.2 28.5 26.6V11.5' stroke='url(%23a)' stroke-width='3.6' stroke-linecap='round'/%3E"
    "%3Ccircle cx='20' cy='20' r='2.6' fill='%23eefcf9'/%3E%3C/svg%3E"
)


CF_WEB_ANALYTICS = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"d32fd341acdc4974a5b2141998fc37a1\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)


def shell(title, desc, body, depth=0, with_i18n=True, canonical=None, json_ld=None, asset_id=None):
    version_query = f"?v={asset_id}" if asset_id else ""
    up = "../" * depth
    lang_sw = ""
    i18n_script = ""
    if with_i18n:
        opts = "".join(
            f'<button type="button" role="option" data-lang="{code}"{" class=\"on\"" if code == "zh" else ""}>'
            f'<span>{esc(UI_I18N[code]["native_name"])}</span>'
            f'<small>{esc(UI_I18N[code]["short_code"])}{" · RTL" if UI_I18N[code]["dir"] == "rtl" else ""}</small></button>'
            for code in ("zh", "en", "ar", "ru", "es")
        )
        lang_sw = (
            '<div class="lang-dd" id="lang-dd">'
            '<button type="button" class="lang-btn" id="lang-btn" aria-haspopup="listbox" aria-expanded="false" aria-label="Language">'
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
            '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
            '<span id="lang-cur">中文</span><span class="caret" aria-hidden="true">▾</span></button>'
            f'<div class="lang-menu" id="lang-menu" role="listbox">{opts}</div></div>'
        )
        i18n_script = f'<script src="{up}i18n.js{version_query}"></script>'
    canon_tag = f'\n<link rel="canonical" href="{esc(canonical)}">' if canonical else ""
    ld_tag = f'\n<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>' if json_ld else ""
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE_URL}/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE_URL}/og.png">{canon_tag}
<link rel="alternate" type="text/plain" title="LLMs Index" href="{SITE_URL}/llms.txt">
<meta name="theme-color" content="#05070d">
<link rel="icon" type="image/svg+xml" href="{up}favicon.svg">
<link rel="apple-touch-icon" sizes="180x180" href="{up}apple-touch-icon.png">
<link rel="stylesheet" href="{up}style.css{version_query}">{ld_tag}</head><body>{SVG_DEFS}
<header class="nav"><div class="wrap">
<a class="logo" href="{up}index.html">{LOGO_MARK_SVG}<span class="logo-text"><span class="logo-word">NEXA</span><span class="logo-pill">SKILLS</span></span></a>
<nav><a href="{up}index.html#mcp" data-i18n="nav_mcp">MCP</a><a href="{up}index.html#skills" data-i18n="nav_skills">Skills</a><a href="{up}guides/index.html" data-i18n="nav_guides">国家指南</a><a href="{up}specialties/index.html" data-i18n="nav_centers">卓越专科</a><a href="{up}partner.html" data-i18n="nav_partner">注册 Key</a><a href="{up}status.html" data-i18n="nav_status">状态</a>{lang_sw}
<a class="gh" href="{REPO}"><svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38v-1.33c-2.23.48-2.7-1.07-2.7-1.07-.36-.92-.89-1.17-.89-1.17-.73-.5.06-.49.06-.49.8.06 1.23.83 1.23.83.72 1.22 1.87.87 2.33.67.07-.52.28-.87.5-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>GitHub</a></nav>
</div></header>
{body}
<footer><div class="wrap"><div class="row">
<div class="disc"><b style="color:var(--fg)">NEXA Longevity</b> · Longevity as a Choice<br>
<span data-i18n="footer_disc">本站内容仅提供信息整理与流程支持，不构成诊断或治疗建议，一切以执业医生意见为准。</span></div>
<div><span data-i18n="footer_code">代码</span> <a href="{REPO}/blob/main/LICENSE">Apache-2.0</a> · <span data-i18n="footer_content">内容</span> <a href="{REPO}/blob/main/LICENSE-CONTENT">CC BY 4.0</a><br>
<span data-i18n="footer_agent_lbl">Agent 入口：</span><a href="{up}llms.txt">llms.txt</a> · <a href="{up}skills.json">skills.json</a> · <a href="{up}.well-known/mcp.json">mcp.json</a> · <a href="{up}guides/index.html" data-i18n="nav_guides">国家指南</a> · <a href="{up}specialties/index.html" data-i18n="nav_centers">卓越专科</a> · <a href="{up}partner.html" data-i18n="nav_partner">注册 Key</a> · <a href="{up}status.html" data-i18n="nav_status">状态</a><br>
<a href="https://nxlongevity.com">nxlongevity.com</a> · <a href="{REPO}">GitHub</a> · <a href="{REPO}/discussions">Discussions</a> · <a href="{LINKEDIN_URL}">LinkedIn</a></div>
</div></div></footer>
{i18n_script}<script>{JS}</script>{CF_WEB_ANALYTICS}</body></html>"""


def load_skills():
    skills = []
    for d in sorted((ROOT / "skills").iterdir()):
        if not d.is_dir() or d.name.startswith("_"):
            continue
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        fm, body = yaml.safe_load(m.group(1)), m.group(2)
        title = re.search(r"^#\s+(.+)$", body, re.M).group(1)
        zh_title, _, en_title = title.partition(" · ")
        purpose = re.search(r"## 用途.*?\n\n(.+?)\n", body, re.S).group(1).replace("`", "")
        # Keep Markdown links in the article, but show only their labels on cards.
        purpose = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", purpose)
        meta = fm["metadata"]
        skills.append({"dir": d, "name": fm["name"], "desc": fm["description"], "meta": meta,
                       "stage": meta["stage"], "zh": zh_title, "en": en_title, "review": review_info(meta),
                       "purpose": purpose, "body": body})
    order = [s[0] for s in STAGES] + ["cross-cutting"]
    skills.sort(key=lambda s: (order.index(s["stage"]), s["name"]))
    return skills


def md(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def load_data():
    by_dir, cities, ids = {}, collections.Counter(), set()
    for f in sorted((ROOT / "data" / "hospitals").glob("*.yaml")):
        recs = yaml.safe_load(f.read_text(encoding="utf-8"))
        by_dir[f.stem] = recs
        for r in recs:
            cities[r["city"]] += 1
            ids.add(r["id"])
    return by_dir, cities, ids


def load_mcp_freshness():
    rows = []
    for fname, label in [
        ("visa.json", "签证与入境政策 · Visa & entry policy"),
        ("cost_checklists.json", "费用清单与比价规则 · Cost checklists"),
        ("verification_channels.json", "官方资质核验渠道 · Verification channels"),
    ]:
        p = ROOT / "mcp" / "data" / fname
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            rows.append((f"mcp/data/{fname}", label, d.get("as_of") or d.get("verified_on") or "—"))
    return rows


def skill_page(s):
    st = STAGE_INFO[s["stage"]]
    meta = s["meta"]
    review_html = ""
    if s["review"]:
        _, r_cls, r_zh, r_en = s["review"]
        review_html = f'<div><span>review</span><span class="rbadge {r_cls}" title="{esc(r_en)}">{esc(r_zh)}</span></div>'
    examples = sorted((s["dir"] / "examples").glob("*.md"))
    ex = "".join(
        f'<details class="ex"{" open" if i == 0 else ""}><summary>{esc(re.sub(r"^#\s*", "", e.read_text(encoding="utf-8").splitlines()[0]))}</summary>'
        f'<div class="body prose">{md(chr(10).join(e.read_text(encoding="utf-8").splitlines()[1:]))}</div></details>'
        for i, e in enumerate(examples))
    mcp_html = (f'<div class="kv"><div><span>mcp</span><a href="../index.html#mcp">{esc(str(meta["mcp"]))}</a></div></div>'
                if meta.get("mcp") else "")
    raw_url = f'{RAW_REPO}/skills/{s["name"]}/SKILL.md'
    prompt_text = (
        f'Use the NEXA Medical Travel Skill "{s["name"]}" ({raw_url})'
        + (f' together with the NEXA MCP server ({MCP_URL})' if meta.get("mcp") else '')
        + '. Follow its steps, output format, strict medical boundaries, and include the standard medical disclaimer.'
    )
    mcp_cmd_btn = (
        f'<button type="button" class="copy-btn" data-copy="claude mcp add --transport http nexa-travel {MCP_URL}" data-i18n="sk_copy_mcp">复制 MCP 接入命令</button>'
        if meta.get("mcp") else ""
    )
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="../index.html">NEXA Skills</a> / <a href="../index.html#journey">{st[2]} {st[3]}</a> / {esc(s["name"])}</div>
<h1>{esc(s["zh"])}</h1><div class="en">{esc(s["en"])}</div>
<p class="desc">{esc(s["purpose"])}</p>
</div></section>
<div class="wrap"><div class="doc">
<aside class="side">
<div class="kv"><div><span>skill</span>{esc(s["name"])}</div><div><span>stage</span>{st[2]} · {st[3]}</div>
<div><span>version</span>{esc(str(meta.get("version","")))}</div><div><span>lang</span>{" / ".join(meta.get("languages",[]))}</div>
{review_html}<div><span>license</span>CC BY 4.0</div></div>
{mcp_html}
<button type="button" class="copy-btn primary" data-copy="{esc(prompt_text)}" data-i18n="sk_copy_prompt">⚡ 复制给 AI 使用 · Copy Prompt</button>
{mcp_cmd_btn}
<a class="btn ghost" href="{raw_url}" data-i18n="sk_raw_md">Raw SKILL.md（Agent 专用）</a>
<a class="btn ghost" href="{REPO}/tree/main/skills/{s["name"]}" data-i18n="sk_view_src">查看 GitHub 源码</a>
</aside>
<article class="prose">{md(s["body"])}<h2 data-i18n="sk_examples_h2">虚构病例示例 · Examples</h2>{ex}</article>
</div></div>"""
    return shell(f'{s["zh"]} · {s["en"]} | NEXA Skills', s["desc"], body, 1)


def index_page(skills, by_dir, cities, ids, asset_id):
    total = sum(len(v) for v in by_dir.values())
    by_stage = collections.defaultdict(list)
    for s in skills:
        by_stage[s["stage"]].append(s)

    pipe = []
    for key, num, zh, en in STAGES:
        items = by_stage.get(key, [])
        chips = "".join(f'<a class="chip" href="skills/{s["name"]}.html">{esc(s["zh"])}</a>' for s in items) \
            or '<span class="chip soon">即将上线</span>'
        pipe.append(f'<div class="stage {"on" if items else "off"} rv"><div class="node">{num}</div>'
                    f'<h3>{zh}<small>{en.upper()}</small></h3><div class="chips">{chips}</div></div>')
    always = "".join(f'<a class="chip" href="skills/{s["name"]}.html">{esc(s["zh"])}</a>' for s in by_stage["cross-cutting"])

    cards = []
    for s in skills:
        st = STAGE_INFO[s["stage"]]
        badge = '<span class="badge">MCP</span>' if s["meta"].get("mcp") else ""
        review_badge = ""
        if s["review"]:
            r_key, r_cls, _, _ = s["review"]
            short_lbl = {"medical_reviewed": "已医学审核", "scope_reviewed": "来源复核", "pending": "待 Care 审核"}[r_key]
            review_badge = f'<span class="rbadge {r_cls}">{short_lbl}</span>'
        cards.append(f'<a class="card rv" data-stage="{s["stage"]}" data-mcp="{1 if s["meta"].get("mcp") else 0}" href="skills/{s["name"]}.html"><div class="meta">'
                     f'<svg viewBox="0 0 24 24">{ICON.get(s["name"], "")}</svg><span class="tag">{st[1]} · {st[3]}{badge}</span></div>'
                     f'<h3>{esc(s["zh"])}</h3><div class="en">{esc(s["en"])}</div><p>{esc(s["purpose"])}</p>'
                     f'<div class="foot"><span class="go">./skills/{s["name"]} →</span>{review_badge}</div></a>')

    present = [st for st in STAGES + [CROSS] if by_stage.get(st[0])]
    filters = '<button class="on" data-f="all">全部 All · ' + str(len(skills)) + '</button>' + "".join(
        f'<button data-f="{st[0]}">{st[2]} {st[3]} · {len(by_stage[st[0]])}</button>' for st in present) + \
        f'<button data-f="mcp">★ MCP · {sum(1 for s in skills if s["meta"].get("mcp"))}</button>'

    dirs = []
    for key, zh, en, spec in DIRECTIONS:
        recs = by_dir.get(key)
        if not recs:
            dirs.append(f'<div class="dir soon rv"><div class="top"><h4>{zh}</h4><span class="n">—</span></div>'
                        f'<div class="en">{en}</div><ol><li>待选定权威公开名单</li></ol></div>')
            continue
        def row_li(idx, r):
            rk = (r.get("ranking") or {}).get("rank")
            num = f"{rk:02d}" if isinstance(rk, int) else f"{idx + 1:02d}"
            return f'<li><span>{num}</span>{esc(r["name_zh"])}</li>'
        top = "".join(row_li(i, r) for i, r in enumerate(recs[:3]))
        rest = "".join(row_li(i + 3, r) for i, r in enumerate(recs[3:]))
        spot = f' <span class="badge">★ 阶段重点</span>' if key == SPOTLIGHT_DIRECTION else ""
        dirs.append(f'<div class="dir rv"><div class="top"><h4><a href="specialties/{key}.html" style="text-decoration:none">{zh}</a>{spot}</h4><span class="n">{len(recs)}</span></div>'
                    f'<div class="en">{en} · {esc(spec or "")}</div><ol>{top}</ol>'
                    f'<details><summary>+ 查看全部 {len(recs)} 家</summary><ol>{rest}</ol></details></div>')
    mx = max(cities.values())
    bars = "".join(f'<div class="bar-row"><span>{esc(c)}</span><div class="track"><div class="fill" style="width:{n / mx * 100:.0f}%"></div></div><span class="v">{n}</span></div>'
                   for c, n in cities.most_common(10))

    term = f"""<span class="c-dim"># 1 · 一行接入实时 MCP（免登录）</span>
<span class="c-t">$</span> claude mcp add --transport http nexa-travel {MCP_URL}

<span class="c-dim"># 2 · 或克隆全部 Skills 到本地</span>
<span class="c-t">$</span> git clone {REPO} &amp;&amp; cp -r skillset/skills/* ~/.claude/skills/

<span class="c-dim"># 3 · 用自然语言调用 just ask</span>
<span class="c-v">›</span> <span class="c-w">一位 47 岁泰国患者，左乳浸润性导管癌，想来广州看第二意见</span>

<span class="c-b">●</span> needs-assessment        <span class="c-t">✓</span> 适合推进 · 肿瘤
<span class="c-b">●</span> medical-record-summary  <span class="c-t">✓</span> 4 份材料 → 中英双语摘要
<span class="c-b">●</span> compliance-check        <span class="c-t">✓</span> 跨境传输已获同意
<span class="c-b">●</span> hospital-lookup         <span class="c-t">✓</span> 肿瘤学 · 最多 3 家 · 核对来源
<span class="c-b">●</span> doctor-matching         <span class="c-t">✓</span> 候选 3 家 · 含待确认问题
<span class="c-p">◆</span> 输出已附医学声明 · 以执业医生意见为准 <span class="cursor"></span>"""

    body = f"""
<section class="hero"><canvas id="ribbons" aria-hidden="true"></canvas><div class="wrap">
<span class="eyebrow"><span class="dot"></span><span data-i18n="hero_eyebrow">AI-Native 开源基础设施</span></span>
<h1><span class="grad" data-i18n="hero_h1_top">跨境就医</span> <span data-i18n="hero_h1_mid">AI Skills 库</span></h1>
<p class="lead" data-i18n="hero_lead">把中国顶尖医疗资源，变成任何 AI 都能调用的专业能力。从病情评估、医院匹配到签证行程，每一步都有统一、可溯源、守医学边界的标准流程。</p>
<div class="cta"><a class="btn primary" href="#playground" data-i18n="hero_cta_pg">在线试用 MCP Playground →</a><a class="btn ghost" href="#skills" data-i18n="hero_cta_skills">浏览 {len(skills)} 个 Skills</a><a class="btn ghost" href="guides/index.html" data-i18n="hero_cta_guides">全球 16 国就医指南</a></div>
<div class="stats">
<div class="stat"><b class="grad">{len(skills)}</b><span data-i18n="stat_skills">个工作流</span></div>
<div class="stat"><b>{len(ids)}</b><span data-i18n="stat_hosp">家医院 · {len(cities)} 座城市</span></div>
<div class="stat"><b>11</b><span data-i18n="stat_mcp">个 MCP 实时工具</span></div>
<div class="stat"><b>100%</b><span data-i18n="stat_src">数据注明来源与核实日期</span></div>
</div></div></section>

<section class="block" id="journey"><div class="wrap">
<div class="kicker rv" data-i18n="journey_kicker">Patient journey</div>
<h2 class="title rv" data-i18n="journey_title">一条旅程，五个阶段。</h2>
<p class="sub rv" data-i18n="journey_sub">Skills 按国际患者赴华就医的真实路径组织。每个阶段的输出，都是下一阶段的标准输入。</p>
<div class="pipe">{''.join(pipe)}</div>
<div class="always rv"><span class="lbl" data-i18n="always_lbl">∞ Always on · 全程</span>{always}</div>

<div class="trace rv" id="trace">
  <div id="agent-trace">
    <div class="tr-head">
      <div class="pg-title"><span class="dot"></span><span data-i18n="trace_title">Agent Journey Trace Replay · 端到端执行回放</span></div>
      <div class="pg-tabs">
        {"".join(f'<button type="button"{" class=\"on\"" if i == 0 else ""}>{esc(c["tab"])}</button>' for i, c in enumerate(TRACE_CASES))}
      </div>
    </div>
    <div class="tr-prompt">
      <div id="tr-prompt"></div>
      <span class="rbadge scope" id="tr-badge"></span>
    </div>
    <div class="tr-body">
      <div class="tr-list" id="tr-list"></div>
      <div class="tr-detail">
        <div class="tr-dhead">
          <h4 id="tr-title"></h4>
          <div id="tr-meta"></div>
        </div>
        <div class="tr-grid">
          <div class="tr-box"><div class="lbl">Input / Tool Arguments</div><pre id="tr-in"></pre></div>
          <div class="tr-box"><div class="lbl">Sourced Output</div><pre id="tr-out"></pre></div>
        </div>
        <div class="tr-guard">
          <span id="tr-guard"></span>
          <a id="tr-link" href="#" style="color:var(--fg);text-decoration:none;border-bottom:1px solid var(--teal)"></a>
        </div>
        <div class="tr-ctrl">
          <button type="button" class="copy-btn primary" id="tr-play">▶ 自动回放 Play</button>
          <button type="button" class="copy-btn" id="tr-next">下一步 Step →</button>
          <button type="button" class="copy-btn" id="tr-reset">↺ 重置 Reset</button>
        </div>
      </div>
    </div>
  </div>
</div>
<script id="trace-data" type="application/json">{json.dumps(TRACE_CASES, ensure_ascii=False)}</script>
</div></section>

<section class="block" id="skills" style="padding-top:40px"><div class="wrap">
<div class="kicker rv" data-i18n="skills_kicker">Skill library</div>
<h2 class="title rv" data-i18n="skills_title">{len(skills)} 个 Skills，按任务查找。</h2>
<p class="sub rv" data-i18n="skills_sub">每个 Skill 都是一个包含 SKILL.md 的目录：用途、输入、步骤、输出格式、边界与医学声明一应俱全，附虚构病例示例，兼作测试用例。直接涉及医疗内容的 Skills 公开显示医学审核状态。</p>
<div class="filters" role="tablist">{filters}</div>
<div class="grid">{''.join(cards)}</div>
</div></section>

<section class="block" id="mcp" style="padding-top:40px"><div class="wrap">
<div class="kicker rv" data-i18n="mcp_kicker">Model Context Protocol · Live</div>
<h2 class="title rv" data-i18n="mcp_title">最新数据，MCP连接</h2>
<p class="sub rv" data-i18n="mcp_sub">变化快的政策、需要计算的费用、必须核实的资质，交给免登录的 MCP 服务。每条结果附官方来源与核实日期，绝不凭记忆推测。</p>

<div class="pg rv" id="playground" data-endpoint="{MCP_URL}">
  <div id="mcp-pg" data-endpoint="{MCP_URL}">
    <div class="pg-head">
      <div class="pg-title"><span class="dot"></span><span data-i18n="pg_title">在线试用 MCP 工具</span></div>
      <div class="pg-tabs">
        <button type="button" class="on" data-tool="visa_entry_options" data-i18n="pg_visa">免签自查</button>
        <button type="button" data-tool="compare_quotes" data-i18n="pg_compare">报价对比</button>
        <button type="button" data-tool="cost_checklist" data-i18n="pg_cost">费用清单</button>
        <button type="button" data-tool="hospital_search" data-i18n="pg_hospitals">医院检索</button>
        <button type="button" data-tool="credential_lookup" data-i18n="pg_credentials">资质核验</button>
      </div>
    </div>
    <div class="pg-body">
      <div class="pg-in">
        <div id="pg-fields"></div>
        <div>
          <div style="font:11px var(--mono);color:var(--dim);margin-bottom:6px;text-transform:uppercase;letter-spacing:.06em" data-i18n="pg_presets_lbl">Quick presets · 一键测试</div>
          <div class="pg-presets" id="pg-presets"></div>
        </div>
        <div class="copy-row">
          <button type="button" class="copy-btn primary" id="pg-run" data-i18n="pg_run_btn">▶ 发送实时请求 Run</button>
          <button type="button" class="copy-btn" id="pg-curl" data-copy="" data-i18n="pg_curl_btn">复制 curl</button>
        </div>
      </div>
      <div class="pg-out">
        <div class="pg-meta">
          <span class="pg-pill" id="pg-status">Ready</span>
          <div class="pg-view-tabs">
            <button type="button" class="on" data-v="visual">Visual · 可视化</button>
            <button type="button" data-v="parsed">Result JSON</button>
            <button type="button" data-v="req">RPC Request</button>
            <button type="button" data-v="raw">Raw</button>
          </div>
        </div>
        <div class="pg-vis" id="pg-vis">Loading live response…</div>
        <pre class="pg-pre" id="pg-out" style="display:none">Loading live response…</pre>
      </div>
    </div>
  </div>
</div>

<div class="install-grid rv">
  <div class="install-box">
    <div class="top"><span>01 · Agent Skills CLI (skills.sh / Cursor / Codex)</span><button type="button" class="copy-btn" style="padding:3px 9px" data-copy="npx skills add NEXALongevity/skillset">Copy</button></div>
    <code>npx skills add NEXALongevity/skillset</code>
  </div>
  <div class="install-box">
    <div class="top"><span>02 · Remote MCP (ChatGPT / Codex / Claude)</span><button type="button" class="copy-btn" style="padding:3px 9px" data-copy="claude mcp add --transport http nexa-travel {MCP_URL}">Copy</button></div>
    <code>claude mcp add --transport http nexa-travel {MCP_URL}</code>
  </div>
  <div class="install-box">
    <div class="top"><span>03 · OpenAPI 3.1 REST (Coze / Dify / n8n)</span><button type="button" class="copy-btn" style="padding:3px 9px" data-copy="https://mcp.nxlongevity.com/openapi.json">Copy</button></div>
    <code>https://mcp.nxlongevity.com/openapi.json</code>
  </div>
</div>

<div class="agent-bar"><span class="lbl" data-i18n="agent_links">AI Agent 接入链接</span><a href="llms.txt">/llms.txt</a><a href="llms-full.txt">/llms-full.txt</a><a href="skills.json">/skills.json</a><a href=".well-known/mcp.json">/.well-known/mcp.json</a><a href="guides/index.html">/guides</a><a href="status.html">/status</a></div>

<details class="fold rv"><summary><span data-i18n="mcp_fold_summary">查看 4 个 MCP 独立端点与 11 个工具详情</span></summary>
<div class="fold-body">
<div class="mcps" style="margin-top:0">
<div class="mcp"><div class="k">/mcp/visa</div><h4 data-i18n="mcp_visa_title">签证与入境政策查询</h4>
<p data-i18n="mcp_visa_desc">按国籍和停留天数，列出单方面免签、互免协定、240 小时过境、海南 30 天与签证等入境方式，并提示就医目的与政策到期风险。</p>
<ul><li>visa_entry_options</li><li>visa_policy_sources</li></ul><code>{MCP_URL}/visa</code></div>
<div class="mcp"><div class="k">/mcp/cost</div><h4 data-i18n="mcp_cost_title">费用预估与比价</h4>
<p data-i18n="mcp_cost_desc">不含任何价格数据。按方向列出该问的费用项，用书面报价算出区间，逐项对比多份报价并标出漏项与混用币种。</p>
<ul><li>cost_checklist</li><li>cost_estimate</li><li>compare_quotes</li></ul><code>{MCP_URL}/cost</code></div>
<div class="mcp"><div class="k">/mcp/credentials</div><h4 data-i18n="mcp_cred_title">医生与机构资质核验</h4>
<p data-i18n="mcp_cred_desc">查 NEXA 知识库（榜单来源、年份、核实日期），并给出国家卫健委执业医师查询、机构名单与国家药监局官方核验路径。</p>
<ul><li>credential_lookup</li><li>verification_guide</li></ul><code>{MCP_URL}/credentials</code></div>
<div class="mcp"><div class="k">/mcp/directory</div><h4 data-i18n="mcp_dir_title">医院/医生目录与 Care 咨询</h4>
<p data-i18n="mcp_dir_desc">按专科、城市或关键词检索医院与医生目录（未接通 Care 实时库时自动回退至八大卓越专科公开快照），并生成零隐私直连 NEXA Care 的咨询入口。</p>
<ul><li>hospital_search</li><li>doctor_search</li><li>nexa_consultation_link</li></ul><code>{MCP_URL}/directory</code></div>
</div></div></details>
</div></section>

<section class="block" style="padding-top:40px"><div class="wrap">
<div class="kicker rv" data-i18n="start_kicker">Get started · Zero-install &amp; Global</div>
<h2 class="title rv" data-i18n="start_title">两分钟接入，顾问变专家团。</h2>
<p class="sub rv" style="margin-bottom:28px" data-i18n="start_sub">面向非技术跨境医疗顾问提供零安装模板；面向全球高需求客源地提供 16 国官方就医指南与八大卓越专科（含阶段重点专题：血液病）。</p>
<div class="tpl-grid rv" style="margin-top:0">
  <a class="tpl" href="{REPO}/blob/main/templates/claude-project.md"><div class="k">Zero-install · 01</div><h4 data-i18n="tpl_claude_t">Claude Project 模板 →</h4><p data-i18n="tpl_claude_d">在 Claude.ai 中选择工作流并连接只读 MCP，无需命令行。</p></a>
  <a class="tpl" href="{REPO}/blob/main/templates/chatgpt-custom-gpt.md"><div class="k">ChatGPT &amp; Codex · 02</div><h4 data-i18n="tpl_gpt_t">ChatGPT &amp; Codex 插件指南 →</h4><p data-i18n="tpl_gpt_d">原生 Skills + 远程 MCP 插件打包与接入，适配 ChatGPT Chat / Work 与 Codex。</p></a>
  <a class="tpl" href="partner.html" style="border-color:rgba(46,230,200,.35)"><div class="k">Partner · MCP Key</div><h4 data-i18n="tpl_partner_t">申请机构注册 MCP Key →</h4><p data-i18n="tpl_partner_d">绑定机构配额、查看月度用量，优先对接 NEXA Care 跨境履约平台。</p></a>
</div>
<div class="tpl-grid rv" style="margin-top:14px">
  <a class="tpl" href="specialties/index.html"><div class="k">Centers of Excellence · ★ Spotlight</div><h4 data-i18n="tpl_centers_t">八大卓越专科参考医院库 →</h4><p data-i18n="tpl_centers_d">7 大常设专科（含中医·整合与生活方式医学）+ 阶段重点：血液病，共 {total} 条核实记录。</p></a>
  <a class="tpl" href="guides/index.html"><div class="k">Global · 16 Countries</div><h4 data-i18n="tpl_guides_t">全球 16 国赴华就医指南 →</h4><p data-i18n="tpl_guides_d">覆盖东盟、中亚、中东、欧亚等中国周边及友好国家官方入境与医院指南。</p></a>
  <a class="tpl" href="status.html"><div class="k">Transparency · Live</div><h4 data-i18n="tpl_status_t">系统状态与审核看板 →</h4><p data-i18n="tpl_status_d">实时探测 MCP 延迟、7 天 KV 调用量与 NEXA Care 临床审核进度。</p></a>
</div>

<details class="fold rv"><summary><span data-i18n="cli_fold_summary">开发者 CLI 接入步骤与示例会话</span></summary>
<div class="fold-body">
<div class="split">
<div>
<ol class="steps">
<li><b>一行接入实时 MCP</b>免登录，或绑定注册 Key 解锁机构配额与用量统计。</li>
<li><b>克隆全部 Skills</b>放进 Claude Code、Cursor 或任何支持 Agent Skills 的工具。</li>
<li><b>拿到可复核的结果</b>每条信息均带官方来源与核实日期，CI 自动校验。</li>
</ol></div>
<div class="term"><div class="bar"><i></i><i></i><i></i><span>nexa-skills — example</span></div><pre>{term}</pre></div>
</div></div></details>
</div></section>

<section class="block" id="data" style="padding-top:40px"><div class="wrap">
<div class="kicker rv" data-i18n="data_kicker">Verified knowledge base &amp; governance</div>
<h2 class="title rv" data-i18n="data_title">只收录有出处的数据。</h2>
<p class="sub rv" style="margin-bottom:20px" data-i18n="data_sub">公开知识库涵盖八大卓越专科 {total} 条医院记录（{len(ids)} 家医院 · {len(cities)} 座城市），全部来自复旦版 2023 专科声誉排行榜与国家中医药管理局 2025 官方双中心名单；直接涉及医疗内容的 Skills 由 NEXA Care 医生团队审核并公开标注进度。</p>

<details class="fold rv"><summary><span data-i18n="data_fold_summary">展开八大卓越专科 {len(ids)} 家医院明细与城市分布图表</span></summary>
<div class="fold-body">
<div class="data"><div class="dirs">{''.join(dirs)}</div>
<div class="panel"><h4>城市分布 · Top 10</h4><div class="sm">{len(ids)} 家医院分布在 {len(cities)} 座城市（按记录数）</div>
<div class="bars">{bars}</div>
<div class="src">来源：<a href="https://www.fdygs.com/news2023-1.aspx">复旦版 2023 年度中国医院专科声誉排行榜</a> · <a href="http://www.natcm.gov.cn/fajiansi/zhengcewenjian/2025-09-01/36811.html">国家中医药管理局 2025 首批 11 家双中心名单</a> · 核实截至 2026-12-04 · 仅作公开参考，不代表临床推荐。</div></div>
</div></div></details>

<details class="fold rv" id="roadmap"><summary><span data-i18n="road_fold_summary">查看医学边界原则与产品路线图</span></summary>
<div class="fold-body">
<div class="prin">
<div><div class="k">01 / SOURCED</div><h4>来源可溯</h4><p>医院与政策信息只用官方公开资料，逐条标注来源与核实日期。</p></div>
<div><div class="k">02 / BOUNDED</div><h4>守医学边界</h4><p>只做信息整理与流程支持，不诊断、不推荐治疗，以执业医生意见为准。</p></div>
<div><div class="k">03 / TRANSPARENT</div><h4>审核透明</h4><p>如实公开医学审核进度与数据新鲜度，不把未审核内容包装成临床定论。</p></div>
<div><div class="k">04 / OPEN</div><h4>开源署名</h4><p>代码 Apache-2.0，内容 CC BY 4.0，自由使用，署名 NEXA Longevity。</p></div>
</div>
<div class="road three" style="margin-top:24px">
<div class="ver"><span class="v">v0.1</span><span class="st" style="color:var(--muted)">Shipped</span><ul>
<li>8 个 P0 Skills</li><li>6 个方向 60 条医院记录，全部注明来源</li><li>医学术语表、开发规范与自动校验</li></ul></div>
<div class="ver now"><span class="v">{VERSION}</span><span class="st">● Live</span><ul>
<li>{len(skills)} 个 Skills + 交互式旅程回放</li><li>八大卓越专科（含中医整合 + 阶段重点血液病）{total} 条核实记录</li><li>11 个 MCP 工具 + 在线 Playground + 轻量注册 Key 与 KV 统计</li><li>5 语种切换（含阿语 RTL）+ 16 国就医指南 + 零安装模板</li></ul></div>
<div class="ver"><span class="v">下一步</span><span class="st" style="color:var(--muted)">Next</span><ul>
<li>医疗类 Skills 医学审核与 NEXA Care 医生目录 MCP 对接</li><li>第 8 卓越专科席位按阶段轮换推广 + 脑血管专科、民营与外资医院</li><li>跨境支付 MCP 与号源预约工作流</li><li>2027 签证续期自动监测 + 更多周边及友好国家指南</li></ul></div>
</div></div></details>
</div></section>

<section class="block" style="padding-top:20px"><div class="wrap"><div class="band rv">
<h2 data-i18n="cta_title">一起定义跨境医疗的标准</h2>
<p data-i18n="cta_sub">欢迎医生、医疗机构、跨境医疗从业者和开发者参与贡献。每一个 Skill，都让下一位国际患者少走一段弯路。</p>
<div class="cta"><a class="btn primary" href="partner.html" data-i18n="cta_partner_btn">申请机构注册 MCP Key →</a><a class="btn ghost" href="{REPO}" data-i18n="cta_contrib">参与贡献 Contribute →</a><a class="btn ghost" href="{LINKEDIN_URL}" data-i18n="cta_li">LinkedIn 官方主页</a></div>
<p style="margin-top:18px;font-size:13px" data-i18n="cta_community_note">海外社群：GitHub Discussions · NEXA LinkedIn · 国内微信交流群筹建中</p>
</div></div></section>
"""
    home_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": "NEXA Medical Travel Skills",
                "url": f"{SITE_URL}/",
                "description": "Open-source AI Skills and free read-only MCP infrastructure for cross-border medical travel to China, by NEXA Longevity.",
                "inLanguage": ["zh-CN", "en", "ar", "ru", "es"],
                "publisher": {"@type": "Organization", "name": "NEXA Longevity", "url": "https://nxlongevity.com", "sameAs": [REPO, LINKEDIN_URL]},
            },
            {
                "@type": "WebAPI",
                "name": "NEXA Medical Travel MCP",
                "url": MCP_URL,
                "documentation": f"{SITE_URL}/.well-known/mcp.json",
                "provider": {"@type": "Organization", "name": "NEXA Longevity", "url": "https://nxlongevity.com"},
            },
        ],
    }
    return shell("NEXA Skills · 跨境医疗旅游 Skills 库 | AI Skills for medical travel to China",
                 "Open-source AI Skills & live MCP infrastructure for cross-border medical travel to China, by NEXA Longevity.", body, 0, canonical=f"{SITE_URL}/", json_ld=home_ld, asset_id=asset_id)


def status_page(skills, by_dir, ids):
    reviews = collections.Counter(s["review"][0] for s in skills if s["review"])
    med_ok, scope_ok, pend = (reviews[k] for k in ("medical_reviewed", "scope_reviewed", "pending"))
    review_total = sum(reviews.values())
    pct = round(med_ok / max(review_total, 1) * 100)
    fresh = load_mcp_freshness()
    ds_key_map = {
        "mcp/data/visa.json": "ds_visa",
        "mcp/data/cost_checklists.json": "ds_cost",
        "mcp/data/verification_channels.json": "ds_cred",
        "data/hospitals/*.yaml": "ds_hosp",
    }
    hosp_dates = sorted({str(r.get("verified_on", "")) for recs in by_dir.values() for r in recs if r.get("verified_on")})
    hosp_as_of = hosp_dates[-1] if hosp_dates else "—"
    fresh.append(("data/hospitals/*.yaml", f"八大卓越专科医院知识库（{len(ids)} 家医院 / {sum(len(v) for v in by_dir.values())} 条记录）", hosp_as_of))
    fresh_rows = "".join(
        f'<tr><td><code>{esc(p)}</code></td><td data-i18n="{ds_key_map.get(p, "")}">{esc(lbl)}</td><td class="mono">{esc(dt)}</td></tr>'
        for p, lbl, dt in fresh
    )
    latest_verified = max((dt for _, _, dt in fresh if dt and dt != "—"), default="—")
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="index.html">NEXA Skills</a> / <span data-i18n="status_crumb">系统状态与工程透明</span></div>
<h1><span data-i18n="status_h1_pre">透明度与</span><span class="grad" data-i18n="status_h1_grad">系统状态</span></h1>
<div class="en" data-i18n="status_sub">实时 MCP 健康探测 · 数据新鲜度 · NEXA Care 医学审核进度 · 工程规范</div>
<p class="desc" data-i18n="status_desc">AI-Native 医疗基础设施的第一条原则是可验证、不隐瞒：实时探测线上 MCP、公开每一份数据的核实日期，并如实展示 NEXA Care 医学审核进度。</p>
</div></section>
<section class="block" style="padding:56px 0 80px"><div class="wrap">
<div class="status-grid">
  <div class="stat-card" id="mcp-probe" data-endpoint="{MCP_URL}">
    <div class="k" data-i18n="st_mcp_k">实时 MCP 端点</div>
    <div class="big" id="probe-state">Probing…</div>
    <div class="sm" id="probe-detail">{MCP_URL}</div>
  </div>
  <div class="stat-card">
    <div class="k" data-i18n="st_rev_k">NEXA Care 医学审核进度</div>
    <div class="big">{med_ok} / {review_total}</div>
    <div class="progress-track"><div class="progress-fill" style="width:{pct}%"></div></div>
    <div class="sm">Reviewed: {med_ok} · Scope-checked: {scope_ok} · Pending: {pend}</div>
  </div>
  <div class="stat-card">
    <div class="k" data-i18n="st_ci_k">自动校验与持续集成</div>
    <div class="big" style="color:var(--teal)" data-i18n="st_ci_big">CI 强制校验</div>
    <div class="sm"><span data-i18n="st_ci_sm">validate.py + mcp/test.mjs + 静态产物一致性校验 + 每周政策到期哨兵</span> · {esc(latest_verified)}</div>
  </div>
</div>

<h2 class="title" style="margin-top:64px;font-size:32px" data-i18n="st_fresh_title">数据核实新鲜度 · Data Freshness</h2>
<table class="tbl"><thead><tr><th data-i18n="st_tbl_ds">数据集</th><th data-i18n="st_tbl_desc">说明</th><th data-i18n="st_tbl_date">核实日期</th></tr></thead>
<tbody>{fresh_rows}</tbody></table>

<h2 class="title" style="margin-top:64px;font-size:32px" data-i18n="st_build_title">AI-Native 工程实践 · How We Build</h2>
<div class="prin" style="margin-top:20px">
  <div><div class="k">01 / CO-AUTHORED</div><h4 data-i18n="st_p1_t">人机协作开发</h4><p data-i18n="st_p1_d">由 NEXA 工程师与 AI Coding Agents 按同一套 CONTRIBUTING.md 规范协同迭代，所有变更走 PR 与自动校验。</p></div>
  <div><div class="k">02 / DETERMINISTIC</div><h4 data-i18n="st_p2_t">拒绝幻觉计算</h4><p data-i18n="st_p2_d">签证规则、费用比价与资质核验全部抽离为只读 MCP 工具，附官方来源与核实日期，由测试套件回归验证。</p></div>
  <div><div class="k">03 / AGENT-FIRST</div><h4 data-i18n="st_p3_t">对人对 AI 同源</h4><p data-i18n="st_p3_d">静态站点同时输出 llms.txt、llms-full.txt、skills.json 与 .well-known/mcp.json，方便全球 AI Agent 发现调用。</p></div>
  <div><div class="k">04 / CLINICAL REVIEW</div><h4 data-i18n="st_p4_t">NEXA Care 医学把关</h4><p data-i18n="st_p4_d">医学审核进度仅统计直接涉及临床医疗内容的 Skills，由执业医生团队审核签发并公开留痕。</p></div>
</div>
</div></section>"""
    return shell("System Status & Engineering | NEXA Skills",
                 "Live MCP status, dataset freshness, NEXA Care medical review progress, and AI-Native engineering workflow.", body, 0, canonical=f"{SITE_URL}/status.html")


def write_machine_files(skills, by_dir, ids):
    # 1. /skills.json
    manifest = {
        "name": "NEXA Medical Travel Skills",
        "version": VERSION,
        "site": SITE_URL,
        "repository": REPO,
        "mcp_endpoint": MCP_URL,
        "license": {"code": "Apache-2.0", "content": "CC-BY-4.0"},
        "counts": {
            "skills": len(skills),
            "hospital_records": sum(len(v) for v in by_dir.values()),
            "unique_hospitals": len(ids),
            "mcp_services": 4,
            "mcp_tools": 11,
        },
        "skills": [],
    }
    for s in skills:
        entry = {
            "name": s["name"],
            "title_zh": s["zh"],
            "title_en": s["en"],
            "stage": s["stage"],
            "version": str(s["meta"].get("version", "")),
            "languages": s["meta"].get("languages", []),
            "mcp": s["meta"].get("mcp"),
            "description": s["desc"],
            "url": f'{SITE_URL}/skills/{s["name"]}.html',
            "raw_url": f'{RAW_REPO}/skills/{s["name"]}/SKILL.md',
        }
        if s["review"]:
            entry.update(
                review_status=s["review"][0],
                reviewed_by=s["meta"].get("reviewed_by") or "",
                reviewed_on=str(s["meta"].get("reviewed_on") or ""),
            )
        manifest["skills"].append(entry)
    (OUT / "skills.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. /.well-known/mcp.json
    wk = OUT / ".well-known"
    wk.mkdir(parents=True, exist_ok=True)
    mcp_card = {
        "name": "nexa-medical-travel-mcp",
        "display_name": "NEXA Medical Travel MCP",
        "version": MCP_VERSION,
        "description": "Free, read-only MCP server for cross-border medical travel to China: visa & entry policy, cost checklists & quote comparison, official credential verification channels, hospital/doctor directory, and zero-PII NEXA Care consultation links.",
        "provider": {"name": "NEXA Longevity", "url": "https://nxlongevity.com"},
        "transport": "streamable-http",
        "authentication": "none (optional Bearer key for registered partner quotas)",
        "endpoint": MCP_URL,
        "routes": {
            "all": MCP_URL,
            "visa": f"{MCP_URL}/visa",
            "cost": f"{MCP_URL}/cost",
            "credentials": f"{MCP_URL}/credentials",
            "directory": f"{MCP_URL}/directory",
        },
        "tools": [
            "visa_entry_options",
            "visa_policy_sources",
            "cost_checklist",
            "cost_estimate",
            "compare_quotes",
            "credential_lookup",
            "hospital_search",
            "doctor_search",
            "nexa_consultation_link",
            "verification_guide",
            "mcp_access_application",
        ],
        "health": "https://mcp.nxlongevity.com/health",
        "openapi": "https://mcp.nxlongevity.com/openapi.json",
        "metrics": "https://mcp.nxlongevity.com/metrics",
        "partner_access": f"{SITE_URL}/partner.html",
        "documentation": f"{SITE_URL}/#mcp",
        "status": f"{SITE_URL}/status.html",
        "terms": f"{REPO}/blob/main/mcp/TERMS.md",
        "license": "Apache-2.0 (code) / CC-BY-4.0 (open data) / MCP Terms (NEXA Care directory)",
    }
    (wk / "mcp.json").write_text(json.dumps(mcp_card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. /llms.txt
    llms = [
        "# NEXA Medical Travel Skills",
        "",
        f"> Open-source AI Skills (CC BY 4.0) and free read-only MCP infrastructure (v{MCP_VERSION}, 11 tools) for cross-border medical travel to China, maintained by NEXA Longevity.",
        "",
        "## Core Boundaries",
        "- Information and workflow support ONLY. Never diagnose, prescribe, or recommend treatments. Always defer medical decisions to a licensed physician.",
        "- Never guess visa policies, prices, or hospital credentials. Use the live MCP server and cite official sources + verified/as-of dates.",
        "- Attribution required: \"Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)\".",
        "",
        "## Machine-Readable Endpoints",
        f"- Full catalog for LLMs: {SITE_URL}/llms-full.txt",
        f"- Skills JSON manifest: {SITE_URL}/skills.json",
        f"- MCP discovery card (v{MCP_VERSION}, 11 tools): {SITE_URL}/.well-known/mcp.json",
        f"- Live MCP endpoint (Streamable HTTP, no auth; optional Bearer key): {MCP_URL}",
        "- OpenAPI 3.1 REST bridge (Coze / Dify / n8n / REST clients): https://mcp.nxlongevity.com/openapi.json",
        f"- MCP Terms of Use (for NEXA Care directory results): {REPO}/blob/main/mcp/TERMS.md",
        f"- Partner & Registered MCP Key access: {SITE_URL}/partner.html",
        f"- Country medical travel guides ({len(GUIDE_COUNTRIES)} countries): {SITE_URL}/guides/index.html",
        f"- 8 Centers of Excellence directories (7 core specialties + spotlight {SPOTLIGHT_DIRECTION}): {SITE_URL}/specialties/index.html",
        f"- Status & data freshness: {SITE_URL}/status.html",
        "",
        "## Zero-Install Templates",
        f"- Claude Project template: {REPO}/blob/main/templates/claude-project.md",
        f"- ChatGPT & Codex Plugin guide (Skills + MCP): {REPO}/blob/main/templates/chatgpt-custom-gpt.md",
        "",
        f"## Skills ({len(skills)} total)",
    ]
    for s in skills:
        mcp_tag = f" [MCP: {s['meta']['mcp']}]" if s["meta"].get("mcp") else ""
        llms.append(f"- [{s['name']}]({RAW_REPO}/skills/{s['name']}/SKILL.md) ({s['stage']}){mcp_tag}: {s['desc']}")
    (OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")

    # 4. /llms-full.txt
    active_dirs = [d for d in DIRECTIONS if by_dir.get(d[0])]
    full = list(llms)
    full.extend([
        "",
        f"## Country Medical Travel Guides ({len(GUIDE_COUNTRIES)})",
    ] + [f"- {g['country']} ({g['native']}): {SITE_URL}/guides/{g['slug']}.html" for g in GUIDE_COUNTRIES] + [
        "",
        f"## 8 Centers of Excellence Hospital Directories ({len(active_dirs)})",
    ] + [f"- {en} ({zh}){' [Featured Spotlight]' if key == SPOTLIGHT_DIRECTION else ''}: {SITE_URL}/specialties/{key}.html" for key, zh, en, _ in active_dirs] + [
        "",
        f"## Live MCP Tools (v{MCP_VERSION} · 11 tools across 4 routes)",
        f"Endpoint: `{MCP_URL}` (routes: `/mcp`, `/mcp/visa`, `/mcp/cost`, `/mcp/credentials`, `/mcp/directory`; POST JSON-RPC 2.0, `Accept: application/json, text/event-stream`, no auth; optional `Authorization: Bearer <key>`)",
        "- `visa_entry_options(nationality, stay_days?, entry_date?, purpose?, passport_type?, destination_province?, onward_ticket?)`",
        "- `visa_policy_sources()`",
        "- `cost_checklist(direction)`",
        "- `cost_estimate(items, direction?, contingency_pct?, fx?, stay_days?)`",
        "- `compare_quotes(quotes, direction?)`",
        "- `credential_lookup(name, direction?)`",
        "- `verification_guide(target_type)`",
        "- `hospital_search(query?, city?, direction?, type?, locale?, limit?)`",
        "- `doctor_search(query?, direction?, city?, hospital?, locale?)`",
        "- `nexa_consultation_link(lang?)`",
        "- `mcp_access_application()`",
        "",
        "## Verified Hospital Knowledge Base",
        f"- {sum(len(v) for v in by_dir.values())} specialty records across {len(ids)} unique hospitals across {len(active_dirs)} Centers of Excellence (Fudan 2023 Hospital Specialty Reputation Rankings + NATCM 2025 Dual-Center TCM Hospitals).",
        f"- Source YAML files: {REPO}/tree/main/data/hospitals",
    ])
    (OUT / "llms-full.txt").write_text("\n".join(full) + "\n", encoding="utf-8")

    # 5. /sitemap.xml & /robots.txt
    urls = [
        f"{SITE_URL}/",
        f"{SITE_URL}/partner.html",
        f"{SITE_URL}/status.html",
        f"{SITE_URL}/guides/index.html",
        f"{SITE_URL}/specialties/index.html",
    ] + [f"{SITE_URL}/guides/{g['slug']}.html" for g in GUIDE_COUNTRIES] + [
        f"{SITE_URL}/specialties/{key}.html" for key, _, _, _ in active_dirs
    ] + [
        f"{SITE_URL}/skills/{s['name']}.html" for s in skills
    ]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{esc(u)}</loc></url>")
    sm.append("</urlset>\n")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")


def load_visa_data():
    return json.loads((ROOT / "mcp" / "data" / "visa.json").read_text(encoding="utf-8"))


def guides_index_page(visa):
    u_set = {x["country"] for x in visa["unilateral_visa_free"]}
    m_set = {x["country"] for x in visa["mutual_exemption_ordinary"]}
    cards = []
    for g in GUIDE_COUNTRIES:
        c = g["country"]
        if c in m_set:
            tag_key, tag_zh = "tag_mutual", "普通护照互免签证 →"
        elif c in u_set:
            tag_key, tag_zh = "tag_unilateral", "单方面免签政策 →"
        else:
            tag_key, tag_zh = "tag_visa_req", "需提前申办签证 →"
        reg_key = f'reg_{g["region"]}'
        cards.append(
            f'<a class="guide-card" href="{g["slug"]}.html">'
            f'<div class="top"><span class="reg" data-i18n="{esc(reg_key)}">{esc(g["region"])}</span><span class="tag">{esc(g["lang_badge"])}</span></div>'
            f'<h3>{esc(c)} · {esc(g["zh"])}</h3><div class="nat">{esc(g["native"])}</div>'
            f'<p>{esc(g["local_summary"])}</p>'
            f'<div class="go" data-i18n="{tag_key}">{esc(tag_zh)}</div></a>'
        )
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="../index.html">NEXA Skills</a> / <span data-i18n="guides_crumb">全球国家指南</span></div>
<h1><span data-i18n="guides_h1_pre">全球赴华就医</span><span class="grad" data-i18n="guides_h1_grad">国家指南</span></h1>
<div class="en"><span data-i18n="guides_sub">{len(GUIDE_COUNTRIES)} 国官方核实赴华就医与入境指南 · 覆盖东盟、中亚、中东、欧亚及欧美重点客源地</span> · {esc(visa["as_of"])}</div>
<p class="desc" data-i18n="guides_desc">重点覆盖中国周边邻国、东盟、中亚、中东及友好国家的结构化赴华就医指南：每页直接由已核实的 mcp/data/visa.json 与 data/hospitals/ 自动生成，全部标注官方来源与核实日期。</p>
</div></section>
<section class="block" style="padding:48px 0 80px"><div class="wrap">
<div class="guide-grid">{"".join(cards)}</div>
</div></section>"""
    return shell(f"China Medical Travel Guides ({len(GUIDE_COUNTRIES)} Countries) | NEXA Skills",
                 "Sourced China medical travel entry policy and hospital guides for Singapore, Malaysia, Thailand, Indonesia, Vietnam, UAE, Saudi Arabia, Qatar, Russia, Kazakhstan, Uzbekistan, Belarus, Australia, France, Spain, and US citizens.", body, 1, canonical=f"{SITE_URL}/guides/index.html")


def guide_local_lang(g):
    badge = g.get("lang_badge", "")
    if "العربية" in badge:
        return "ar"
    if "Русский" in badge:
        return "ru"
    if "Español" in badge:
        return "es"
    if "Français" in badge:
        return "fr"
    if "中文" in badge:
        return "zh"
    return None


def guide_country_page(g, visa, by_dir):
    c = g["country"]
    as_of = visa["as_of"]
    sources = visa["sources"]
    u_map = {x["country"]: x for x in visa["unilateral_visa_free"]}
    m_map = {x["country"]: x for x in visa["mutual_exemption_ordinary"]}
    routes = []
    used_src_ids = set()
    faq_answer = f"As of {as_of}, {c} citizens should check official Chinese embassy visa requirements for planned medical treatment."

    if c in m_map:
        m = m_map[c]
        used_src_ids.add(m["source"])
        faq_answer = f"As of {as_of}, {c} holds a mutual visa exemption agreement with China for ordinary passports (in force since {m['in_force_since']}). Always confirm with the Chinese embassy whether planned hospitalisation or longer treatment requires a dedicated visa."
        routes.append(
            f'<div class="route-box hi"><h3 data-i18n="route_mutual_title">普通护照互免签证 · Mutual Visa Exemption</h3>'
            f'<p>In force since <b>{esc(m["in_force_since"])}</b>. {esc(m["max_days_note"])}</p>'
            f'<p style="margin-top:8px;color:#ffb86b" data-i18n="route_mutual_warn">⚠ 就医边界提示：即使是互免签证国家，计划住院、手术或较长疗程前，请务必向中国使领馆确认是否需办理医疗签证或居留许可。</p></div>'
        )
    if c in u_map:
        u = u_map[c]
        used_src_ids.add(u["source"])
        purposes = ", ".join(u.get("purposes", []))
        faq_answer = f"As of {as_of}, {c} is eligible for China's unilateral {u['max_days']}-day visa-free policy (valid until {u['valid_until']}), but published purposes ({purposes}) do not explicitly list medical treatment; applying for a visa is advised for planned clinical care."
        routes.append(
            f'<div class="route-box hi"><h3><span data-i18n="route_unilateral_title">单方面免签政策 · Unilateral Visa-Free</span> ({u["max_days"]}d)</h3>'
            f'<p>Valid until <b>{esc(u["valid_until"])}</b>. Published eligible purposes: <code>{esc(purposes)}</code>.</p>'
            f'<p style="margin-top:8px;color:#ffb86b" data-i18n="route_unilateral_warn">⚠ 就医与到期风险：公开的单方面免签事由未明确列举「就医治疗」，且跨政策截止日期的行程需提前确认延期公告或申办签证。</p></div>'
        )
    if not routes:
        faq_answer = f"As of {as_of}, {c} is not on China's unilateral or ordinary-passport mutual visa-exemption lists in this dataset. Citizens should apply for a visa with hospital invitation documents (or verify 240-hour transit eligibility for short stopovers)."
        routes.append(
            f'<div class="route-box warn"><h3 data-i18n="route_req_title">需提前申办赴华签证 · Visa Required</h3>'
            f'<p data-i18n="route_req_desc">本数据集核实范围内该国不在单方面或普通护照互免名单内。建议持医院邀请函向中国使领馆或官方签证申请服务中心申办对应签证。</p></div>'
        )

    t240 = visa["transit_240h"]
    used_src_ids.add(t240["source"])
    routes.append(
        f'<div class="route-box"><h3 data-i18n="route_t240_title">240 小时过境免签（需核实资格）· 240-Hour Transit</h3>'
        f'<p data-i18n="route_t240_desc">适用于持联程客票前往第三国/地区的符合条件国家旅客（覆盖 {t240["countries_count"]} 国、{t240["ports_count"]} 个口岸）。如需依赖过境免签，请先核实国家移民管理局最新名单。</p></div>'
    )
    routes.append(
        f'<div class="route-box"><h3 data-i18n="route_fallback_title">申请正式签证（最稳妥方案）· Apply for a Visa</h3>'
        f'<p data-i18n="route_fallback_desc">适用于计划住院、手术、多周期肿瘤/血液病/康复治疗，或任何超出短期免签停留天数的行程。</p></div>'
    )

    loc_code = guide_local_lang(g)
    loc_html = ""
    if loc_code and loc_code in LOCAL_GUIDANCE:
        lg = LOCAL_GUIDANCE[loc_code]
        lis = "".join(f"<li style='margin:6px 0'>{esc(item)}</li>" for item in lg["items"])
        loc_html = (
            f'<div class="route-box hi" dir="{lg["dir"]}" style="margin:28px 0">'
            f'<h3>{esc(lg["title"])}</h3>'
            f'<ul style="margin:10px 0 0;padding-inline-start:20px;color:#cfd6e6;font-size:14.5px;line-height:1.75">{lis}</ul></div>'
        )

    src_items = []
    for sid in sorted(used_src_ids):
        s = sources.get(sid)
        if s:
            src_items.append(f'<li><a href="{esc(s["url"])}">{esc(s["title"])}</a> <span class="mono" style="color:var(--dim)">({esc(sid)})</span></li>')

    hosp_rows = []
    for key, zh, en, _ in DIRECTIONS:
        recs = by_dir.get(key)
        if not recs:
            continue
        top3 = " · ".join(f'{esc(r["name_zh"])} ({esc(r["city"])})' for r in recs[:3])
        spot = ' <span class="badge">★ Spotlight</span>' if key == SPOTLIGHT_DIRECTION else ""
        hosp_rows.append(
            f'<tr><td><a href="../specialties/{key}.html" style="color:var(--teal);text-decoration:none">'
            f'<b data-i18n="dir_{key}">{esc(zh)}</b></a>{spot}<br><span style="color:var(--dim);font-size:12px">{esc(en)}</span></td><td>{top3}</td></tr>'
        )

    mcp_prompt = f'Use NEXA MCP ({MCP_URL}) tool visa_entry_options for nationality "{c}" (purpose: medical) and help prepare a cross-border medical travel checklist for China.'
    guide_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "name": f"Medical Travel to China for {c} Citizens",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"Do {c} citizens need a visa for medical travel to China?",
                "acceptedAnswer": {"@type": "Answer", "text": faq_answer},
            },
            {
                "@type": "Question",
                "name": "How can AI agents verify China entry policies and hospital credentials?",
                "acceptedAnswer": {"@type": "Answer", "text": f"Connect to the free read-only NEXA Medical Travel MCP server at {MCP_URL} (tools: visa_entry_options, credential_lookup, cost_checklist)."},
            },
        ],
    }
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="../index.html">NEXA Skills</a> / <a href="index.html" data-i18n="guides_crumb">全球国家指南</a> / {esc(c)}</div>
<h1><span data-i18n="guide_h1_pre">赴华就医核实指南：</span><span class="grad">{esc(c)}</span></h1>
<div class="en">{esc(g["native"])} · {esc(g["zh"])} · Verified {esc(as_of)}</div>
<p class="desc">{esc(g["local_summary"])}</p>
<div class="copy-row" style="margin-top:20px">
  <a class="btn primary" href="../index.html#playground" data-i18n="guide_cta_pg">⚡ 在线试用 MCP →</a>
  <a class="btn ghost" href="../partner.html" data-i18n="guide_cta_partner">机构合作 / 注册 MCP Key</a>
  <button type="button" class="copy-btn" data-copy="{esc(mcp_prompt)}" data-i18n="guide_cta_copy">复制 AI 核查提示词</button>
</div>
</div></section>
<section class="block" style="padding:48px 0 80px"><div class="wrap">
{loc_html}
<h2 class="title" style="font-size:30px" data-i18n="guide_s1_title">1. 入境与签证路径 · Entry &amp; Visa Pathways</h2>
<p class="sub" style="margin-bottom:24px"><span data-i18n="guide_s1_sub">直接生成自已核实的 mcp/data/visa.json。出发前请务必与中国驻当地使领馆复核最新政策。</span> (as_of {esc(as_of)})</p>
{"".join(routes)}

<h2 class="title" style="font-size:30px;margin-top:56px" data-i18n="guide_s2_title">2. 八大卓越专科参考医院 · Centers of Excellence</h2>
<p class="sub" style="margin-bottom:16px" data-i18n="guide_s2_sub">覆盖 7 大常设专科（含中医·整合与生活方式医学）与本期阶段重点专题（血液病）。点击任意专科查看完整官方来源清单。</p>
<table class="tbl"><thead><tr><th data-i18n="tbl_center">临床专科</th><th data-i18n="tbl_ref_hosp">参考医院（示例）</th></tr></thead><tbody>{"".join(hosp_rows)}</tbody></table>

<h2 class="title" style="font-size:30px;margin-top:56px" data-i18n="guide_s3_title">3. 本行程推荐调用的 Skills</h2>
<div class="tpl-grid">
  <a class="tpl" href="../skills/visa-entry-policy.html"><div class="k">Travel · MCP</div><h4 data-i18n="rec_visa_t">签证与入境政策核查 →</h4><p data-i18n="rec_visa_d">核查具体入境日期、停留天数与政策到期风险。</p></a>
  <a class="tpl" href="../skills/china-payment-readiness.html"><div class="k">Travel · Payment</div><h4 data-i18n="rec_pay_t">来华支付准备 →</h4><p data-i18n="rec_pay_d">来华前境外银行卡绑定微信/支付宝与医院支付准备。</p></a>
  <a class="tpl" href="../skills/second-opinion-prep.html"><div class="k">Assess · Clinical</div><h4 data-i18n="rec_so_t">第二诊疗意见准备 →</h4><p data-i18n="rec_so_d">整理英文/母语病历、影像与问题清单，避免漏项。</p></a>
</div>

<h2 class="title" style="font-size:24px;margin-top:56px" data-i18n="guide_s4_title">官方核实来源 · Official Sources Checked</h2>
<ul style="color:var(--muted);line-height:1.9">{"".join(src_items)}</ul>
</div></section>"""
    return shell(f"Medical Travel to China for {c} Citizens ({g['zh']}) | NEXA Skills",
                 f"Verified China entry policy, visa risks, and reference hospitals across 8 Centers of Excellence for {c} citizens traveling to China for medical care (as of {as_of}).", body, 1, canonical=f"{SITE_URL}/guides/{g['slug']}.html", json_ld=guide_ld)


def specialties_index_page(by_dir):
    cards = []
    for key, zh, en, spec in DIRECTIONS:
        recs = by_dir.get(key)
        if not recs:
            continue
        cities = sorted({r["city"] for r in recs})
        is_spot = key == SPOTLIGHT_DIRECTION
        style = ' style="border-color:rgba(46,230,200,.45);background:rgba(46,230,200,.04)"' if is_spot else ""
        top_html = f'<span class="reg" data-i18n="spotlight_badge">★ {SPOTLIGHT_LABEL}</span>' if is_spot else f'<span class="reg">{len(recs)} Hospitals</span>'
        cards.append(
            f'<a class="guide-card" href="{key}.html"{style}>'
            f'<div class="top">{top_html}<span class="tag">{esc(spec or "")}</span></div>'
            f'<h3 data-i18n="dir_{key}">{esc(zh)}</h3><div class="nat">{esc(en)}</div>'
            f'<p>{len(recs)} hospitals · {", ".join(cities[:4])}{"…" if len(cities) > 4 else ""}</p>'
            f'<div class="go" data-i18n="centers_view_all">查看全部参考医院 →</div></a>'
        )
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="../index.html">NEXA Skills</a> / <span data-i18n="centers_crumb">卓越专科</span></div>
<h1><span data-i18n="centers_h1_pre">中国八大</span><span class="grad" data-i18n="centers_h1_grad">卓越专科医院库</span></h1>
<div class="en" data-i18n="centers_sub">7 大常设临床专科 + 1 个阶段重点轮换专题（本期：血液病）</div>
<p class="desc" data-i18n="centers_desc">对标国际 Centers of Excellence（卓越专科）体系：7 大常设专科覆盖肿瘤、心脑血管、生殖、体检与长寿、骨科、医美及「中医·整合与生活方式医学」；第 8 席为阶段重点轮换专题（本期：血液病）。全部记录取自官方权威公开名单，仅作参考，不构成临床推荐。</p>
</div></section>
<section class="block" style="padding:48px 0 80px"><div class="wrap">
<div class="guide-grid">{"".join(cards)}</div>
</div></section>"""
    return shell("China 8 Centers of Excellence — Sourced Hospital Directories | NEXA Skills",
                 "Verified Chinese hospital directories across 8 Centers of Excellence: oncology, cardio-cerebrovascular, reproductive medicine, check-ups & longevity, orthopedics, aesthetics, integrative & lifestyle medicine (TCM), and spotlight hematology.", body, 1, canonical=f"{SITE_URL}/specialties/index.html")


def specialty_page(key, zh, en, spec, recs):
    is_ranked = any((r.get("ranking") or {}).get("rank") for r in recs)
    is_spot = key == SPOTLIGHT_DIRECTION
    rows = []
    ld_items = []
    for idx, r in enumerate(recs):
        rk = (r.get("ranking") or {}).get("rank")
        pos = rk if isinstance(rk, int) else idx + 1
        col1_html = f'<td class="mono">#{rk:02d}</td>' if isinstance(rk, int) else '<td class="mono" data-i18n="tcm_dual_center">国家双中心</td>'
        name_en = r.get("name_en") or ""
        src_url = r.get("source_url") or ""
        ver = str(r.get("verified_on") or "")
        rows.append(
            f'<tr>{col1_html}'
            f'<td><b>{esc(r["name_zh"])}</b><br><span style="color:var(--dim);font-size:12.5px">{esc(name_en)}</span></td>'
            f'<td>{esc(r["city"])}</td><td class="mono">{esc(r.get("type",""))}</td>'
            f'<td class="mono"><a href="{esc(src_url)}" style="color:var(--teal)">Source</a> · {esc(ver)}</td></tr>'
        )
        ld_items.append({"@type": "ListItem", "position": pos, "name": f'{r["name_zh"]} ({name_en})' if name_en else r["name_zh"]})
    prompt = f'Use NEXA MCP ({MCP_URL}) tool cost_checklist(direction="{key}") and credential_lookup(direction="{key}") to prepare a sourced {en.lower()} care plan in China.'
    spec_ld = {
        "@context": "https://schema.org",
        "@type": "MedicalWebPage",
        "name": f"China {en} Hospitals ({zh}) — Sourced Reference List",
        "url": f"{SITE_URL}/specialties/{key}.html",
        "mainEntity": {"@type": "ItemList", "itemListElement": ld_items},
    }
    spot_banner = (
        f'<div class="route-box hi" style="margin-bottom:24px"><h3 data-i18n="spec_spot_title">★ 阶段重点专题 · 本期聚焦：血液病专科</h3>'
        f'<p data-i18n="spec_spot_desc">第 8 卓越专科席位为 NEXA 阶段轮换专题，本期重点推广血液病（Hematology），覆盖白血病、淋巴瘤、多发性骨髓瘤、CAR-T 与造血干细胞移植的费用核查清单与官方参考医院。</p></div>'
        if is_spot else ""
    )
    first_col_key = "tbl_rank" if is_ranked else "tbl_designation"
    first_col_zh = "排名" if is_ranked else "官方认定"
    desc_key = "spec_desc_ranked" if is_ranked else "spec_desc_unranked"
    desc_zh = UI_I18N["zh"][desc_key]
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="../index.html">NEXA Skills</a> / <a href="index.html" data-i18n="centers_crumb">卓越专科</a> / {esc(key)}</div>
<h1><span data-i18n="spec_h1_pre">中国参考医院目录：</span><span class="grad" data-i18n="dir_{key}">{esc(zh)}</span></h1>
<div class="en">{esc(en)} · {esc(spec or "")} · {len(recs)} Verified Hospitals</div>
<p class="desc" data-i18n="{desc_key}">{esc(desc_zh)}</p>
<div class="copy-row" style="margin-top:20px">
  <a class="btn primary" href="../index.html#playground" data-i18n="spec_cta_pg">⚡ 在线试用 MCP →</a>
  <a class="btn ghost" href="../partner.html" data-i18n="spec_cta_partner">机构对接 / 注册 MCP Key</a>
  <button type="button" class="copy-btn" data-copy="{esc(prompt)}" data-i18n="spec_cta_copy">复制 AI 专科核查提示词</button>
</div>
</div></section>
<section class="block" style="padding:48px 0 80px"><div class="wrap">
{spot_banner}
<table class="tbl"><thead><tr><th data-i18n="{first_col_key}">{first_col_zh}</th><th data-i18n="tbl_hospital">医院名称</th><th data-i18n="tbl_city">城市</th><th data-i18n="tbl_type">医院类型</th><th data-i18n="tbl_source">来源与核实日期</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
<div class="tpl-grid" style="margin-top:36px">
  <a class="tpl" href="../skills/hospital-lookup.html"><div class="k">Skill · Lookup</div><h4 data-i18n="spec_card1_t">医生与机构档案查询 →</h4><p data-i18n="spec_card1_d">按城市或专科查找医院，核对记录来源与时效。</p></a>
  <a class="tpl" href="../skills/cost-estimate.html"><div class="k">Skill · MCP</div><h4 data-i18n="spec_card2_t">费用预估与报价漏项核查 →</h4><p data-i18n="spec_card2_d">用 MCP 检查该专科常见费用项与书面报价漏项。</p></a>
  <a class="tpl" href="../guides/index.html"><div class="k">Global · 16 Countries</div><h4 data-i18n="spec_card3_t">16 国赴华入境指南 →</h4><p data-i18n="spec_card3_d">查看不同国籍的免签/签证政策与就医风险。</p></a>
</div>
</div></section>"""
    return shell(f"China {en} Hospitals ({zh}) | NEXA Skills",
                 f"Sourced list of {len(recs)} Chinese {en.lower()} hospitals with official sources, verified dates, and live MCP tools.", body, 1, canonical=f"{SITE_URL}/specialties/{key}.html", json_ld=spec_ld)


def partner_page(skill_count):
    body = f"""
<section class="doc-hero"><div class="wrap">
<div class="crumb"><a href="index.html">NEXA Skills</a> / <span data-i18n="partner_crumb">机构合作与注册 MCP Key</span></div>
<h1><span data-i18n="partner_h1_pre">机构注册 </span><span class="grad" data-i18n="partner_h1_grad">MCP Key 与平台合作</span></h1>
<div class="en" data-i18n="partner_sub">公开免费只读 MCP → 机构注册 MCP Key → NEXA Care 跨境医疗履约平台</div>
<p class="desc" data-i18n="partner_desc">所有公开 Skills 与基础只读 MCP 永久免费免登录使用。面向海外跨境医疗机构、诊所、保险 TPA 与中国合作医院，提供注册 MCP Key 绑定、独立月度配额与 NEXA Care 跨境履约对接。</p>
<div class="copy-row" style="margin-top:20px">
  <a class="btn primary" href="https://mcp.nxlongevity.com/apply" data-i18n="partner_cta_apply">申请注册 MCP Key (NEXA Care) →</a>
  <a class="btn ghost" href="{LINKEDIN_URL}" data-i18n="partner_cta_li">通过 NEXA LinkedIn 联系合作</a>
  <a class="btn ghost" href="{REPO}/discussions" data-i18n="partner_cta_disc">GitHub Discussions 咨询</a>
</div>
</div></section>
<section class="block" style="padding:48px 0 80px"><div class="wrap">
<div class="status-grid" style="margin-top:0">
  <div class="stat-card">
    <div class="k" data-i18n="p_t1_k">层级 01 · 公开免费</div>
    <div class="big" style="color:var(--teal)" data-i18n="p_t1_big">免费开放</div>
    <div class="sm" style="margin-bottom:14px" data-i18n="p_t1_sm">免登录直接使用 · 适合个人顾问与开发者</div>
    <ul style="color:var(--muted);padding-inline-start:18px;font-size:14px;line-height:1.8;margin:0">
      <li data-i18n="p_t1_li1">{skill_count} 个开源工作流（CC BY 4.0），含分阶段验证项</li>
      <li data-i18n="p_t1_li2">全部公开只读 MCP（签证、比价、八大卓越专科名单）</li>
      <li data-i18n="p_t1_li3">即用 Claude Project 与 ChatGPT / Codex 插件指南</li>
    </ul>
  </div>
  <div class="stat-card" style="border-color:rgba(46,230,200,.4);background:rgba(46,230,200,.04)">
    <div class="k" data-i18n="p_t2_k">层级 02 · 注册 MCP Key</div>
    <div class="big" data-i18n="p_t2_big">机构注册 Key</div>
    <div class="sm" style="margin-bottom:14px" data-i18n="p_t2_sm">审核开通 · 回收算力成本 · 优先开放专有能力</div>
    <ul style="color:var(--muted);padding-inline-start:18px;font-size:14px;line-height:1.8;margin:0">
      <li data-i18n="p_t2_li1">专属 Authorization: Bearer Key（SHA-256 哈希校验）</li>
      <li data-i18n="p_t2_li2">独立月度配额与 GET /metrics/me 用量自查（零患者隐私）</li>
      <li data-i18n="p_t2_li3">优先内测 NEXA Care 专有医生与医院目录 MCP</li>
    </ul>
  </div>
  <div class="stat-card">
    <div class="k" data-i18n="p_t3_k">层级 03 · NEXA Care 平台</div>
    <div class="big" data-i18n="p_t3_big">平台深度合作</div>
    <div class="sm" style="margin-bottom:14px" data-i18n="p_t3_sm">面向高业务量海外买家与中国合作医疗机构</div>
    <ul style="color:var(--muted);padding-inline-start:18px;font-size:14px;line-height:1.8;margin:0">
      <li data-i18n="p_t3_li1">直连 NEXA Care 全流程国际患者履约与医学审核</li>
      <li data-i18n="p_t3_li2">中国三甲/民营/外资医院国际部与多语种医生匹配</li>
      <li data-i18n="p_t3_li3">面向海外渠道、转诊经纪与保险 TPA 的定制化合作协议</li>
    </ul>
  </div>
</div>

<h2 class="title" style="font-size:28px;margin-top:56px" data-i18n="partner_how_title">如何使用注册 MCP Key</h2>
<div class="term" style="margin-top:16px" dir="ltr"><div class="bar"><i></i><i></i><i></i><span>Bearer Auth + Self-Check Quota</span></div><pre><span class="c-dim"># 1 · Call any MCP tool with your registered key (tracks org quota, zero patient PII)</span>
<span class="c-t">$</span> curl -s -X POST {MCP_URL} \\
    -H "Authorization: Bearer &lt;YOUR_NEXA_MCP_KEY&gt;" \\
    -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \\
    -d '{{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{{"name":"visa_entry_options","arguments":{{"nationality":"Singapore"}}}}}}'

<span class="c-dim"># 2 · Check monthly usage and remaining quota anytime</span>
<span class="c-t">$</span> curl -s https://mcp.nxlongevity.com/metrics/me -H "Authorization: Bearer &lt;YOUR_NEXA_MCP_KEY&gt;"</pre></div>

<div class="route-box" style="margin-top:28px">
  <h3 data-i18n="partner_req_title">如何申请开通？</h3>
  <p data-i18n="partner_req_desc">点击上方「申请注册 MCP Key」（对接 NEXA Care 审核队列），或直接通过 NEXA Longevity LinkedIn 官方主页留言提供 4 项信息：机构名称、所在国家/地区、月均跨境咨询量、重点关注临床专科。审核通过后将为您签发专属 Key。</p>
</div>
</div></section>"""
    return shell("Partner & Registered MCP Key Access | NEXA Skills",
                 "Apply for a NEXA Registered MCP API Key or cross-border medical travel partnership with NEXA Care.", body, 0, canonical=f"{SITE_URL}/partner.html")


def main():
    skills = load_skills()
    translations = {
        lang: {key: label.replace("{skill_count}", str(len(skills)))
               for key, label in labels.items()}
        for lang, labels in UI_I18N.items()
    }
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "skills").mkdir(parents=True)
    (OUT / "guides").mkdir(parents=True)
    (OUT / "specialties").mkdir(parents=True)
    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    i18n_js = "window.NEXA_I18N=" + json.dumps(translations, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (OUT / "i18n.js").write_text(i18n_js, encoding="utf-8")
    # Homepage assets can change between catalog releases.
    asset_id = hashlib.sha256((CSS + i18n_js).encode()).hexdigest()[:12]
    (OUT / "CNAME").write_text("skills.nxlongevity.com\n")
    (OUT / ".nojekyll").write_text("")
    brand_dir = ROOT / "assets" / "brand"
    if (brand_dir / "nexa-skills-mark.svg").exists():
        shutil.copy2(brand_dir / "nexa-skills-mark.svg", OUT / "favicon.svg")
    if (brand_dir / "png" / "nexa-skills-mark-180.png").exists():
        shutil.copy2(brand_dir / "png" / "nexa-skills-mark-180.png", OUT / "apple-touch-icon.png")
    if (brand_dir / "png" / "nexa-skills-og-1200x630.png").exists():
        shutil.copy2(brand_dir / "png" / "nexa-skills-og-1200x630.png", OUT / "og.png")
    by_dir, cities, ids = load_data()
    visa = load_visa_data()
    for s in skills:
        (OUT / "skills" / f'{s["name"]}.html').write_text(skill_page(s), encoding="utf-8")
    (OUT / "guides" / "index.html").write_text(guides_index_page(visa), encoding="utf-8")
    for g in GUIDE_COUNTRIES:
        (OUT / "guides" / f'{g["slug"]}.html').write_text(guide_country_page(g, visa, by_dir), encoding="utf-8")
    (OUT / "specialties" / "index.html").write_text(specialties_index_page(by_dir), encoding="utf-8")
    spec_count = 0
    for key, zh, en, spec in DIRECTIONS:
        recs = by_dir.get(key)
        if recs:
            (OUT / "specialties" / f"{key}.html").write_text(specialty_page(key, zh, en, spec, recs), encoding="utf-8")
            spec_count += 1
    (OUT / "index.html").write_text(index_page(skills, by_dir, cities, ids, asset_id), encoding="utf-8")
    (OUT / "partner.html").write_text(partner_page(len(skills)), encoding="utf-8")
    (OUT / "status.html").write_text(status_page(skills, by_dir, ids), encoding="utf-8")
    write_machine_files(skills, by_dir, ids)
    print(f"Built {len(skills)} skill pages, {len(GUIDE_COUNTRIES)} country guides, {spec_count} medical centers, partner.html, status.html, i18n.js, sitemap, machine endpoints, {sum(len(v) for v in by_dir.values())} records, {len(ids)} hospitals")


if __name__ == "__main__":
    main()
