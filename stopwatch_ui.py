import streamlit as st
import time

st.set_page_config(
    page_title="Digital Stopwatch",
    page_icon="⏱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════
#  STYLES
# ══════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Inter:wght@300;400;500;600&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #07090f !important;
    color: #c8d0e0 !important;
}
[data-testid="stSidebar"] {
    background: #0a0d18 !important;
    border-right: 1px solid #1a2540;
}
[data-testid="stHeader"]  { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }

h1,h2,h3 { font-family:'Orbitron',monospace !important; }
p,span,div,label { font-family:'Inter',sans-serif !important; }
code,pre { font-family:'Share Tech Mono',monospace !important; }

/* metric cards */
[data-testid="metric-container"] {
    background: #0d1422 !important;
    border: 1px solid #1e3050 !important;
    border-radius: 14px !important;
    padding: 18px !important;
}
[data-testid="metric-container"] label {
    color: #4a7ab5 !important;
    font-size: 10px !important;
    letter-spacing: .12em !important;
    text-transform: uppercase !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Orbitron', monospace !important;
    color: #00e5ff !important;
    font-size: 24px !important;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
}

/* buttons */
.stButton > button {
    font-family: 'Orbitron', monospace !important;
    font-size: 11px !important;
    letter-spacing: .1em !important;
    border-radius: 10px !important;
    border: 1px solid #1e3050 !important;
    background: #0d1422 !important;
    color: #c8d0e0 !important;
    transition: all .25s !important;
    padding: 12px 8px !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: #142035 !important;
    border-color: #00e5ff !important;
    color: #00e5ff !important;
    box-shadow: 0 0 16px rgba(0,229,255,.25) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    transform: translateY(0px) !important;
}

hr { border-color: #1a2540 !important; }
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #07090f; }
::-webkit-scrollbar-thumb { background: #1e3050; border-radius: 3px; }

/* progress bar */
.stProgress > div > div {
    background: linear-gradient(90deg, #00e5ff, #0080ff) !important;
    border-radius: 4px !important;
}
.stProgress > div {
    background: #0d1422 !important;
    border-radius: 4px !important;
}

/* expander */
[data-testid="stExpander"] {
    background: #0d1422 !important;
    border: 1px solid #1e3050 !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════
defaults = {
    "sw_running":  False,
    "sw_paused":   False,
    "start_time":  None,
    "pause_accum": 0.0,
    "lap_times":   [],       # list of (lap_num, split_ms, total_ms)
    "best_lap":    None,
    "worst_lap":   None,
    "sessions":    [],       # finished session records
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════
def get_elapsed_ms():
    if st.session_state.sw_running and not st.session_state.sw_paused and st.session_state.start_time:
        return int(((time.time() - st.session_state.start_time) + st.session_state.pause_accum) * 1000)
    return int(st.session_state.pause_accum * 1000)

def fmt(ms):
    cs   = ms // 10
    mins = cs // 6000
    secs = (cs % 6000) // 100
    cent = cs % 100
    return f"{mins:02d}:{secs:02d}.{cent:02d}"

def ms_to_parts(ms):
    cs   = ms // 10
    return cs // 6000, (cs % 6000) // 100, cs % 100

# ══════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:12px;color:#00e5ff;
                letter-spacing:.12em;margin-bottom:18px;padding-bottom:10px;
                border-bottom:1px solid #1a2540;">
    ⚙ CONTROL PANEL
    </div>""", unsafe_allow_html=True)

    show_laps     = st.checkbox("Lap times",       value=True)
    show_fsm      = st.checkbox("FSM state",        value=True)
    show_metrics  = st.checkbox("Live metrics",     value=True)
    show_progress = st.checkbox("Minute progress",  value=True)
    show_history  = st.checkbox("Session history",  value=True)

    st.markdown("---")
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:10px;color:#4a7ab5;
                letter-spacing:.1em;margin-bottom:8px;">KEYBOARD SHORTCUTS</div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace;font-size:11px;
                color:#2a5080;line-height:2.2;">
    <span style="color:#4a7ab5">S</span> — Start / Resume<br>
    <span style="color:#4a7ab5">P</span> — Pause<br>
    <span style="color:#4a7ab5">R</span> — Reset<br>
    <span style="color:#4a7ab5">L</span> — Lap
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace;font-size:10px;
                color:#1a3050;text-align:center;line-height:1.8;">
    DIGITAL STOPWATCH v4.0<br>Standalone · VHDL Ref
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  KEYBOARD SHORTCUT LISTENER  (runs once at top)
# ══════════════════════════════════════════════════════
st.markdown("""
<script>
document.addEventListener('keydown', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    var key = e.key.toLowerCase();
    var btnMap = {'s':'btn-start','p':'btn-pause','r':'btn-reset','l':'btn-lap'};
    if (btnMap[key]) {
        var btns = window.parent.document.querySelectorAll('button');
        btns.forEach(function(b) {
            if (b.innerText.includes(
                key==='s'?'START':key==='p'?'PAUSE':key==='r'?'RESET':'LAP'
            )) b.click();
        });
    }
});
</script>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════
st.markdown("""
<div style="background:linear-gradient(135deg,#0d1422 0%,#0a1628 60%,#06090f 100%);
    border:1px solid #1e3050;border-radius:18px;padding:26px 36px;margin-bottom:20px;
    position:relative;overflow:hidden;">
  <div style="position:absolute;top:-80px;right:-80px;width:260px;height:260px;border-radius:50%;
      background:radial-gradient(circle,rgba(0,229,255,.05) 0%,transparent 70%);"></div>
  <div style="position:absolute;bottom:-40px;left:40%;width:180px;height:180px;border-radius:50%;
      background:radial-gradient(circle,rgba(0,80,255,.04) 0%,transparent 70%);"></div>
  <div style="display:flex;align-items:center;gap:14px;margin-bottom:4px;">
    <span style="font-size:32px">⏱</span>
    <h1 style="font-family:'Orbitron',monospace;font-size:24px;font-weight:900;
        color:#fff;margin:0;letter-spacing:.06em;">DIGITAL STOPWATCH</h1>
    <span style="font-family:'Share Tech Mono',monospace;font-size:10px;
        background:#0a1628;border:1px solid #00e5ff22;color:#00e5ff88;
        padding:3px 10px;border-radius:20px;margin-left:4px;">v4.0 · STANDALONE</span>
  </div>
  <p style="font-family:'Inter',sans-serif;color:#2a5070;font-size:12px;margin:0;">
  Precision centisecond timer · Lap tracking · Session history · VHDL FSM reference</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  MAIN DISPLAY  (fragment — ticks every 50 ms)
# ══════════════════════════════════════════════════════
@st.fragment(run_every=0.05)
def stopwatch_face():
    fsm_state = "IDLE"
    fsm_color = "#4a7ab5"
    fsm_glow  = "rgba(74,122,181,.25)"
    if st.session_state.sw_running and not st.session_state.sw_paused:
        fsm_state = "RUNNING"
        fsm_color = "#00e5ff"
        fsm_glow  = "rgba(0,229,255,.3)"
    elif st.session_state.sw_paused:
        fsm_state = "PAUSED"
        fsm_color = "#ffa726"
        fsm_glow  = "rgba(255,167,38,.3)"

    elapsed_ms         = get_elapsed_ms()
    mins, secs, cent   = ms_to_parts(elapsed_ms)

    # last lap split for display
    last_split = ""
    if st.session_state.lap_times:
        last_ms    = st.session_state.lap_times[-1][1]
        last_split = f"Last split: {fmt(last_ms)}"

    st.markdown(f"""
    <style>
    @keyframes colonBlink {{ 0%,49%{{opacity:1}} 50%,100%{{opacity:.12}} }}
    @keyframes pulse {{ 0%,100%{{box-shadow:0 0 30px rgba(0,229,255,.08)}}
                        50%{{box-shadow:0 0 50px rgba(0,229,255,.18)}} }}
    </style>
    <div style="background:linear-gradient(180deg,#06090f 0%,#080c18 100%);
        border:1px solid #1e3050;border-radius:24px;padding:40px 32px 32px;
        text-align:center;margin-bottom:4px;position:relative;overflow:hidden;
        animation: pulse 2s ease-in-out infinite;">
      <!-- scanline overlay -->
      <div style="position:absolute;inset:0;pointer-events:none;
          background:repeating-linear-gradient(0deg,transparent,transparent 3px,
            rgba(0,229,255,.008) 3px,rgba(0,229,255,.008) 4px);border-radius:24px;"></div>
      <!-- corner accents -->
      <div style="position:absolute;top:12px;left:12px;width:20px;height:20px;
          border-top:2px solid {fsm_color}44;border-left:2px solid {fsm_color}44;border-radius:4px 0 0 0;"></div>
      <div style="position:absolute;top:12px;right:12px;width:20px;height:20px;
          border-top:2px solid {fsm_color}44;border-right:2px solid {fsm_color}44;border-radius:0 4px 0 0;"></div>
      <div style="position:absolute;bottom:12px;left:12px;width:20px;height:20px;
          border-bottom:2px solid {fsm_color}44;border-left:2px solid {fsm_color}44;border-radius:0 0 0 4px;"></div>
      <div style="position:absolute;bottom:12px;right:12px;width:20px;height:20px;
          border-bottom:2px solid {fsm_color}44;border-right:2px solid {fsm_color}44;border-radius:0 0 4px 0;"></div>

      <!-- state badge -->
      <div style="display:inline-flex;align-items:center;gap:6px;margin-bottom:24px;
          font-family:'Orbitron',monospace;font-size:9px;font-weight:700;letter-spacing:.25em;
          color:{fsm_color};background:rgba(0,0,0,.5);border:1px solid {fsm_color}33;
          border-radius:20px;padding:5px 16px;box-shadow:0 0 16px {fsm_glow};">
        <span style="width:6px;height:6px;border-radius:50%;background:{fsm_color};
            {'animation:colonBlink .8s step-end infinite' if fsm_state=='RUNNING' else ''}"></span>
        {fsm_state}
      </div>

      <!-- main time display -->
      <div style="font-family:'Orbitron',monospace;font-size:clamp(52px,11vw,92px);
          font-weight:900;letter-spacing:.04em;line-height:1;margin-bottom:6px;">
        <span style="color:#ffffff;
            text-shadow:0 0 30px rgba(0,229,255,.8),0 0 60px rgba(0,229,255,.3);">{mins:02d}</span>
        <span style="color:{fsm_color};font-size:.8em;
            animation:colonBlink 1s step-end infinite;
            text-shadow:0 0 20px {fsm_color};">:</span>
        <span style="color:#ffffff;
            text-shadow:0 0 30px rgba(0,229,255,.8),0 0 60px rgba(0,229,255,.3);">{secs:02d}</span>
        <span style="color:#00e5ff33;font-size:.38em;vertical-align:middle;margin:0 2px;">.</span>
        <span style="color:{fsm_color}bb;font-size:.48em;
            text-shadow:0 0 14px {fsm_color}66;">{cent:02d}</span>
      </div>

      <!-- labels -->
      <div style="display:flex;justify-content:center;gap:64px;
          font-family:'Share Tech Mono',monospace;font-size:9px;
          color:#1a3a5a;letter-spacing:.25em;margin-top:8px;">
        <span>MIN</span><span style="margin-left:4px">SEC</span><span style="margin-left:-8px">CS</span>
      </div>

      <!-- last split -->
      <div style="margin-top:16px;font-family:'Share Tech Mono',monospace;font-size:11px;
          color:#2a5070;letter-spacing:.1em;min-height:18px;">
        {last_split}
      </div>
    </div>
    """, unsafe_allow_html=True)

stopwatch_face()

# ══════════════════════════════════════════════════════
#  MINUTE PROGRESS BAR
# ══════════════════════════════════════════════════════
if show_progress:
    @st.fragment(run_every=0.05)
    def progress_bar():
        elapsed_ms = get_elapsed_ms()
        secs_in_min = (elapsed_ms // 1000) % 60
        pct = secs_in_min / 60
        st.markdown(f"""
        <div style="margin:6px 0 4px;display:flex;align-items:center;gap:12px;">
          <span style="font-family:'Share Tech Mono',monospace;font-size:10px;
                       color:#2a5070;letter-spacing:.1em;white-space:nowrap;">MINUTE</span>
          <div style="flex:1;background:#0d1422;border-radius:4px;height:6px;
                      border:1px solid #1e3050;overflow:hidden;">
            <div style="width:{pct*100:.1f}%;height:100%;
                background:linear-gradient(90deg,#0060c0,#00e5ff);
                border-radius:4px;transition:width .1s linear;"></div>
          </div>
          <span style="font-family:'Share Tech Mono',monospace;font-size:10px;
                       color:#2a5070;letter-spacing:.05em;white-space:nowrap;">{secs_in_min:02d}s</span>
        </div>
        """, unsafe_allow_html=True)
    progress_bar()

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  CONTROL BUTTONS
# ══════════════════════════════════════════════════════
st.markdown("""
<div style="font-family:'Orbitron',monospace;font-size:10px;color:#1a3050;
            letter-spacing:.15em;margin-bottom:8px;">◈ CONTROLS</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    label = "▶  RESUME" if st.session_state.sw_paused else "▶  START"
    if st.button(label, use_container_width=True, key="btn-start"):
        if not st.session_state.sw_running:
            st.session_state.sw_running  = True
            st.session_state.sw_paused   = False
            st.session_state.start_time  = time.time()
            st.session_state.pause_accum = 0.0
            st.session_state.lap_times   = []
            st.session_state.best_lap    = None
            st.session_state.worst_lap   = None
        elif st.session_state.sw_paused:
            st.session_state.sw_paused  = False
            st.session_state.start_time = time.time()
        st.rerun()

with col2:
    if st.button("⏸  PAUSE", use_container_width=True, key="btn-pause"):
        if st.session_state.sw_running and not st.session_state.sw_paused:
            now = time.time()
            # KEY FIX: accumulate time BEFORE clearing start_time
            st.session_state.pause_accum += now - st.session_state.start_time
            st.session_state.sw_paused   = True
            st.session_state.start_time  = None
        st.rerun()

with col3:
    if st.button("⏹  RESET", use_container_width=True, key="btn-reset"):
        # Save session to history before resetting
        total_ms = get_elapsed_ms()
        if total_ms > 0:
            st.session_state.sessions.append({
                "time":   time.strftime("%H:%M:%S"),
                "total":  fmt(total_ms),
                "laps":   len(st.session_state.lap_times),
                "best":   fmt(st.session_state.best_lap)  if st.session_state.best_lap  else "—",
                "worst":  fmt(st.session_state.worst_lap) if st.session_state.worst_lap else "—",
            })
            # keep last 10 sessions
            st.session_state.sessions = st.session_state.sessions[-10:]
        st.session_state.sw_running  = False
        st.session_state.sw_paused   = False
        st.session_state.pause_accum = 0.0
        st.session_state.start_time  = None
        st.session_state.lap_times   = []
        st.session_state.best_lap    = None
        st.session_state.worst_lap   = None
        st.rerun()

with col4:
    if st.button("🏁  LAP", use_container_width=True, key="btn-lap"):
        if st.session_state.sw_running and not st.session_state.sw_paused and st.session_state.start_time:
            total_ms = get_elapsed_ms()
            # split = time since last lap (or since start)
            if st.session_state.lap_times:
                prev_total = st.session_state.lap_times[-1][2]
            else:
                prev_total = 0
            split_ms = total_ms - prev_total
            lap_num  = len(st.session_state.lap_times) + 1
            st.session_state.lap_times.append((lap_num, split_ms, total_ms))
            # track best / worst
            if st.session_state.best_lap is None or split_ms < st.session_state.best_lap:
                st.session_state.best_lap = split_ms
            if st.session_state.worst_lap is None or split_ms > st.session_state.worst_lap:
                st.session_state.worst_lap = split_ms
        st.rerun()

st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  LIVE METRICS
# ══════════════════════════════════════════════════════
if show_metrics:
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:10px;color:#1a3050;
                letter-spacing:.15em;margin-bottom:10px;">◈ LIVE METRICS</div>
    """, unsafe_allow_html=True)

    @st.fragment(run_every=0.1)
    def live_metrics():
        elapsed_ms       = get_elapsed_ms()
        mins, secs, cent = ms_to_parts(elapsed_ms)
        laps             = len(st.session_state.lap_times)
        best  = fmt(st.session_state.best_lap)  if st.session_state.best_lap  else "——"
        worst = fmt(st.session_state.worst_lap) if st.session_state.worst_lap else "——"

        c1, c2, c3, c4, c5, c6 = st.columns(6)
        c1.metric("Minutes",   f"{mins:02d}")
        c2.metric("Seconds",   f"{secs:02d}")
        c3.metric("Centisec",  f"{cent:02d}")
        c4.metric("Laps",      laps)
        c5.metric("Best Lap",  best)
        c6.metric("Worst Lap", worst)

    live_metrics()
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  FSM STATE DIAGRAM
# ══════════════════════════════════════════════════════
if show_fsm:
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:10px;color:#1a3050;
                letter-spacing:.15em;margin-bottom:10px;">◈ FSM STATE</div>
    """, unsafe_allow_html=True)

    fsm_now = "IDLE"
    if st.session_state.sw_running and not st.session_state.sw_paused:
        fsm_now = "RUNNING"
    elif st.session_state.sw_paused:
        fsm_now = "PAUSED"

    states_info = {
        "IDLE":    {"color":"#4a7ab5","icon":"⏹","desc":"Waiting"},
        "RUNNING": {"color":"#00e5ff","icon":"▶","desc":"Counting"},
        "PAUSED":  {"color":"#ffa726","icon":"⏸","desc":"Halted"},
    }
    active_i = {"IDLE":0,"RUNNING":1,"PAUSED":2}[fsm_now]
    cols = st.columns([2,1,2,1,2])

    for i, (state, info) in enumerate(states_info.items()):
        is_active = (i == active_i)
        with cols[i * 2]:
            color   = info["color"]
            border  = f"2px solid {color}" if is_active else "1px solid #1a2540"
            glow    = f"0 0 24px {color}44,inset 0 0 16px {color}11" if is_active else "none"
            bg      = f"linear-gradient(135deg,#0d1830,#0a1220)" if is_active else "#0a0d18"
            opacity = "1" if is_active else "0.35"
            st.markdown(f"""
            <div style="background:{bg};border:{border};border-radius:14px;
                padding:18px 12px;text-align:center;box-shadow:{glow};
                opacity:{opacity};transition:all .4s;">
              <div style="font-size:24px;margin-bottom:6px;">{info['icon']}</div>
              <div style="font-family:'Orbitron',monospace;font-size:10px;font-weight:700;
                  color:{color};letter-spacing:.15em;margin-bottom:3px;">{state}</div>
              <div style="font-family:'Share Tech Mono',monospace;font-size:9px;
                  color:{color}66;letter-spacing:.1em;">{info['desc']}</div>
            </div>""", unsafe_allow_html=True)
        if i < 2:
            with cols[i * 2 + 1]:
                arrow_color = "#2a5080" if (i < active_i) else "#1a2540"
                st.markdown(f"""
                <div style="text-align:center;padding-top:24px;
                    font-family:Share Tech Mono,monospace;font-size:20px;
                    color:{arrow_color};">→</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown("---")

# ══════════════════════════════════════════════════════
#  LAP TIMES TABLE
# ══════════════════════════════════════════════════════
if show_laps:
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:10px;color:#1a3050;
                letter-spacing:.15em;margin-bottom:10px;">◈ LAP TIMES</div>
    """, unsafe_allow_html=True)

    if st.session_state.lap_times:
        # build HTML table
        rows_html = ""
        for lap_num, split_ms, total_ms in reversed(st.session_state.lap_times):
            is_best  = (split_ms == st.session_state.best_lap)
            is_worst = (split_ms == st.session_state.worst_lap)
            badge = ""
            row_color = "#c8d0e0"
            if is_best  and len(st.session_state.lap_times) > 1:
                badge = "<span style='background:#00e5ff22;color:#00e5ff;font-size:9px;padding:2px 6px;border-radius:4px;margin-left:6px;border:1px solid #00e5ff44'>BEST</span>"
                row_color = "#00e5ff"
            elif is_worst and len(st.session_state.lap_times) > 1:
                badge = "<span style='background:#ff475722;color:#ff4757;font-size:9px;padding:2px 6px;border-radius:4px;margin-left:6px;border:1px solid #ff475744'>SLOW</span>"
                row_color = "#ff8080"
            rows_html += f"""
            <tr>
              <td style="padding:10px 16px;color:#2a5070;font-size:12px;">LAP {lap_num:02d}{badge}</td>
              <td style="padding:10px 16px;color:{row_color};font-size:13px;font-weight:600;">{fmt(split_ms)}</td>
              <td style="padding:10px 16px;color:#2a5070;font-size:12px;">{fmt(total_ms)}</td>
            </tr>"""

        st.markdown(f"""
        <div style="background:#0a0d18;border:1px solid #1a2540;border-radius:14px;overflow:hidden;margin-bottom:16px;">
          <table style="width:100%;border-collapse:collapse;font-family:'Share Tech Mono',monospace;">
            <thead>
              <tr style="background:#0d1422;border-bottom:1px solid #1a2540;">
                <th style="padding:10px 16px;color:#2a4060;font-size:10px;letter-spacing:.15em;
                    font-weight:500;text-align:left;">LAP</th>
                <th style="padding:10px 16px;color:#2a4060;font-size:10px;letter-spacing:.15em;
                    font-weight:500;text-align:left;">SPLIT</th>
                <th style="padding:10px 16px;color:#2a4060;font-size:10px;letter-spacing:.15em;
                    font-weight:500;text-align:left;">TOTAL</th>
              </tr>
            </thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#0a0d18;border:1px dashed #1a2540;border-radius:14px;
            padding:24px;text-align:center;font-family:'Share Tech Mono',monospace;
            font-size:11px;color:#1a3050;margin-bottom:16px;">
        No laps recorded — press 🏁 LAP while running
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  SESSION HISTORY
# ══════════════════════════════════════════════════════
if show_history:
    with st.expander("◈  SESSION HISTORY", expanded=False):
        if st.session_state.sessions:
            rows = ""
            for s in reversed(st.session_state.sessions):
                rows += f"""
                <tr>
                  <td style="padding:8px 14px;color:#2a5070;font-size:11px;">{s['time']}</td>
                  <td style="padding:8px 14px;color:#c8d0e0;font-size:12px;">{s['total']}</td>
                  <td style="padding:8px 14px;color:#2a5070;font-size:11px;">{s['laps']}</td>
                  <td style="padding:8px 14px;color:#00e5ffaa;font-size:11px;">{s['best']}</td>
                  <td style="padding:8px 14px;color:#ff8080aa;font-size:11px;">{s['worst']}</td>
                </tr>"""
            st.markdown(f"""
            <table style="width:100%;border-collapse:collapse;font-family:'Share Tech Mono',monospace;">
              <thead>
                <tr style="border-bottom:1px solid #1a2540;">
                  <th style="padding:8px 14px;color:#1a3050;font-size:9px;letter-spacing:.15em;text-align:left;">TIME</th>
                  <th style="padding:8px 14px;color:#1a3050;font-size:9px;letter-spacing:.15em;text-align:left;">DURATION</th>
                  <th style="padding:8px 14px;color:#1a3050;font-size:9px;letter-spacing:.15em;text-align:left;">LAPS</th>
                  <th style="padding:8px 14px;color:#1a3050;font-size:9px;letter-spacing:.15em;text-align:left;">BEST</th>
                  <th style="padding:8px 14px;color:#1a3050;font-size:9px;letter-spacing:.15em;text-align:left;">WORST</th>
                </tr>
              </thead>
              <tbody>{rows}</tbody>
            </table>
            """, unsafe_allow_html=True)
            if st.button("🗑  Clear History", use_container_width=False):
                st.session_state.sessions = []
                st.rerun()
        else:
            st.markdown("""
            <div style="font-family:'Share Tech Mono',monospace;font-size:11px;
                        color:#1a3050;padding:12px;">
            No sessions yet — complete a run and press RESET to save it here.
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center;padding:20px;font-family:'Share Tech Mono',monospace;
    font-size:9px;color:#0f1e30;letter-spacing:.12em;
    border-top:1px solid #0d1830;margin-top:24px;">
DIGITAL STOPWATCH · STANDALONE MODE · VHDL FSM REFERENCE · IEEE STD 1076-1993
</div>""", unsafe_allow_html=True)