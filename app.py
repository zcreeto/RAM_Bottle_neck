# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║   RAM INDUSTRY SUPPLY CHAIN — OSCM DASHBOARD                               ║
# ║   Streamlit App  |  Google Colab Compatible                                 ║
# ║   FORE School of Management  |  Instructor: Nandan Kumar Singh              ║
# ║   Analysis Period: Jul–Nov 2024  |  Research updated Feb 2026               ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
#
# ─── GOOGLE COLAB SETUP ──────────────────────────────────────────────────────
# Run these cells in Colab BEFORE running the app:
#
#   Cell 1 – Install dependencies:
#   !pip install streamlit plotly pandas numpy
#
#   Cell 2 – Install tunnel (choose one):
#   !pip install pyngrok          # Option A: ngrok (needs free account token)
#   !npm install -g localtunnel   # Option B: localtunnel (no account needed)
#
#   Cell 3 – Write app to file (paste this entire script):
#   %%writefile app.py
#   [paste this file content]
#
#   Cell 4A – Run with ngrok:
#   from pyngrok import ngrok
#   import subprocess, time
#   ngrok.set_auth_token("YOUR_TOKEN_HERE")   # get free token at ngrok.com
#   proc = subprocess.Popen(["streamlit", "run", "app.py", "--server.port", "8501"])
#   time.sleep(3)
#   tunnel = ngrok.connect(8501)
#   print("▶ App URL:", tunnel.public_url)
#
#   Cell 4B – Run with localtunnel (no token needed):
#   import subprocess, time, threading
#   proc = subprocess.Popen(["streamlit","run","app.py","--server.port","8501",
#                            "--server.headless","true"])
#   time.sleep(4)
#   lt = subprocess.Popen(["npx","localtunnel","--port","8501"],
#                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
#   time.sleep(3)
#   url = lt.stdout.readline().decode().strip().split("url: ")[-1]
#   print("▶ App URL:", url)
#
# ─── STREAMLIT CLOUD DEPLOYMENT ──────────────────────────────────────────────
# 1. Push this file + requirements.txt to a public GitHub repo
# 2. Go to share.streamlit.io → "New app" → connect your repo
# 3. Set Main file path: app.py
# 4. Deploy — no other config needed
# ─────────────────────────────────────────────────────────────────────────────

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import math

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RAM Supply Chain — OSCM Dashboard",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── GLOBAL CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Import monospace font */
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;600;700&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

  /* Global dark background */
  .stApp { background: #070B12; color: #C8D6E5; }
  .main .block-container { padding: 1rem 2rem 2rem; max-width: 100%; }

  /* Remove default streamlit decorations */
  #MainMenu, footer, header { visibility: hidden; }
  .stDeployButton { display: none; }

  /* Tab styling */
  .stTabs [data-baseweb="tab-list"] {
    background: #080E1C;
    border-bottom: 1px solid rgba(30,200,255,0.2);
    gap: 4px;
    padding: 0 8px;
  }
  .stTabs [data-baseweb="tab"] {
    background: transparent;
    color: rgba(200,214,229,0.45);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 3px 3px 0 0;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.5px;
    padding: 8px 14px;
    margin-bottom: 0;
  }
  .stTabs [aria-selected="true"] {
    background: rgba(30,200,255,0.12) !important;
    color: #1EC8FF !important;
    border-color: rgba(30,200,255,0.45) !important;
  }

  /* Metric cards */
  .kpi-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 4px;
    padding: 8px 12px;
    font-family: 'IBM Plex Mono', monospace;
  }
  .kpi-label { font-size: 9px; color: rgba(200,214,229,0.4); letter-spacing: 2px; margin-bottom: 4px; }
  .kpi-value { font-size: 14px; font-weight: 700; }

  /* Stage cards */
  .stage-card {
    background: rgba(14,20,32,0.95);
    border-radius: 6px;
    padding: 14px 12px;
    font-family: 'IBM Plex Mono', monospace;
    position: relative;
    height: 100%;
    cursor: pointer;
    transition: all 0.2s;
  }
  .stage-card:hover { transform: translateY(-2px); }
  .stage-label { font-size: 8px; color: rgba(200,214,229,0.3); letter-spacing: 3px; margin-bottom: 6px; }
  .stage-name { font-size: 13px; font-weight: 700; color: #E8F4FD; margin-bottom: 3px; line-height: 1.3; }
  .stage-sub { font-size: 9px; color: rgba(200,214,229,0.45); margin-bottom: 10px; line-height: 1.4; }
  .metric-row { display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.04); padding: 3px 0; }
  .metric-key { font-size: 8px; color: rgba(200,214,229,0.3); letter-spacing: 1px; }
  .metric-val { font-size: 9px; font-weight: 700; }

  /* Mitigation pill */
  .mit-pill {
    display: inline-block; font-size: 8px; padding: 2px 6px;
    border-radius: 2px; margin: 2px; letter-spacing: 0.5px; font-weight: 700;
    font-family: 'IBM Plex Mono', monospace;
  }

  /* Mitigation card */
  .mit-card {
    border-radius: 5px; padding: 12px 14px;
    font-family: 'IBM Plex Mono', monospace;
    margin-bottom: 10px;
  }
  .mit-type { font-size: 8px; font-weight: 700; letter-spacing: 1px; }
  .mit-title { font-size: 12px; font-weight: 700; color: #E8F4FD; margin: 6px 0; line-height: 1.3; }
  .mit-detail { font-size: 10px; color: rgba(200,214,229,0.7); line-height: 1.7; }
  .mit-evidence { font-size: 9px; color: rgba(200,214,229,0.35); font-style: italic; margin-top: 6px; }

  /* Roadmap phase card */
  .phase-header {
    border-radius: 5px; padding: 14px 18px;
    font-family: 'IBM Plex Mono', monospace;
    cursor: pointer; margin-bottom: 2px;
  }
  .phase-phase { font-size: 9px; font-weight: 700; letter-spacing: 2px; margin-bottom: 2px; }
  .phase-window { font-size: 14px; font-weight: 700; color: #E8F4FD; }

  /* Table styles */
  .oscm-table { width: 100%; border-collapse: collapse; font-family: 'IBM Plex Mono', monospace; font-size: 11px; }
  .oscm-table th { padding: 8px 10px; text-align: left; font-size: 9px; letter-spacing: 1.5px; color: rgba(30,200,255,0.7); border-bottom: 1px solid rgba(30,200,255,0.3); }
  .oscm-table td { padding: 8px 10px; border-bottom: 1px solid rgba(255,255,255,0.05); vertical-align: top; }
  .oscm-table tr:hover td { background: rgba(30,200,255,0.04); }

  /* Info boxes */
  .info-box {
    border-radius: 5px; padding: 12px 16px;
    font-family: 'IBM Plex Mono', monospace; font-size: 10px;
    line-height: 1.7; color: rgba(200,214,229,0.75);
    margin-bottom: 12px;
  }
  .info-box-title { font-size: 9px; font-weight: 700; letter-spacing: 2px; margin-bottom: 8px; }

  /* Util bar */
  .util-bar-bg { height: 5px; background: rgba(255,255,255,0.08); border-radius: 3px; overflow: hidden; margin-bottom: 10px; }
  .util-bar-fill { height: 100%; border-radius: 3px; }

  /* Section divider */
  .sec-divider { border: none; border-top: 1px solid rgba(30,200,255,0.15); margin: 16px 0; }

  /* Footer */
  .app-footer {
    border-top: 1px solid rgba(255,255,255,0.05); padding-top: 12px;
    font-family: 'IBM Plex Mono', monospace; font-size: 9px;
    color: rgba(200,214,229,0.2); line-height: 1.9; margin-top: 24px;
  }

  /* Critical path highlight */
  .cp-badge {
    display: inline-block; background: rgba(255,59,59,0.2);
    color: #FF3B3B; font-size: 9px; font-weight: 700;
    padding: 2px 8px; border-radius: 2px; border: 1px solid rgba(255,59,59,0.4);
    font-family: 'IBM Plex Mono', monospace; letter-spacing: 1px;
  }
  .slack-badge {
    display: inline-block; background: rgba(255,195,0,0.2);
    color: #FFC300; font-size: 9px; font-weight: 700;
    padding: 2px 8px; border-radius: 2px; border: 1px solid rgba(255,195,0,0.4);
    font-family: 'IBM Plex Mono', monospace; letter-spacing: 1px;
  }

  /* Hide streamlit expander arrows style */
  .streamlit-expanderHeader {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 12px !important;
    background: rgba(14,20,32,0.95) !important;
    color: #C8D6E5 !important;
  }
  details summary { color: #C8D6E5 !important; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════════════════════

TYPE_COLORS = {
    "IMMEDIATE":   "#FF3B3B",
    "SHORT-TERM":  "#FF8C00",
    "MEDIUM-TERM": "#FFC300",
    "LONG-TERM":   "#4CAF50",
    "DEMAND-SIDE": "#9C27B0",
}

STAGES = [
    {
        "id": 1, "at": 60.0, "ac": 1000, "util": 98.7, "demand": 987,
        "lead": "12–24 months", "severity": "CRITICAL", "bottleneck": True,
        "color": "#FF3B3B", "badge": "PRIMARY BOTTLENECK", "frozen": True,
        "name": "Wafer Fabrication", "sub": "300mm Fab — EUV/DUV Photolithography",
        "inputs": ["Silicon Wafers", "EUV Scanners", "30+ Photomasks", "Process Chemicals"],
        "cpm_slack": 0, "es": 0, "ef": 60.0, "ls": 0, "lf": 60.0,
        "mitigations": [
            {"type": "IMMEDIATE",   "horizon": "0–3 mo",   "impact": "+2–4% throughput",   "capex": "$2–5M/yr",   "new_ac": 1040,
             "title": "Shift Optimisation & Downtime Elimination",
             "detail": "Maximize equipment uptime via planned preventive maintenance windows. Optimize photomask recipe changeover times. Add weekend/night shifts at constrained EUV scanners. SK Hynix confirmed 3rd-shift EUV expansion in Q3 2025, gaining ~3% throughput.",
             "evidence": "SK Hynix Earnings Q3 2025"},
            {"type": "SHORT-TERM",  "horizon": "3–6 mo",   "impact": "+5–7% output",       "capex": "$5–20M",     "new_ac": 1070,
             "title": "Wafer Yield Improvement (85% → 92%+)",
             "detail": "Process-recipe tuning and defect density reduction via improved CMP slurry and photoresist. Moving from ~85% to 92% yield adds ~8.2% effective output without new equipment. TrendForce: yield advances drove +5–8% bit-output gains for Samsung and Micron in H1 2025.",
             "evidence": "TrendForce DRAM Market Analysis Q2 2025; Micron 10-K FY2024"},
            {"type": "SHORT-TERM",  "horizon": "3–6 mo",   "impact": "+10–15% priority",   "capex": "$50–200M",   "new_ac": 1150,
             "title": "Capacity Reservation (Take-or-Pay Contracts)",
             "detail": "Pre-pay for dedicated wafer fab slots at Samsung/SK Hynix/Micron. OpenAI Stargate model: 900,000 wafers/month secured via long-term contracts. SHI Insights (Feb 2026): lead times drop from 45+ weeks to 20–25 weeks for contracted buyers.",
             "evidence": "SHI Insights Feb 2026; OpenAI–Samsung–SK Hynix LOI Oct 2025"},
            {"type": "MEDIUM-TERM", "horizon": "6–18 mo",  "impact": "+10–20% density",    "capex": "$2–8B",      "new_ac": 1200,
             "title": "Technology Node Migration: 1β → 1γ",
             "detail": "Micron allocated $13.5B capex in 2026 specifically for 1-gamma node adoption. Samsung 1C-process advancing at P4L. Each node shrink historically yields +15–20% more bits per wafer in the same fab footprint.",
             "evidence": "TrendForce CapEx Outlook Nov 2025; Samsung earnings Jan 2026"},
            {"type": "MEDIUM-TERM", "horizon": "12–36 mo", "impact": "+15–25% capacity",   "capex": "$150–400M",  "new_ac": 1250,
             "title": "EUV Scanner Procurement (ASML High-NA)",
             "detail": "ASML's High-NA EUV (EXE:5000) enables tighter patterning, increasing transistor density. ASML reported record order backlog with 18–24 month delivery lead times. Order now to receive capacity by 2027.",
             "evidence": "ASML 2024 Annual Report; SEMI World Fab Watch 2024"},
            {"type": "LONG-TERM",   "horizon": "18–36 mo", "impact": "+30–50% long-term",  "capex": "$5–20B",     "new_ac": 1400,
             "title": "New Greenfield Fab Construction",
             "detail": "Samsung P5 (Pyeongtaek, 2028). SK Hynix M15X (utilization mid-2027, 50K wfr/mo by Q4 2026). Micron Boise (production 2027). GlobalWafers Texas fab (CHIPS Act $406M subsidy). Total DRAM capex: $53.7B (2025) → $61.3B (2026).",
             "evidence": "DCD News Jan 2026; TrendForce Oct 2025; SEMI World Fab Forecast 2025"},
        ],
    },
    {
        "id": 2, "at": 44.1, "ac": 1361, "util": 72.5, "demand": 987,
        "lead": "6–12 months", "severity": "HIGH", "bottleneck": False,
        "color": "#FF8C00", "badge": "SECONDARY BOTTLENECK", "frozen": False,
        "name": "DRAM Chip Testing & Burn-in", "sub": "ATE Electrical Test + 125°C Burn-in 48–72 hrs",
        "inputs": ["Diced DRAM Dies", "Test Sockets (DDR5)", "ATE Equipment", "Burn-in Ovens"],
        "cpm_slack": 0, "es": 60.0, "ef": 104.1, "ls": 60.0, "lf": 104.1,
        "mitigations": [
            {"type": "SHORT-TERM",  "horizon": "1–3 mo",  "impact": "+15–20% test throughput", "capex": "$5–15M",  "new_ac": 1600,
             "title": "Parallel Test Socket Density (32 → 128+)",
             "detail": "Increase DDR5 test socket arrays per ATE tester from 32 to 128+ parallel sockets. Advantest and Teradyne have released high-parallelism DDR5 test heads, reducing per-unit test time by ~4×.",
             "evidence": "Medium analyst Dec 2025; SemiEngineering 2025"},
            {"type": "SHORT-TERM",  "horizon": "3–6 mo",  "impact": "–20% burn-in time",       "capex": "$2–8M",   "new_ac": 1700,
             "title": "Accelerated HTOL Burn-in Algorithm",
             "detail": "Advanced HTOL stress at 135°C vs 125°C reduces burn-in from 72 hrs to ~58 hrs. AI-driven adaptive test sequencing (Teradyne ULTRAFLEX+) skips known-good die patterns, cutting average test time further.",
             "evidence": "Teradyne product releases 2024–2025; JEDEC JESD22-A108F standard"},
            {"type": "MEDIUM-TERM", "horizon": "6–12 mo", "impact": "+30% capacity",           "capex": "$20–60M", "new_ac": 1800,
             "title": "Additional ATE Equipment & OSAT Test Line Expansion",
             "detail": "Qualify additional OSAT partners with in-house ATE: JCET, Powertech Technology, Amkor. Build dedicated burn-in oven racks (+500 slots per line). Lead time for S2 expansion (6–12 mo) is shorter than S1 (12–24 mo) — fastest structural fix after Wafer Fab.",
             "evidence": "Amkor Technology FY2024 Annual Report"},
        ],
    },
    {
        "id": 3, "at": 51.7, "ac": 1161, "util": 85.0, "demand": 987,
        "lead": "9–12 months", "severity": "HIGH", "bottleneck": False,
        "color": "#FF8C00", "badge": "CO-BOTTLENECK", "frozen": False,
        "name": "PCB Substrate Manufacturing", "sub": "Multi-Layer Lamination, Via Drilling & Trace Etching",
        "inputs": ["FR4/BT Resin Laminate", "Copper Foil", "Via Drilling Machines", "Solder Mask"],
        "cpm_slack": 52.4, "es": 0, "ef": 51.7, "ls": 52.4, "lf": 104.1,
        "mitigations": [
            {"type": "SHORT-TERM",  "horizon": "1–6 mo",  "impact": "Supply risk –60%",    "capex": "$10–30M",  "new_ac": 1250,
             "title": "Multi-Supplier PCB Qualification (Ibiden + AT&S + Unimicron)",
             "detail": "Qualify Ibiden (Japan), Shinko (Japan), AT&S (Austria), Unimicron (Taiwan), Nan Ya PCB as alternative substrate suppliers. Dual PCB sourcing applies the same risk-pooling logic as DRAM dual sourcing: portfolio sigma drops ~29%.",
             "evidence": "NAND Research Nov 2025; OSCM Report Table 3"},
            {"type": "MEDIUM-TERM", "horizon": "6–18 mo", "impact": "+20–30% density",     "capex": "$50–150M", "new_ac": 1400,
             "title": "ABF Substrate Technology Migration",
             "detail": "Migrate from standard FR4 to Ajinomoto Build-up Film (ABF) substrates, allowing finer pitch traces required for DDR5 high-density modules. ITEQ, Panasonic, Mitsubishi Gas Chemical are primary ABF suppliers.",
             "evidence": "SemiEngineering CoWoS/substrate analysis 2025; ITEQ supplier reports"},
        ],
    },
    {
        "id": 4, "at": 48.6, "ac": 1234, "util": 80.0, "demand": 987,
        "lead": "6–9 months", "severity": "HIGH", "bottleneck": False,
        "color": "#FFC300", "badge": "SUPPORTING BOTTLENECK", "frozen": False,
        "name": "Memory Controller ICs", "sub": "TSMC N5/N7 Foundry — Supporting Logic Die",
        "inputs": ["Controller IC GDS Designs", "TSMC Foundry Capacity (N5/N7)", "Advanced Packaging"],
        "cpm_slack": 55.5, "es": 0, "ef": 48.6, "ls": 55.5, "lf": 104.1,
        "mitigations": [
            {"type": "SHORT-TERM",  "horizon": "3–6 mo",  "impact": "Geo risk –40%",       "capex": "$15–40M",  "new_ac": 1350,
             "title": "Foundry Diversification: TSMC + Samsung Foundry + JASM",
             "detail": "JASM (TSMC-Sony-Denso JV, Japan) operational Dec 2024, 55K wafers/month. Provides geographic redundancy: Korea + US + Japan. Geopolitical risk coverage shifts from NONE → GOOD per OSCM dual-sourcing model.",
             "evidence": "JASM Wikipedia; LoveChip Fab Analysis May 2025"},
            {"type": "MEDIUM-TERM", "horizon": "6–12 mo", "impact": "+20% die throughput", "capex": "$5–20M",   "new_ac": 1480,
             "title": "Controller IC Die Consolidation (Chiplet Architecture)",
             "detail": "Consolidating multiple discrete controller ICs into a single multi-function chiplet reduces total wafer area consumed per module. 20% die area reduction = +25% more die per wafer at same TSMC capacity. Rambus/Montage shipping DDR5 RCD+SPD chiplets.",
             "evidence": "Rambus DDR5 RCD product launch 2024; Montage Technology investor reports 2025"},
        ],
    },
    {
        "id": 5, "at": 36.5, "ac": 1645, "util": 60.0, "demand": 987,
        "lead": "3–6 months", "severity": "MEDIUM", "bottleneck": False,
        "color": "#4CAF50", "badge": "MILD CONSTRAINT", "frozen": False,
        "name": "Module Assembly", "sub": "OSAT — Die Attach, Reflow Soldering, ESD Packaging",
        "inputs": ["DRAM Dies (← S2)", "PCB Substrate (← S3)", "Controller ICs (← S4)", "SPD Chips (← S6)"],
        "cpm_slack": 0, "es": 104.1, "ef": 140.6, "ls": 104.1, "lf": 140.6,
        "mitigations": [
            {"type": "IMMEDIATE",   "horizon": "0–1 mo",  "impact": "Convergence risk –50%", "capex": "Minimal",   "new_ac": 1645,
             "title": "Input Buffer Synchronisation (Drum-Buffer-Rope)",
             "detail": "S5 is the convergence point of 4 input streams (S2 die, S3 PCB, S4 IC, S6 SPD). Shortage in ANY one halts assembly. Implement drum-buffer-rope scheduling. Target 2-week input buffer for each sub-component stream simultaneously.",
             "evidence": "OSCM Report Table 5; Little's Law; Sessions 2–4 drum-buffer-rope"},
            {"type": "SHORT-TERM",  "horizon": "2–6 mo",  "impact": "+25% capacity",         "capex": "$10–30M",   "new_ac": 2050,
             "title": "OSAT Partner Diversification (ASE + Amkor + JCET)",
             "detail": "Qualify additional OSAT partners. Pre-qualify now before S1 elevation generates more throughput. Amkor reported 15% capacity expansion in 2025 specifically for DRAM module assembly.",
             "evidence": "Amkor Technology FY2024 Annual Report; ASE Group investor day 2025"},
            {"type": "MEDIUM-TERM", "horizon": "6–18 mo", "impact": "+35%, –22% labour",     "capex": "$40–120M",  "new_ac": 2200,
             "title": "Assembly Automation & Robotics Upgrade",
             "detail": "Deploy robotic die-attach and reflow soldering systems (ASM Pacific, Kulicke & Soffa). Automated optical inspection (AOI) replaces manual QC, reducing false-reject rate from ~3% to <0.5%.",
             "evidence": "Kulicke & Soffa FY2024 Annual Report; SEMI Packaging Automation Report 2025"},
        ],
    },
    {
        "id": 6, "at": 39.5, "ac": 1518, "util": 65.0, "demand": 987,
        "lead": "3–4 months", "severity": "LOW", "bottleneck": False,
        "color": "#2196F3", "badge": "EMERGING CONSTRAINT", "frozen": False,
        "name": "SPD Chip Supply", "sub": "JEDEC EEPROM Serial Presence Detect",
        "inputs": ["EEPROM Dies", "SPD Firmware (JEDEC SPD 5.0)", "Low-volume IC Packaging"],
        "cpm_slack": 64.6, "es": 0, "ef": 39.5, "ls": 64.6, "lf": 104.1,
        "mitigations": [
            {"type": "IMMEDIATE",  "horizon": "0–3 mo", "impact": "Supply risk –60%", "capex": "$2–5M", "new_ac": 1800,
             "title": "SPD Supplier Diversification (Montage + Rambus + Renesas)",
             "detail": "Qualify Montage Technology (DDR5 SPD5118), Rambus (SPD Hub DDR5), Renesas (formerly IDT). DDR5 requires a more complex SPD Hub vs DDR4 — longer qualification cycle. Early dual-qualification prevents this emerging constraint from becoming critical.",
             "evidence": "Montage Technology DDR5 SPD5118 product brief; JEDEC SPD 5.0 standard"},
            {"type": "SHORT-TERM", "horizon": "2–6 mo", "impact": "3-month buffer",   "capex": "<$1M",  "new_ac": 1518,
             "title": "Strategic Safety Stock Build (3–4 Month Buffer)",
             "detail": "SPD chips are low-cost (~$0.50–1.50/unit). Building a 3–4 month safety stock costs <$1M but insulates Module Assembly for an entire quarter. Newsvendor logic: C_u (module stockout) >> C_o (SPD overage) → bias toward overstocking.",
             "evidence": "OSCM Report Section 4 Newsvendor Model; JEDEC SPD pricing data"},
        ],
    },
    {
        "id": 7, "at": 24.3, "ac": 2468, "util": 40.0, "demand": 987,
        "lead": "1–2 months", "severity": "LOW", "bottleneck": False,
        "color": "#9C27B0", "badge": "INTERMITTENT", "frozen": False,
        "name": "Logistics & Cold-chain", "sub": "ESD Packaging, Climate-Controlled Air & Sea Freight",
        "inputs": ["Assembled DDR5 Modules", "ESD Anti-static Packaging", "Cold-chain (<25°C) Transport"],
        "cpm_slack": 0, "es": 140.6, "ef": 164.9, "ls": 140.6, "lf": 164.9,
        "mitigations": [
            {"type": "IMMEDIATE",   "horizon": "0–1 mo",  "impact": "+3–4 weeks buffer",  "capex": "$5–15M",  "new_ac": 2468,
             "title": "Regional Buffer Hubs (Singapore / Amsterdam / Dallas)",
             "detail": "Pre-position 4–6 weeks of finished-goods inventory at 3 regional hubs. Rand Technology Dec 2025: 'Even a 4–6 week buffer can protect production; OEMs without partners will be at the mercy of allocation.' Eliminates 3–4 week transit time variability.",
             "evidence": "Rand Technology Dec 2025 OEM guidance; OSCM Report Phase 0 triage"},
            {"type": "SHORT-TERM",  "horizon": "1–3 mo",  "impact": "–35% lead variance", "capex": "$2–6M",   "new_ac": 2468,
             "title": "Demand Sensing & Real-time POS/VMI Data Sharing",
             "detail": "Real-time point-of-sale data sharing between OEMs and tier-1 DRAM suppliers. VMI agreement: supplier manages replenishment based on live consumption data. Reduces bullwhip amplification — the root behavioral cause of the crisis.",
             "evidence": "OSCM Report Table 10 Phase 2; SHI Insights Feb 2026"},
            {"type": "MEDIUM-TERM", "horizon": "3–12 mo", "impact": "–65% logistics cost", "capex": "$8–20M",  "new_ac": 2468,
             "title": "Air-to-Sea Modal Shift (60% Sea When Hubs Full)",
             "detail": "Diversify cold-chain carriers (DHL, FedEx Custom Critical, DB Schenker Semiconductor Express). When buffer hubs are stocked, shift 60% of volume to sea freight — cutting logistics cost by ~65% per unit. Air reserved for emergency restocks below ROP.",
             "evidence": "DHL Global Forwarding Semiconductor Logistics report 2024"},
        ],
    },
]

CPM_NODES = [
    {"id": "START", "label": "START",       "dur": 0,    "es": 0,     "ef": 0,     "ls": 0,     "lf": 0,     "slack": 0,    "critical": True,  "x": 55,  "y": 230, "color": "#1EC8FF"},
    {"id": "S1",    "label": "S1\nWafer Fab","dur": 60.0, "es": 0,     "ef": 60.0,  "ls": 0,     "lf": 60.0,  "slack": 0,    "critical": True,  "x": 195, "y": 230, "color": "#FF3B3B", "util": "98.7%"},
    {"id": "S2",    "label": "S2\nDRAM Test","dur": 44.1, "es": 60.0,  "ef": 104.1, "ls": 60.0,  "lf": 104.1, "slack": 0,    "critical": True,  "x": 365, "y": 230, "color": "#FF8C00", "util": "72.5%"},
    {"id": "S3",    "label": "S3\nPCB Sub.", "dur": 51.7, "es": 0,     "ef": 51.7,  "ls": 52.4,  "lf": 104.1, "slack": 52.4, "critical": False, "x": 195, "y": 80,  "color": "#FF8C00", "util": "85.0%"},
    {"id": "S4",    "label": "S4\nCtrl IC",  "dur": 48.6, "es": 0,     "ef": 48.6,  "ls": 55.5,  "lf": 104.1, "slack": 55.5, "critical": False, "x": 195, "y": 155, "color": "#FFC300", "util": "80.0%"},
    {"id": "S6",    "label": "S6\nSPD Chip", "dur": 39.5, "es": 0,     "ef": 39.5,  "ls": 64.6,  "lf": 104.1, "slack": 64.6, "critical": False, "x": 195, "y": 305, "color": "#2196F3", "util": "65.0%"},
    {"id": "S5",    "label": "S5\nModule Asm","dur": 36.5,"es": 104.1, "ef": 140.6, "ls": 104.1, "lf": 140.6, "slack": 0,    "critical": True,  "x": 530, "y": 230, "color": "#4CAF50", "util": "60.0%"},
    {"id": "S7",    "label": "S7\nLogistics","dur": 24.3, "es": 140.6, "ef": 164.9, "ls": 140.6, "lf": 164.9, "slack": 0,    "critical": True,  "x": 700, "y": 230, "color": "#9C27B0", "util": "40.0%"},
    {"id": "END",   "label": "END\n164.9min","dur": 0,    "es": 164.9, "ef": 164.9, "ls": 164.9, "lf": 164.9, "slack": 0,    "critical": True,  "x": 840, "y": 230, "color": "#1EC8FF"},
]

CPM_EDGES = [
    ("START","S1",True), ("START","S3",False), ("START","S4",False), ("START","S6",False),
    ("S1","S2",True), ("S2","S5",True), ("S3","S5",False), ("S4","S5",False),
    ("S6","S5",False), ("S5","S7",True), ("S7","END",True),
]

ROADMAP = [
    {"phase":"0","label":"TRIAGE","window":"0–30 days","color":"#FF3B3B","items":[
        "Order Q* = 5,137 u/wk immediately (37% above current rate). Accept spot premium — C_u ($91.50) > C_o ($69.50).",
        "Activate dual-source contracts: Samsung 50% + Micron 50%. Supply σ drops from 800 → 563 units/week (–29.6%).",
        "Build regional buffer hubs: Singapore, Amsterdam, Dallas. Target 4–6 weeks finished goods at each.",
        "Dual-qualify SPD Hub vendors (Montage + Rambus) — <$1M cost, eliminates Stage 6 emerging risk.",
        "Lock PCB substrate capacity reservation contracts — 85% utilization means supply is already tightening.",
        "Daily inventory monitoring dashboard live. Demand rationing to priority customers.",
    ]},
    {"phase":"1","label":"STABILISE","window":"1–3 months","color":"#FF8C00","items":[
        "Wafer Fab: implement shift optimisation (+3–4% throughput). Launch yield improvement program (85% → 92%).",
        "DRAM Testing: deploy parallel ATE socket upgrade (32 → 128+ sockets). S2 capacity: 1,361 → 1,700+ u/hr.",
        "Module Assembly: qualify 2nd OSAT partner (Amkor/ASE) before S1 throughput rises.",
        "Procure 28,723-unit safety stock shortfall. ROP = 43,723 units. Service level: 35% → 93%.",
        "Activate VMI + real-time POS demand sensing. Eliminate bullwhip amplification effect.",
    ]},
    {"phase":"2","label":"OPTIMISE","window":"3–12 months","color":"#FFC300","items":[
        "Wafer Fab: capacity reservation take-or-pay contracts at Samsung, SK Hynix, and Micron fabs.",
        "Wafer Fab: initiate 1β → 1γ node migration planning. Micron $13.5B capex allocated for 2026.",
        "PCB Substrate: qualify ABF suppliers (Ibiden, AT&S, Shinko). Migrate from FR4 for DDR5 density requirements.",
        "Controller IC: qualify Samsung Foundry and JASM (Japan) as geographic alternatives to TSMC.",
        "Module Assembly: deploy robotic assembly automation. AOI systems reduce false-reject rate to <0.5%.",
        "Triple sourcing: add SK Hynix to portfolio. Supply σ: 563 → 512 (–36% vs single source).",
    ]},
    {"phase":"3","label":"STRUCTURALLY RESILIENT","window":"12–36 months","color":"#4CAF50","items":[
        "Wafer Fab: EUV scanner procurement (+15–25% capacity per tool). ASML 18–24 month lead time — order now.",
        "Samsung P5 / SK Hynix M15X / Micron Boise fabs online (2027–2028). PC rises to 1,400+ u/hr.",
        "Wafer Fab target: 85% utilization (from 98.7%). Restores full variance buffer.",
        "Architecture: deploy serverless, edge computing, memory compression across OEM lines (–30–60% demand).",
        "Industry coordination: strategic stockpile and demand transparency programme with fab partners.",
        "Expected: DRAM price stabilisation H2 2027 per SoftwareSeni Jan 2026 forecast.",
    ]},
]


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def color_hex_to_rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{alpha})"

def util_color(util):
    if util >= 90: return "#FF3B3B"
    if util >= 75: return "#FF8C00"
    if util >= 60: return "#FFC300"
    return "#4CAF50"

def severity_badge(sev, color):
    bg = color_hex_to_rgba(color, 0.15)
    return f'<span style="background:{bg};color:{color};border:1px solid {color}55;font-size:9px;font-weight:700;padding:2px 7px;border-radius:2px;font-family:\'IBM Plex Mono\',monospace;letter-spacing:1px;">{sev}</span>'

def type_pill(t):
    c = TYPE_COLORS.get(t, "#888")
    bg = color_hex_to_rgba(c, 0.12)
    return f'<span class="mit-pill" style="background:{bg};color:{c};border:1px solid {c}44;">{t}</span>'


# ═══════════════════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<div style="background:linear-gradient(90deg,#080E1C,#0D1929);border-bottom:1px solid rgba(30,200,255,0.2);
            padding:18px 0 14px;margin:-1rem -2rem 0;padding-left:2rem;padding-right:2rem;">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
    <div style="background:#FF3B3B;color:#fff;font-size:9px;font-weight:700;padding:3px 8px;
                letter-spacing:2px;border-radius:2px;font-family:'IBM Plex Mono',monospace;">
      ● BOTTLENECK ACTIVE — WAFER FAB 98.7%
    </div>
    <div style="font-size:9px;color:rgba(30,200,255,0.5);letter-spacing:2px;
                font-family:'IBM Plex Mono',monospace;">
      OSCM FRAMEWORK + CPM NETWORK + MITIGATION ATLAS — FORE SCHOOL OF MANAGEMENT
    </div>
  </div>
  <h1 style="margin:0 0 4px;font-size:20px;color:#E8F4FD;letter-spacing:1px;
             font-family:'IBM Plex Mono',monospace;font-weight:700;">
    RAM SUPPLY CHAIN — 7-STAGE PROCESS FLOW, CPM NETWORK & BOTTLENECK MITIGATION
  </h1>
  <p style="margin:0;font-size:10px;color:rgba(30,200,255,0.6);font-family:'IBM Plex Mono',monospace;">
    7 stages &nbsp;|&nbsp; PC = 1,000 u/hr (Wafer Fab bottleneck) &nbsp;|&nbsp;
    Critical Path = 164.9 min &nbsp;|&nbsp; 22 mitigation strategies &nbsp;|&nbsp;
    Research updated Feb 2026 &nbsp;|&nbsp; Instructor: Nandan Kumar Singh
  </p>
</div>
""", unsafe_allow_html=True)

# KPI Strip
kpis = [
    ("PROCESS CAPACITY", "1,000 u/hr", "#FF3B3B"),
    ("BOTTLENECK UTIL",  "98.7% → Target 85%", "#FF3B3B"),
    ("CPM CRITICAL PATH","S1→S2→S5→S7", "#FF8C00"),
    ("PROJECT DURATION", "164.9 min total", "#FF8C00"),
    ("STAGES WITH SLACK", "S3 (52.4) S4 (55.5) S6 (64.6)", "#FFC300"),
    ("DRAM CAPEX 2026",   "$61.3B (+14% YoY)", "#4CAF50"),
    ("PRICE RELIEF ETA",  "H2 2027", "#4CAF50"),
]
kpi_cols = st.columns(len(kpis))
for col, (label, value, color) in zip(kpi_cols, kpis):
    col.markdown(f"""
    <div class="kpi-card" style="border-top:2px solid {color};">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value" style="color:{color};">{value}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════════════════

tab_flow, tab_cpm, tab_roadmap, tab_matrix, tab_capacity = st.tabs([
    "⬡  PROCESS FLOW",
    "◈  CPM NETWORK ★",
    "▶  PHASED ROADMAP",
    "≡  MITIGATION MATRIX",
    "▦  CAPACITY CHART",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — PROCESS FLOW
# ═══════════════════════════════════════════════════════════════════════════════
with tab_flow:
    st.markdown("""
    <p style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
              font-family:'IBM Plex Mono',monospace;margin-bottom:12px;">
      SELECT A STAGE BELOW TO EXPAND MITIGATION STRATEGIES &nbsp;|&nbsp;
      NUMBER IN BADGE = STRATEGY COUNT &nbsp;|&nbsp; RED BORDER = BOTTLENECK
    </p>""", unsafe_allow_html=True)

    # Legend
    legend_html = '<div style="display:flex;gap:16px;flex-wrap:wrap;margin-bottom:16px;">'
    for t, c in TYPE_COLORS.items():
        legend_html += f'<div style="display:flex;align-items:center;gap:5px;"><div style="width:8px;height:8px;background:{c};border-radius:1px;"></div><span style="font-size:9px;color:rgba(200,214,229,0.55);font-family:\'IBM Plex Mono\',monospace;letter-spacing:1px;">{t}</span></div>'
    legend_html += "</div>"
    st.markdown(legend_html, unsafe_allow_html=True)

    # Flow arrows + stage selector
    stage_names = [f"S{s['id']}: {s['name']}" for s in STAGES]
    selected_stage_idx = st.selectbox(
        "Select Stage to inspect mitigations:",
        options=range(len(STAGES)),
        format_func=lambda i: stage_names[i],
        label_visibility="collapsed",
    )

    # Utilization chart (horizontal bar — overview of all stages)
    fig_util = go.Figure()
    for s in STAGES:
        uc = util_color(s["util"])
        fig_util.add_trace(go.Bar(
            name=f"S{s['id']}",
            y=[f"S{s['id']}: {s['name'][:20]}"],
            x=[s["util"]],
            orientation="h",
            marker=dict(color=uc, line=dict(color=uc, width=1)),
            text=f"{s['util']}%",
            textposition="inside",
            textfont=dict(color="white", size=11, family="IBM Plex Mono"),
            showlegend=False,
        ))
    fig_util.add_vline(x=98.7, line_dash="dot", line_color="#FF3B3B", line_width=2,
                       annotation_text="BN 98.7%", annotation_font_color="#FF3B3B",
                       annotation_font_size=10)
    fig_util.add_vline(x=85, line_dash="dash", line_color="#4CAF50", line_width=1,
                       annotation_text="Target 85%", annotation_font_color="#4CAF50",
                       annotation_font_size=10)
    fig_util.update_layout(
        title=dict(text="Stage Utilization Overview — Crisis State (Nov-24)", font=dict(color="#1EC8FF", size=12, family="IBM Plex Mono")),
        paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
        xaxis=dict(range=[0,105], tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10),
                   gridcolor="rgba(255,255,255,0.05)", title=dict(text="Utilization (%)", font=dict(color="#C8D6E5",size=10))),
        yaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10), gridcolor="rgba(255,255,255,0.03)"),
        height=280, margin=dict(l=20,r=20,t=40,b=20),
        barmode="stack",
    )
    st.plotly_chart(fig_util, use_container_width=True)

    # Selected stage detail
    s = STAGES[selected_stage_idx]
    color = s["color"]
    bg_rgba = color_hex_to_rgba(color, 0.08)
    slack = s["ac"] - s["demand"]
    cpm_slack_val = s["cpm_slack"]

    st.markdown(f"""
    <div style="background:{bg_rgba};border:1px solid {color}44;border-left:4px solid {color};
                border-radius:6px;padding:16px 20px;margin-top:8px;">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;">
        <div>
          <div style="font-size:8px;color:rgba(200,214,229,0.4);letter-spacing:3px;
                      font-family:'IBM Plex Mono',monospace;margin-bottom:4px;">
            STAGE {s['id']} — {s['mitigations']|length if False else len(s['mitigations'])} MITIGATION STRATEGIES
          </div>
          <div style="font-size:16px;font-weight:700;color:#E8F4FD;font-family:'IBM Plex Mono',monospace;">
            {s['name']}
            {' <span style="background:#FF3B3B;color:#fff;font-size:8px;padding:2px 6px;border-radius:2px;margin-left:8px;font-family:IBM Plex Mono,monospace;">FROZEN ● BN</span>' if s['frozen'] else ''}
          </div>
          <div style="font-size:10px;color:rgba(200,214,229,0.5);font-family:'IBM Plex Mono',monospace;margin-top:2px;">{s['sub']}</div>
        </div>
        <div style="text-align:right;">
          {severity_badge(s['badge'], color)}
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    # Stage metrics
    mc1, mc2, mc3, mc4, mc5, mc6 = st.columns(6)
    metrics = [
        ("ACT", f"{s['at']} min", mc1),
        ("CAPACITY", f"{s['ac']:,} u/hr", mc2),
        ("UTILIZATION", f"{s['util']}%", mc3),
        ("CAPACITY SLACK", f"{slack:,} u/hr", mc4),
        ("CPM SLACK", f"{cpm_slack_val} min", mc5),
        ("LEAD TIME", s["lead"], mc6),
    ]
    for label, val, col in metrics:
        c = "#FF3B3B" if (label == "CAPACITY SLACK" and slack < 50) else \
            "#FF3B3B" if (label == "CPM SLACK" and cpm_slack_val == 0) else \
            "#FFC300" if label == "CPM SLACK" else color
        col.markdown(f"""
        <div class="kpi-card" style="border-top:2px solid {c};margin-top:8px;">
          <div class="kpi-label">{label}</div>
          <div class="kpi-value" style="color:{c};font-size:13px;">{val}</div>
        </div>""", unsafe_allow_html=True)

    # Mitigation cards
    st.markdown(f"""
    <div style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
                font-family:'IBM Plex Mono',monospace;margin:16px 0 8px;">
      MITIGATION STRATEGIES FOR {s['name'].upper()} — CLICK EXPANDER FOR FULL DETAIL
    </div>""", unsafe_allow_html=True)

    for i, m in enumerate(s["mitigations"]):
        tc = TYPE_COLORS.get(m["type"], "#888")
        bg = color_hex_to_rgba(tc, 0.06)
        with st.expander(f"[{m['type']}]  {m['title']}  |  {m['horizon']}  |  {m['impact']}"):
            c1, c2, c3 = st.columns(3)
            c1.markdown(f"""<div class="kpi-card" style="border-top:2px solid {tc};">
              <div class="kpi-label">TYPE</div><div class="kpi-value" style="color:{tc};font-size:12px;">{m['type']}</div>
            </div>""", unsafe_allow_html=True)
            c2.markdown(f"""<div class="kpi-card" style="border-top:2px solid #FFC300;">
              <div class="kpi-label">CAPEX</div><div class="kpi-value" style="color:#FFC300;font-size:12px;">{m['capex']}</div>
            </div>""", unsafe_allow_html=True)
            c3.markdown(f"""<div class="kpi-card" style="border-top:2px solid #4CAF50;">
              <div class="kpi-label">IMPACT</div><div class="kpi-value" style="color:#4CAF50;font-size:12px;">{m['impact']}</div>
            </div>""", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background:{bg};border:1px solid {tc}22;border-left:3px solid {tc};
                        border-radius:4px;padding:12px 14px;margin-top:10px;">
              <div style="font-size:10px;color:rgba(200,214,229,0.75);line-height:1.7;font-family:'IBM Plex Mono',monospace;">{m['detail']}</div>
              <div style="font-size:9px;color:rgba(200,214,229,0.35);font-style:italic;margin-top:8px;
                          border-top:1px solid rgba(255,255,255,0.05);padding-top:6px;font-family:'IBM Plex Mono',monospace;">
                ∘ SOURCE: {m['evidence']}
              </div>
              {f'<div style="margin-top:8px;"><span style="font-size:8px;color:rgba(200,214,229,0.35);font-family:IBM Plex Mono,monospace;">POST-MITIGATION AC: </span><span style="font-size:12px;color:#1EC8FF;font-weight:700;font-family:IBM Plex Mono,monospace;">{m["new_ac"]:,} u/hr</span></div>' if m.get("new_ac") else ''}
            </div>""", unsafe_allow_html=True)

    # Key inputs
    st.markdown(f"""
    <div style="margin-top:14px;font-size:9px;color:rgba(200,214,229,0.3);letter-spacing:2px;
                font-family:'IBM Plex Mono',monospace;margin-bottom:6px;">KEY INPUTS</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      {''.join(f'<span style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:3px;padding:4px 10px;font-size:10px;color:#C8D6E5;font-family:IBM Plex Mono,monospace;">∘ {inp}</span>' for inp in s['inputs'])}
    </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CPM NETWORK
# ═══════════════════════════════════════════════════════════════════════════════
with tab_cpm:
    st.markdown("""
    <p style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
              font-family:'IBM Plex Mono',monospace;margin-bottom:14px;">
      CPM NETWORK — FORWARD & BACKWARD PASS &nbsp;|&nbsp;
      ES/EF = EARLY START/FINISH &nbsp;|&nbsp; LS/LF = LATE START/FINISH &nbsp;|&nbsp;
      S = SLACK (LS–ES) &nbsp;|&nbsp; RED = CRITICAL PATH
    </p>""", unsafe_allow_html=True)

    # ── Build Plotly CPM network ──────────────────────────────────────────────
    node_map = {n["id"]: n for n in CPM_NODES}
    fig_cpm = go.Figure()

    # Draw edges first
    for frm, to, critical in CPM_EDGES:
        fn = node_map[frm]
        tn = node_map[to]
        x0, y0 = fn["x"], fn["y"]
        x1, y1 = tn["x"], tn["y"]
        # shorten to node edge
        dx, dy = x1-x0, y1-y0
        dist = math.sqrt(dx**2 + dy**2)
        r = 38
        sx0 = x0 + (dx/dist)*r
        sy0 = y0 + (dy/dist)*r
        sx1 = x1 - (dx/dist)*r
        sy1 = y1 - (dy/dist)*r

        edge_color = "#FF3B3B" if critical else "rgba(200,214,229,0.25)"
        edge_width = 2.5 if critical else 1.5
        dash = "solid" if critical else "dot"

        fig_cpm.add_annotation(
            ax=sx0, ay=sy0, x=sx1, y=sy1,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True, arrowhead=2, arrowsize=1.2, arrowwidth=edge_width,
            arrowcolor=edge_color,
        )
        # Flow label on edge midpoint (skip start/end)
        if frm != "START" and to != "END":
            mx, my = (sx0+sx1)/2, (sy0+sy1)/2
            fig_cpm.add_annotation(
                x=mx, y=my+8, text="987 u/hr",
                showarrow=False,
                font=dict(color="rgba(30,200,255,0.4)", size=8, family="IBM Plex Mono"),
                xref="x", yref="y",
            )

    # Draw nodes
    for n in CPM_NODES:
        is_small = n["id"] in ("START", "END")
        r = 28 if is_small else 38
        nc = n["color"]
        nc_rgba_low  = color_hex_to_rgba(nc, 0.12)
        nc_rgba_high = color_hex_to_rgba(nc, 0.9)

        # Glow circle for critical
        if n["critical"]:
            fig_cpm.add_shape(type="circle",
                xref="x", yref="y",
                x0=n["x"]-r-8, y0=n["y"]-r-8, x1=n["x"]+r+8, y1=n["y"]+r+8,
                fillcolor="rgba(0,0,0,0)", line=dict(color=nc, width=0.5), opacity=0.3)

        # Main node circle
        fig_cpm.add_shape(type="circle",
            xref="x", yref="y",
            x0=n["x"]-r, y0=n["y"]-r, x1=n["x"]+r, y1=n["y"]+r,
            fillcolor=nc_rgba_low,
            line=dict(color=nc, width=2.5 if n["critical"] else 1.5))

        # ES/EF boxes above (skip small nodes)
        if not is_small:
            # ES box (top-left)
            fig_cpm.add_shape(type="rect",
                xref="x", yref="y",
                x0=n["x"]-r, y0=n["y"]+r+2, x1=n["x"]-2, y1=n["y"]+r+18,
                fillcolor=color_hex_to_rgba(nc, 0.25), line=dict(color=nc, width=0.5))
            fig_cpm.add_annotation(x=n["x"]-r/2-1, y=n["y"]+r+10, text=str(n["es"]),
                showarrow=False, font=dict(color=nc, size=9, family="IBM Plex Mono"), xref="x", yref="y")
            # EF box (top-right)
            fig_cpm.add_shape(type="rect",
                xref="x", yref="y",
                x0=n["x"]+2, y0=n["y"]+r+2, x1=n["x"]+r, y1=n["y"]+r+18,
                fillcolor=color_hex_to_rgba(nc, 0.25), line=dict(color=nc, width=0.5))
            fig_cpm.add_annotation(x=n["x"]+r/2+1, y=n["y"]+r+10, text=str(n["ef"]),
                showarrow=False, font=dict(color=nc, size=9, family="IBM Plex Mono"), xref="x", yref="y")
            # LS box (bottom-left)
            fig_cpm.add_shape(type="rect",
                xref="x", yref="y",
                x0=n["x"]-r, y0=n["y"]-r-18, x1=n["x"]-2, y1=n["y"]-r-2,
                fillcolor="rgba(255,255,255,0.04)", line=dict(color="rgba(200,214,229,0.2)", width=0.5))
            fig_cpm.add_annotation(x=n["x"]-r/2-1, y=n["y"]-r-10, text=str(n["ls"]),
                showarrow=False, font=dict(color="rgba(200,214,229,0.55)", size=9, family="IBM Plex Mono"), xref="x", yref="y")
            # LF box (bottom-right)
            fig_cpm.add_shape(type="rect",
                xref="x", yref="y",
                x0=n["x"]+2, y0=n["y"]-r-18, x1=n["x"]+r, y1=n["y"]-r-2,
                fillcolor="rgba(255,255,255,0.04)", line=dict(color="rgba(200,214,229,0.2)", width=0.5))
            fig_cpm.add_annotation(x=n["x"]+r/2+1, y=n["y"]-r-10, text=str(n["lf"]),
                showarrow=False, font=dict(color="rgba(200,214,229,0.55)", size=9, family="IBM Plex Mono"), xref="x", yref="y")

        # Slack badge
        if not is_small:
            sbg  = "#FF3B3B" if n["slack"] == 0 else "#FFC300"
            stxt = "S=0" if n["slack"] == 0 else f"+{n['slack']}"
            sfont_color = "white" if n["slack"] == 0 else "black"
            fig_cpm.add_shape(type="rect",
                xref="x", yref="y",
                x0=n["x"]+r, y0=n["y"]-7, x1=n["x"]+r+32, y1=n["y"]+7,
                fillcolor=sbg, line=dict(color=sbg, width=0))
            fig_cpm.add_annotation(x=n["x"]+r+16, y=n["y"], text=stxt,
                showarrow=False, font=dict(color=sfont_color, size=8, family="IBM Plex Mono", ), xref="x", yref="y")

        # Node label
        label_lines = n["label"].split("\n")
        dur_text = f"{n['dur']}" if not is_small else ""
        combined = "<br>".join(label_lines)
        if dur_text:
            combined += f"<br><b>{dur_text}</b>"
        fig_cpm.add_annotation(
            x=n["x"], y=n["y"],
            text=combined,
            showarrow=False,
            font=dict(color=nc, size=9 if is_small else 8, family="IBM Plex Mono"),
            xref="x", yref="y",
            align="center",
        )

    # Hover scatter for tooltip
    hover_x = [n["x"] for n in CPM_NODES if n["id"] not in ("START","END")]
    hover_y = [n["y"] for n in CPM_NODES if n["id"] not in ("START","END")]
    hover_text = [
        f"<b style='font-family:IBM Plex Mono'>{n['id']} — {n['label'].replace(chr(10),' ')}</b><br>"
        f"Duration: {n['dur']} min<br>"
        f"ES: {n['es']}  EF: {n['ef']}<br>"
        f"LS: {n['ls']}  LF: {n['lf']}<br>"
        f"Slack: {'0 ← CRITICAL PATH' if n['slack']==0 else str(n['slack'])+' min'}<br>"
        f"Utilization: {n.get('util','—')}"
        for n in CPM_NODES if n["id"] not in ("START","END")
    ]
    fig_cpm.add_trace(go.Scatter(
        x=hover_x, y=hover_y, mode="markers",
        marker=dict(size=76, color="rgba(0,0,0,0)", line=dict(width=0)),
        hovertext=hover_text, hoverinfo="text",
        hoverlabel=dict(bgcolor="#0D1520", font=dict(color="#E8F4FD", family="IBM Plex Mono", size=11),
                        bordercolor="rgba(30,200,255,0.4)"),
        showlegend=False,
    ))

    fig_cpm.add_annotation(
        x=870, y=380,
        text="<b>CRITICAL PATH:</b><br>S1→S2→S5→S7<br>= 164.9 min",
        showarrow=False, font=dict(color="#FF3B3B", size=10, family="IBM Plex Mono"),
        bgcolor="rgba(255,59,59,0.1)", bordercolor="#FF3B3B", borderwidth=1, borderpad=6,
        xref="x", yref="y",
    )
    fig_cpm.add_annotation(
        x=120, y=380,
        text="<span style='color:#1EC8FF'>ES  EF</span> ← above node<br>"
             "<span style='color:rgba(200,214,229,0.5)'>LS  LF</span> ← below node<br>"
             "<b style='color:#FF3B3B'>S=0</b> = Critical  <b style='color:#FFC300'>+N</b> = Slack",
        showarrow=False, font=dict(color="#C8D6E5", size=9, family="IBM Plex Mono"),
        bgcolor="rgba(10,13,20,0.8)", bordercolor="rgba(30,200,255,0.2)", borderwidth=1, borderpad=6,
        xref="x", yref="y", align="left",
    )

    fig_cpm.update_layout(
        paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
        xaxis=dict(range=[0, 920], showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(range=[20, 420], showgrid=False, showticklabels=False, zeroline=False),
        height=440, margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
    )
    # Grid lines
    for xv in range(0, 920, 40):
        fig_cpm.add_shape(type="line", x0=xv, x1=xv, y0=0, y1=430,
            line=dict(color="rgba(30,200,255,0.025)", width=1), xref="x", yref="y")
    for yv in range(0, 430, 40):
        fig_cpm.add_shape(type="line", x0=0, x1=920, y0=yv, y1=yv,
            line=dict(color="rgba(30,200,255,0.025)", width=1), xref="x", yref="y")

    st.plotly_chart(fig_cpm, use_container_width=True)

    # ── Path durations bar chart ──────────────────────────────────────────────
    st.markdown("""<div style="font-size:9px;color:rgba(30,200,255,0.6);letter-spacing:2px;
                               font-family:'IBM Plex Mono',monospace;margin:12px 0 8px;">
      PATH DURATION COMPARISON — PROJECT DURATION = CRITICAL PATH (LONGEST PATH)</div>""",
                unsafe_allow_html=True)

    paths = [
        ("S1→S2→S5→S7 (Critical)", 164.9, 0,    "#FF3B3B"),
        ("S3→S5→S7",               112.5, 52.4, "#FF8C00"),
        ("S4→S5→S7",               109.4, 55.5, "#FFC300"),
        ("S6→S5→S7",               100.3, 64.6, "#2196F3"),
    ]
    fig_paths = go.Figure()
    for name, dur, slack_v, c in paths:
        fig_paths.add_trace(go.Bar(
            y=[name], x=[dur], orientation="h", name=name,
            marker=dict(color=c, opacity=0.8, line=dict(color=c, width=1)),
            text=f"{dur} min  |  Slack: {slack_v} min",
            textposition="inside",
            textfont=dict(color="white", size=10, family="IBM Plex Mono"),
            showlegend=False,
        ))
    fig_paths.add_vline(x=164.9, line_dash="dot", line_color="#FF3B3B", line_width=2)
    fig_paths.update_layout(
        paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
        xaxis=dict(range=[0,185], tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10),
                   gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10)),
        height=200, margin=dict(l=10,r=10,t=10,b=10),
    )
    st.plotly_chart(fig_paths, use_container_width=True)

    # ── Slack table ───────────────────────────────────────────────────────────
    c_left, c_right = st.columns(2)

    with c_left:
        st.markdown("""<div style="font-size:9px;color:rgba(30,200,255,0.6);letter-spacing:2px;
                                   font-family:'IBM Plex Mono',monospace;margin-bottom:8px;">
          SLACK CALCULATION TABLE  |  SLACK = LS – ES</div>""", unsafe_allow_html=True)

        cpm_data = []
        for n in CPM_NODES:
            if n["id"] in ("START","END"): continue
            cpm_data.append({
                "Activity": n["id"],
                "LS": n["ls"], "ES": n["es"],
                "LS–ES": f"{n['ls']} – {n['es']}",
                "Slack (min)": n["slack"],
                "Critical Path": "✓ YES" if n["critical"] else "✗ No",
                "_color": n["color"], "_crit": n["critical"],
            })
        cpm_df = pd.DataFrame(cpm_data)

        st.dataframe(
            cpm_df[["Activity","LS","ES","LS–ES","Slack (min)","Critical Path"]],
            hide_index=True,
            use_container_width=True,
            column_config={
                "Activity": st.column_config.TextColumn("Activity", width="small"),
                "Slack (min)": st.column_config.NumberColumn("Slack (min)", format="%.1f"),
                "Critical Path": st.column_config.TextColumn("On Critical Path?"),
            },
        )

    with c_right:
        st.markdown("""<div style="font-size:9px;color:#FF3B3B;letter-spacing:2px;
                                   font-family:'IBM Plex Mono',monospace;margin-bottom:8px;">
          CPM OPERATIONS INFERENCES</div>""", unsafe_allow_html=True)

        inferences = [
            ("Critical Path", "S1→S2→S5→S7 = 164.9 min. ZERO slack on 4 of 7 stages. Any disruption = full chain delay."),
            ("S3 PCB Slack: 52.4 min", "Can start 52.4 min late without delaying S5. A 3-month inventory buffer fully eliminates PCB schedule risk."),
            ("S4 Controller IC Slack: 55.5 min", "Most schedule flexibility of supply-side inputs. Geo diversification is priority over schedule compression."),
            ("S6 SPD Slack: 64.6 min", "Longest float = lowest schedule urgency. Safety stock build (<$1M) fully protects Module Assembly."),
            ("OSCM Rule", "S1 (Wafer Fab) is both primary bottleneck AND on critical path. Every idle minute = permanently lost throughput."),
            ("Investment Order", "Fix S1 first (CP + BN). Then S2 (CP). Then S5 (convergence). S3/S4/S6 for risk resilience only."),
        ]
        for title, body_text in inferences:
            st.markdown(f"""
            <div style="background:rgba(255,59,59,0.04);border-left:2px solid rgba(255,140,0,0.5);
                        padding:7px 10px;margin-bottom:6px;border-radius:0 3px 3px 0;">
              <div style="font-size:8px;color:#FF8C00;font-weight:700;font-family:'IBM Plex Mono',monospace;letter-spacing:1px;margin-bottom:3px;">{title}</div>
              <div style="font-size:9px;color:rgba(200,214,229,0.65);font-family:'IBM Plex Mono',monospace;line-height:1.6;">{body_text}</div>
            </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — PHASED ROADMAP
# ═══════════════════════════════════════════════════════════════════════════════
with tab_roadmap:
    st.markdown("""<p style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
                             font-family:'IBM Plex Mono',monospace;margin-bottom:14px;">
      PHASED RESOLUTION ROADMAP — 4 PHASES — BASED ON OSCM TABLE 10 + LIVE RESEARCH (FEB 2026)</p>""",
                unsafe_allow_html=True)

    # Service level recovery chart
    phases_sl = ["Crisis\n(Nov-24)", "Phase 0\n(30 days)", "Phase 1\n(Q1-25)", "Phase 2\n(Q2-25)", "Phase 3\n(Q4-25)", "Post-Research\n(2027)"]
    sl_vals   = [35, 65, 93, 96, 98, 99]
    fab_utils = [98.7, 97, 95, 90, 85, 77]

    fig_sl = go.Figure()
    fig_sl.add_trace(go.Scatter(
        x=phases_sl, y=sl_vals, mode="lines+markers+text",
        name="Service Level (%)",
        line=dict(color="#1EC8FF", width=2.5, dash="solid"),
        marker=dict(size=10, color="#1EC8FF", line=dict(color="#fff",width=1.5)),
        text=[f"{v}%" for v in sl_vals], textposition="top center",
        textfont=dict(color="#1EC8FF", size=10, family="IBM Plex Mono"),
        yaxis="y1",
    ))
    fig_sl.add_trace(go.Scatter(
        x=phases_sl, y=fab_utils, mode="lines+markers+text",
        name="Wafer Fab Util (%)",
        line=dict(color="#FF3B3B", width=2, dash="dot"),
        marker=dict(size=8, color="#FF3B3B"),
        text=[f"{v}%" for v in fab_utils], textposition="bottom center",
        textfont=dict(color="#FF3B3B", size=9, family="IBM Plex Mono"),
        yaxis="y1",
    ))
    fig_sl.add_hline(y=85, line_dash="dash", line_color="#4CAF50", line_width=1,
                     annotation_text="Target Util 85%", annotation_font_color="#4CAF50", annotation_font_size=9)
    fig_sl.add_hline(y=95, line_dash="dash", line_color="#1EC8FF", line_width=1,
                     annotation_text="Target SL 95%", annotation_font_color="#1EC8FF",
                     annotation_font_size=9, annotation_position="bottom right")
    fig_sl.update_layout(
        title=dict(text="Service Level Recovery & Wafer Fab Utilization — Phase Trajectory", font=dict(color="#1EC8FF", size=12, family="IBM Plex Mono")),
        paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
        xaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=9), gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10), gridcolor="rgba(255,255,255,0.05)", range=[0,110]),
        legend=dict(font=dict(color="#C8D6E5", family="IBM Plex Mono", size=10), bgcolor="rgba(10,13,20,0.8)"),
        height=260, margin=dict(l=20, r=20, t=40, b=10),
    )
    st.plotly_chart(fig_sl, use_container_width=True)

    # Phase cards
    for phase in ROADMAP:
        c = phase["color"]
        bg = color_hex_to_rgba(c, 0.07)
        with st.expander(f"PHASE {phase['phase']} — {phase['label']}  |  {phase['window']}  |  {len(phase['items'])} actions"):
            for i, item in enumerate(phase["items"]):
                st.markdown(f"""
                <div style="display:flex;gap:10px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.04);">
                  <div style="width:22px;height:22px;border-radius:50%;background:{color_hex_to_rgba(c,0.2)};
                              border:1px solid {c}66;display:flex;align-items:center;justify-content:center;
                              font-size:9px;color:{c};font-weight:700;flex-shrink:0;
                              font-family:'IBM Plex Mono',monospace;">{i+1}</div>
                  <div style="font-size:10px;color:rgba(200,214,229,0.8);font-family:'IBM Plex Mono',monospace;line-height:1.6;">{item}</div>
                </div>""", unsafe_allow_html=True)

    # Expected state table
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<div style="font-size:9px;color:#1EC8FF;letter-spacing:2px;font-family:'IBM Plex Mono',monospace;margin-bottom:10px;">
      EXPECTED STATE TRAJECTORY — OSCM REPORT TABLE 13 + RESEARCH OVERLAY</div>""", unsafe_allow_html=True)

    traj_data = {
        "Metric": ["Service Level","Wafer Fab Util","DRAM Price (32GB)","Inventory Buffer","Lead Times","Weekly Risk Cost"],
        "Crisis (Nov-24)": ["~35%","98.7%","$183","2–4 wks","45+ wks","$182K+"],
        "Phase 1 (Q1-25)": ["~93%","95%","$155–170","7–9 wks","25–30 wks","$49K"],
        "Phase 2 (Q2-25)": ["~96%","90%","$130–150","10–13 wks","18–22 wks","$27K"],
        "Phase 3 (Q4-25)": ["~98%","85%","$100–120","13–17 wks","12–16 wks","$15K"],
        "Post-Research (2027)": ["~99%","75–80%","$90–110","15–20 wks","8–12 wks","<$10K"],
    }
    traj_df = pd.DataFrame(traj_data)
    st.dataframe(traj_df, hide_index=True, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — MITIGATION MATRIX
# ═══════════════════════════════════════════════════════════════════════════════
with tab_matrix:
    all_mits = []
    for s in STAGES:
        for m in s["mitigations"]:
            all_mits.append({
                "Stage": f"S{s['id']}",
                "Stage Name": s["name"],
                "Type": m["type"],
                "Strategy": m["title"],
                "Horizon": m["horizon"],
                "CapEx": m["capex"],
                "Impact": m["impact"],
                "New AC (u/hr)": m.get("new_ac", "—"),
                "Detail": m["detail"],
                "Evidence": m["evidence"],
                "_stage_color": s["color"],
                "_type_color": TYPE_COLORS.get(m["type"],"#888"),
            })
    all_df = pd.DataFrame(all_mits)

    st.markdown(f"""<p style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
                             font-family:'IBM Plex Mono',monospace;margin-bottom:14px;">
      ALL {len(all_mits)} MITIGATION STRATEGIES — FILTER BY TYPE & STAGE — CLICK ROW TO EXPAND DETAIL</p>""",
                unsafe_allow_html=True)

    f1, f2 = st.columns(2)
    type_filter = f1.multiselect("Filter by Type:", options=list(TYPE_COLORS.keys()), default=list(TYPE_COLORS.keys()), label_visibility="collapsed")
    stage_filter = f2.multiselect("Filter by Stage:", options=[f"S{s['id']}" for s in STAGES], default=[f"S{s['id']}" for s in STAGES], label_visibility="collapsed")

    filtered = all_df[all_df["Type"].isin(type_filter) & all_df["Stage"].isin(stage_filter)]

    for t in TYPE_COLORS:
        grp = filtered[filtered["Type"] == t]
        if grp.empty: continue
        tc = TYPE_COLORS[t]
        with st.expander(f"{t}  |  {len(grp)} strategies", expanded=(t=="IMMEDIATE")):
            for _, row in grp.iterrows():
                sc = row["_stage_color"]
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.06);
                            border-top:2px solid {tc};border-radius:4px;padding:10px 12px;margin-bottom:8px;">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px;">
                    <div style="display:flex;align-items:center;gap:8px;">
                      <span style="color:{sc};font-weight:700;font-size:11px;font-family:'IBM Plex Mono',monospace;">{row['Stage']}</span>
                      <span style="color:#E8F4FD;font-weight:700;font-size:11px;font-family:'IBM Plex Mono',monospace;">{row['Strategy']}</span>
                    </div>
                    <div style="text-align:right;flex-shrink:0;">
                      <span style="color:rgba(200,214,229,0.5);font-size:9px;font-family:'IBM Plex Mono',monospace;">{row['Horizon']}</span>
                    </div>
                  </div>
                  <div style="display:flex;gap:16px;margin-bottom:8px;">
                    <div><span style="font-size:7px;color:rgba(200,214,229,0.3);font-family:'IBM Plex Mono',monospace;letter-spacing:1px;">IMPACT </span><span style="font-size:10px;color:#4CAF50;font-weight:700;font-family:'IBM Plex Mono',monospace;">{row['Impact']}</span></div>
                    <div><span style="font-size:7px;color:rgba(200,214,229,0.3);font-family:'IBM Plex Mono',monospace;letter-spacing:1px;">CAPEX </span><span style="font-size:10px;color:#FFC300;font-weight:700;font-family:'IBM Plex Mono',monospace;">{row['CapEx']}</span></div>
                    {f'<div><span style="font-size:7px;color:rgba(200,214,229,0.3);font-family:IBM Plex Mono,monospace;letter-spacing:1px;">NEW AC </span><span style="font-size:10px;color:#1EC8FF;font-weight:700;font-family:IBM Plex Mono,monospace;">{row["New AC (u/hr)"]:,} u/hr</span></div>' if isinstance(row['New AC (u/hr)'], int) else ''}
                  </div>
                  <div style="font-size:9px;color:rgba(200,214,229,0.6);line-height:1.7;font-family:'IBM Plex Mono',monospace;
                              border-top:1px solid rgba(255,255,255,0.05);padding-top:7px;">{row['Detail']}</div>
                  <div style="font-size:8px;color:rgba(200,214,229,0.3);font-style:italic;margin-top:5px;font-family:'IBM Plex Mono',monospace;">∘ SOURCE: {row['Evidence']}</div>
                </div>""", unsafe_allow_html=True)

    # Summary bubble chart
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<div style="font-size:9px;color:#1EC8FF;letter-spacing:2px;font-family:'IBM Plex Mono',monospace;margin-bottom:10px;">
      CAPEX vs IMPACT — STRATEGY OVERVIEW (BUBBLE SIZE = NEW CAPACITY u/hr)</div>""", unsafe_allow_html=True)

    capex_map = {
        "$2–5M/yr":0.35,"$5–20M":10,"$50–200M":100,"$2–8B":4000,"$150–400M":250,
        "$5–20B":10000,"$5–15M":10,"$2–8M":5,"$20–60M":40,"$10–30M":20,
        "$50–150M":80,"$15–40M":27,"$5–20M":10,"$10–30M":20,"$40–120M":70,
        "$2–5M":3,"<$1M":0.5,"$5–15M":10,"$2–6M":4,"$8–20M":14,"Minimal":0.1,
    }
    bubble_data = []
    for s in STAGES:
        for m in s["mitigations"]:
            ce_str = m["capex"]
            ce_val = capex_map.get(ce_str, 10)
            if m.get("new_ac"):
                bubble_data.append({
                    "Stage": f"S{s['id']}: {s['name'][:15]}",
                    "Type": m["type"],
                    "Title": m["title"][:30] + "…",
                    "CapEx ($M)": ce_val,
                    "New AC": m["new_ac"],
                    "Impact": m["impact"],
                    "color": s["color"],
                })
    if bubble_data:
        bdf = pd.DataFrame(bubble_data)
        fig_bub = px.scatter(bdf, x="CapEx ($M)", y="New AC", size="New AC",
                             color="Type", color_discrete_map=TYPE_COLORS,
                             hover_name="Title", hover_data={"Stage":True,"Impact":True,"CapEx ($M)":True},
                             size_max=40, log_x=True)
        fig_bub.add_hline(y=987, line_dash="dot", line_color="#FF8C00", line_width=1.5,
                          annotation_text="Demand 987 u/hr", annotation_font_color="#FF8C00", annotation_font_size=9)
        fig_bub.update_layout(
            paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
            xaxis=dict(title="CapEx ($M, log scale)", tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=9),
                       gridcolor="rgba(255,255,255,0.05)", title_font=dict(color="#C8D6E5")),
            yaxis=dict(title="Post-Mitigation AC (u/hr)", tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=9),
                       gridcolor="rgba(255,255,255,0.05)", title_font=dict(color="#C8D6E5")),
            legend=dict(font=dict(color="#C8D6E5", family="IBM Plex Mono", size=10), bgcolor="rgba(10,13,20,0.8)"),
            height=360, margin=dict(l=20, r=20, t=10, b=20),
        )
        st.plotly_chart(fig_bub, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — CAPACITY CHART
# ═══════════════════════════════════════════════════════════════════════════════
with tab_capacity:
    st.markdown("""<p style="font-size:9px;color:rgba(200,214,229,0.35);letter-spacing:2px;
                             font-family:'IBM Plex Mono',monospace;margin-bottom:14px;">
      POST-MITIGATION CAPACITY PROJECTION — ORANGE LINE = DEMAND 987 u/hr &nbsp;|&nbsp;
      ALL STAGES SUBORDINATED TO S1 UNTIL BOTTLENECK IS ELEVATED</p>""", unsafe_allow_html=True)

    # Main capacity overview chart
    fig_cap_all = go.Figure()
    stage_labels = [f"S{s['id']}: {s['name'][:18]}" for s in STAGES]
    baseline_acs = [s["ac"] for s in STAGES]
    best_acs     = [max([m["new_ac"] for m in s["mitigations"] if m.get("new_ac")] + [s["ac"]]) for s in STAGES]
    colors_list  = [s["color"] for s in STAGES]

    fig_cap_all.add_trace(go.Bar(
        name="Baseline AC", y=stage_labels, x=baseline_acs, orientation="h",
        marker=dict(color=[color_hex_to_rgba(c, 0.6) for c in colors_list],
                    line=dict(color=colors_list, width=1.5)),
        text=[f"{v:,}" for v in baseline_acs], textposition="inside",
        textfont=dict(color="white", size=10, family="IBM Plex Mono"),
    ))
    fig_cap_all.add_trace(go.Bar(
        name="Best Post-Mitigation AC", y=stage_labels, x=[b-a for b,a in zip(best_acs, baseline_acs)],
        orientation="h",
        marker=dict(color=[color_hex_to_rgba(c, 0.25) for c in colors_list],
                    pattern_shape="/", line=dict(color=colors_list, width=1)),
        base=baseline_acs,
        text=[f"+{b-a:,}" if b>a else "" for b,a in zip(best_acs, baseline_acs)],
        textposition="inside", textfont=dict(color="rgba(200,214,229,0.8)", size=9, family="IBM Plex Mono"),
    ))
    fig_cap_all.add_vline(x=987, line_dash="dot", line_color="#FF8C00", line_width=2,
                          annotation_text="Demand 987", annotation_font_color="#FF8C00", annotation_font_size=10)
    fig_cap_all.add_vline(x=1000, line_dash="dash", line_color="#FF3B3B", line_width=2,
                          annotation_text="PC 1,000", annotation_font_color="#FF3B3B", annotation_font_size=10)
    fig_cap_all.update_layout(
        barmode="stack",
        title=dict(text="Stage Capacity: Baseline vs Best-Case Post-Mitigation", font=dict(color="#1EC8FF", size=12, family="IBM Plex Mono")),
        paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
        xaxis=dict(title=dict(text="Capacity (u/hr)", font=dict(color="#C8D6E5")),
                   tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10),
                   gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=10)),
        legend=dict(font=dict(color="#C8D6E5", family="IBM Plex Mono", size=10), bgcolor="rgba(10,13,20,0.8)"),
        height=340, margin=dict(l=20, r=20, t=40, b=20),
    )
    st.plotly_chart(fig_cap_all, use_container_width=True)

    # Per-stage detailed charts
    st.markdown("""<div style="font-size:9px;color:#1EC8FF;letter-spacing:2px;font-family:'IBM Plex Mono',monospace;margin:12px 0 8px;">
      PER-STAGE MITIGATION CAPACITY LADDERS</div>""", unsafe_allow_html=True)

    for s in STAGES:
        rows_cap = [{"Label": "BASELINE", "AC": s["ac"], "Color": s["color"], "Type": "Baseline"}]
        for m in s["mitigations"]:
            if m.get("new_ac"):
                rows_cap.append({"Label": m["type"], "AC": m["new_ac"], "Color": TYPE_COLORS.get(m["type"],"#888"), "Type": m["type"]})

        max_ac = max(r["AC"] for r in rows_cap) * 1.12

        with st.expander(f"S{s['id']}: {s['name']}  |  Baseline {s['ac']:,} u/hr  @  {s['util']}% util  |  Best-case: {max(r['AC'] for r in rows_cap):,} u/hr"):
            fig_ladder = go.Figure()
            for i, row in enumerate(rows_cap):
                h = 20 if i == 0 else 14
                opacity = 1.0 if i == 0 else 0.75
                fig_ladder.add_trace(go.Bar(
                    name=row["Label"], y=[row["Label"]], x=[row["AC"]], orientation="h",
                    marker=dict(color=color_hex_to_rgba(row["Color"], opacity),
                                line=dict(color=row["Color"], width=1.5)),
                    text=f"{row['AC']:,} u/hr", textposition="inside",
                    textfont=dict(color="white", size=10 if i==0 else 9, family="IBM Plex Mono"),
                    showlegend=False, width=0.6,
                ))
            fig_ladder.add_vline(x=987, line_dash="dot", line_color="#FF8C00", line_width=1.5)
            fig_ladder.update_layout(
                paper_bgcolor="#0A0D14", plot_bgcolor="#0D1520",
                xaxis=dict(range=[0, max_ac], tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=9),
                           gridcolor="rgba(255,255,255,0.04)"),
                yaxis=dict(tickfont=dict(color="#C8D6E5", family="IBM Plex Mono", size=9)),
                height=160, margin=dict(l=10, r=10, t=5, b=10), barmode="overlay",
            )
            st.plotly_chart(fig_ladder, use_container_width=True)

    # PC elevation summary cards
    st.markdown("""<div style="font-size:9px;color:#1EC8FF;letter-spacing:2px;font-family:'IBM Plex Mono',monospace;margin:14px 0 8px;">
      PC BOTTLENECK ELEVATION SUMMARY — S1 WAFER FAB</div>""", unsafe_allow_html=True)

    pc_rows = [
        ("CURRENT PC",          "1,000 u/hr",  "98.7% util — zero buffer",             "#FF3B3B"),
        ("SHORT-TERM (6 mo)",   "~1,070 u/hr", "Yield improvement + shift opt. Util ~92%","#FF8C00"),
        ("MEDIUM-TERM (18 mo)", "~1,200 u/hr", "1γ node migration. Util ~82%",          "#FFC300"),
        ("LONG-TERM (36 mo)",   "~1,400 u/hr", "New fabs online (M15X, P5, Micron Boise)","#4CAF50"),
        ("DEMAND (2026 proj.)", "~1,100–1,200","AI + PC demand growth estimate",        "#9C27B0"),
        ("RELIEF POINT",        "H2 2027",      "When PC > Demand → price stabilises",  "#1EC8FF"),
    ]
    pc_cols = st.columns(len(pc_rows))
    for col, (label, val, note, c) in zip(pc_cols, pc_rows):
        col.markdown(f"""
        <div class="kpi-card" style="border-top:2px solid {c};">
          <div class="kpi-label">{label}</div>
          <div class="kpi-value" style="color:{c};font-size:13px;">{val}</div>
          <div style="font-size:8px;color:rgba(200,214,229,0.45);margin-top:4px;line-height:1.4;">{note}</div>
        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="app-footer">
  <strong style="color:rgba(200,214,229,0.35);">OSCM FRAMEWORKS:</strong>
  Sessions 2–4 (Process Analysis, Bottleneck, Little's Law, CPM) | Sessions 7–9 (Newsvendor, Safety Stock, EOQ) | Session 10 (Facility Layout) — FORE School of Management, Instructor: Nandan Kumar Singh &nbsp;|&nbsp;
  <strong style="color:rgba(200,214,229,0.35);">LIVE RESEARCH (FEB 2026):</strong>
  TrendForce Nov 2025 | SHI Insights Feb 2026 | SEMI World Fab Forecast 2025 | Rand Technology Dec 2025 | SoftwareSeni Jan 2026 | DCD News Jan 2026 | ASML 2024 Annual Report | OpenAI–Samsung–SK Hynix LOI Oct 2025 | NAND Research Nov 2025 &nbsp;|&nbsp;
  <strong style="color:rgba(200,214,229,0.35);">DATA PERIOD:</strong>
  Jul–Nov 2024 (OSCM analysis) | Mitigation research updated Feb 2026
</div>
""", unsafe_allow_html=True)
