"""
app_phishguard_3d.py : PhishGuard // OPS — Détecteur de phishing (Streamlit)
Design "Game HUD Cyber" : fond particules réseau (JS), radar de scan, glitch,
scanlines, boot séquence, barres de risque animées.
Lancer : streamlit run app_phishguard_3d.py
"""

import json
import os
import re
import time
from datetime import datetime

import joblib
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html as composant_html

from extraction_simple import caracteristiques, indices

# --------------------------------------------------------------------------- Config page
st.set_page_config(
    page_title="PhishGuard OPS | Détecteur de Phishing",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from curseur_cyber import activer_curseur   # curseur animé (voir crédit dans « À propos »)
activer_curseur()

# --------------------------------------------------------------------------- CSS THEME HUD / GAME
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

:root{
  --bg:#04070f; --panel:rgba(7,14,28,.82); --panel2:rgba(10,20,38,.92);
  --line:rgba(0,229,255,.30); --line-dim:rgba(0,229,255,.12);
  --txt:#d7f5ff; --soft:#7fa8c9; --cyan:#00e5ff; --green:#39ff14;
  --red:#ff2d55; --amber:#ffb020; --violet:#b967ff;
}

body{ background:#04070f; }
.stApp{ background:transparent !important; color:var(--txt) !important; font-family:'Rajdhani',sans-serif !important; }
header[data-testid="stHeader"]{ background:transparent !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"], .main{ background:transparent !important; }
.block-container{ max-width:1000px; padding-top:1.6rem; }
h1,h2,h3,h4{ font-family:'Orbitron',sans-serif !important; letter-spacing:.6px; }
p,li,label,span{ font-family:'Rajdhani',sans-serif; }
.stMarkdown p{ color:var(--txt); }
[data-testid="stCaptionContainer"], .stCaption{ color:var(--soft) !important; font-family:'Share Tech Mono',monospace !important; }
hr{ border-color:var(--line-dim) !important; }

/* scanlines + vignette façon écran CRT */
.stApp::after{ content:""; position:fixed; inset:0; z-index:9998; pointer-events:none; opacity:.45;
  background:repeating-linear-gradient(0deg, rgba(0,0,0,.25) 0 1px, transparent 1px 3px); }
.stApp::before{ content:""; position:fixed; inset:0; z-index:9997; pointer-events:none;
  background:radial-gradient(ellipse at center, transparent 52%, rgba(0,0,0,.6) 100%); }

/* ---------------------------------------------------------------- inputs */
.stTextInput input, .stTextArea textarea, [data-baseweb="input"] input{
  background:rgba(4,10,20,.9) !important; color:var(--txt) !important;
  border:1px solid var(--line-dim) !important; border-radius:4px !important;
  caret-color:var(--cyan) !important; font-family:'Share Tech Mono',monospace !important; }
.stTextInput input:focus, .stTextArea textarea:focus{
  border-color:var(--cyan) !important; box-shadow:0 0 0 1px var(--cyan), 0 0 18px rgba(0,229,255,.35) !important; }
.stTextInput input::placeholder, .stTextArea textarea::placeholder{ color:#3d5a7a !important; }
.stTextInput label, .stTextArea label{ color:var(--soft) !important; letter-spacing:1px; text-transform:uppercase; font-size:.75rem !important; }

/* ---------------------------------------------------------------- boutons */
.stButton > button, .stDownloadButton > button{
  background:linear-gradient(180deg, rgba(0,229,255,.12), rgba(0,229,255,.03)) !important;
  color:var(--txt) !important; border:1px solid var(--line) !important;
  font-family:'Orbitron',sans-serif !important; font-size:.78rem !important; letter-spacing:1.5px !important;
  text-transform:uppercase !important; border-radius:3px !important;
  clip-path:polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
  transition:all .15s !important; }
.stButton > button:hover, .stDownloadButton > button:hover{
  border-color:var(--cyan) !important; color:#fff !important; transform:translateY(-2px);
  box-shadow:0 0 22px rgba(0,229,255,.45) !important; }
.stButton > button[kind="primary"]{
  background:linear-gradient(90deg, #0090c8, #0066ff) !important; border:none !important;
  color:#fff !important; font-weight:700 !important;
  box-shadow:0 0 20px rgba(0,150,255,.4) !important; }
.stButton > button[kind="primary"]:hover{ filter:brightness(1.2); box-shadow:0 0 32px rgba(0,180,255,.7) !important; }

/* ---------------------------------------------------------------- tabs / métriques / divers */
.stTabs [data-baseweb="tab-list"]{ gap:4px; border-bottom:1px solid var(--line-dim); }
.stTabs [data-baseweb="tab"]{ background:transparent !important; color:var(--soft) !important;
  font-family:'Orbitron',sans-serif !important; font-size:.72rem; letter-spacing:1.2px; }
.stTabs [aria-selected="true"]{ color:var(--cyan) !important; background:rgba(0,229,255,.10) !important;
  text-shadow:0 0 10px var(--cyan); }
[data-testid="stMetric"]{ background:var(--panel); border:1px solid var(--line-dim); border-radius:4px;
  padding:14px; clip-path:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px); }
[data-testid="stMetricValue"]{ color:var(--cyan) !important; font-family:'Orbitron',sans-serif !important;
  text-shadow:0 0 14px rgba(0,229,255,.6); }
[data-testid="stMetricLabel"]{ color:var(--soft) !important; font-family:'Share Tech Mono',monospace !important; font-size:.68rem !important; }
[data-testid="stExpander"]{ background:var(--panel); border:1px solid var(--line-dim); border-radius:4px; }
[data-testid="stFileUploader"]{ background:var(--panel) !important; border:1px dashed var(--line) !important; border-radius:4px !important; }
::-webkit-scrollbar{ width:6px; height:6px; } ::-webkit-scrollbar-track{ background:var(--bg); }
::-webkit-scrollbar-thumb{ background:#12324a; border-radius:3px; }

/* ---------------------------------------------------------------- sidebar : MISSION CONTROL */
[data-testid="stSidebar"]{ background:linear-gradient(90deg, rgba(3,8,18,.42) 0%, rgba(3,8,18,.16) 65%, rgba(3,8,18,0) 100%) !important;
  border:none !important; box-shadow:none !important; }
[data-testid="stSidebar"] > div{ border:none !important; box-shadow:none !important; }
[data-testid="stSidebarResizeHandle"], [data-testid="stSidebar"] [class*="ResizeHandle"], [data-testid="stSidebar"] [role="separator"]{ background:transparent !important; border:none !important; width:0 !important; opacity:0 !important; }
[data-testid="stSidebar"] > div, [data-testid="stSidebarContent"], [data-testid="stSidebarHeader"], [data-testid="stSidebarUserContent"]{ background:transparent !important; }
[data-testid="stSidebar"] *{ color:var(--txt); }
[data-testid="stSidebar"] [role="radiogroup"]{ gap:6px; }
[data-testid="stSidebar"] [role="radiogroup"] label{ width:100%; padding:11px 14px; border-radius:3px;
  border:1px solid transparent; cursor:pointer; transition:all .15s;
  clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px); }
[data-testid="stSidebar"] [role="radiogroup"] label:hover{ background:rgba(0,229,255,.08); border-color:var(--line-dim); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
  background:rgba(0,229,255,.14); border-color:var(--cyan);
  box-shadow:0 0 16px rgba(0,229,255,.25) inset, 0 0 10px rgba(0,229,255,.15); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{ color:#fff; font-weight:700; font-family:'Orbitron',sans-serif; font-size:.75rem; letter-spacing:1px; }
[data-testid="stSidebar"] [role="radiogroup"] label p{ font-size:.82rem; }
.marque{ display:flex; align-items:center; gap:16px; padding:8px 4px 20px 4px; margin-bottom:10px; border:none; }
.marque .logo{ position:relative; width:46px; height:46px; display:flex; align-items:center; justify-content:center; font-size:1.9rem;
  filter:drop-shadow(0 0 10px rgba(0,229,255,.85)); animation:flotte 3s ease-in-out infinite; }
.marque .logo::before{ content:""; position:absolute; inset:-4px; border-radius:50%; border:1px dashed rgba(0,229,255,.65); animation:tourne2 8s linear infinite; }
.marque .logo::after{ content:""; position:absolute; inset:-4px; border-radius:50%; border:1px solid rgba(0,229,255,.5); animation:onde 2.6s ease-out infinite; }
.marque .nom{ display:inline-block; font-family:'Orbitron',sans-serif; font-size:1.2rem; font-weight:900; letter-spacing:2px;
  background:linear-gradient(90deg,#ffffff 0%,#00e5ff 25%,#0066ff 50%,#00e5ff 75%,#ffffff 100%); background-size:250% 100%;
  -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; color:transparent;
  animation:brille 4s linear infinite, neon 2.6s ease-in-out infinite, secousse 6s steps(1) infinite; }
.marque .sous{ color:var(--soft); font-size:.66rem; letter-spacing:3px; text-transform:uppercase; font-family:'Share Tech Mono',monospace; margin-top:2px; }
.marque .sous::after{ content:"_"; margin-left:3px; color:var(--cyan); animation:curseur 1s steps(1) infinite; }
@keyframes flotte{ 0%,100%{ transform:translateY(0); } 50%{ transform:translateY(-3px); } }
@keyframes tourne2{ to{ transform:rotate(360deg); } }
@keyframes onde{ 0%{ transform:scale(1); opacity:.8; } 100%{ transform:scale(1.7); opacity:0; } }
@keyframes brille{ to{ background-position:-250% 0; } }
@keyframes neon{ 0%,100%{ filter:drop-shadow(0 0 4px rgba(0,229,255,.5)); } 50%{ filter:drop-shadow(0 0 13px rgba(0,229,255,.95)); } }
@keyframes secousse{ 0%,93%,100%{ transform:none; } 94%{ transform:translate(-2px,0) skewX(-8deg); } 96%{ transform:translate(2px,0) skewX(8deg); } 98%{ transform:translate(-1px,0); } }
@keyframes curseur{ 0%,50%{ opacity:1; } 51%,100%{ opacity:0; } }

/* ---------------------------------------------------------------- HUD cards */
.hud{ background:var(--panel); border:1px solid var(--line-dim); border-radius:4px;
  padding:1.15rem 1.35rem; margin-bottom:1rem; position:relative;
  backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px);
  clip-path:polygon(16px 0,100% 0,100% calc(100% - 16px),calc(100% - 16px) 100%,0 100%,0 16px); }
.hud::before{ content:""; position:absolute; top:0; left:0; width:30px; height:30px;
  border-top:2px solid var(--cyan); border-left:2px solid var(--cyan); opacity:.7; }
.hud::after{ content:""; position:absolute; bottom:0; right:0; width:30px; height:30px;
  border-bottom:2px solid var(--cyan); border-right:2px solid var(--cyan); opacity:.7; }
.hud-danger{ border-color:rgba(255,45,85,.5); } .hud-danger::before,.hud-danger::after{ border-color:var(--red); }
.hud-warning{ border-color:rgba(255,176,32,.5); } .hud-warning::before,.hud-warning::after{ border-color:var(--amber); }
.hud-safe{ border-color:rgba(57,255,20,.4); } .hud-safe::before,.hud-safe::after{ border-color:var(--green); }

/* ---------------------------------------------------------------- header terminal */
.terminal-header{ background:linear-gradient(120deg, rgba(0,60,90,.35), rgba(6,12,26,.9) 60%);
  border:1px solid var(--line-dim); border-radius:4px; padding:1.2rem 1.5rem; margin-bottom:1.2rem;
  position:relative; overflow:hidden; clip-path:polygon(20px 0,100% 0,100% calc(100% - 20px),calc(100% - 20px) 100%,0 100%,0 20px); }
.terminal-header::after{ content:""; position:absolute; right:-50px; top:-50px; width:220px; height:220px; border-radius:50%;
  background:radial-gradient(circle, rgba(0,229,255,.20), transparent 65%); }
.status-badge{ display:inline-block; padding:5px 14px; border-radius:2px; font-family:'Orbitron',sans-serif;
  font-size:.66rem; font-weight:700; letter-spacing:2px; }
.badge-online{ background:rgba(57,255,20,.08); color:var(--green); border:1px solid rgba(57,255,20,.5);
  box-shadow:0 0 14px rgba(57,255,20,.25); animation:blink 1.6s ease-in-out infinite; }
@keyframes blink{ 0%,100%{opacity:1;} 50%{opacity:.55;} }

/* ---------------------------------------------------------------- glitch titre */
.glitch{ font-family:'Orbitron',sans-serif; position:relative; display:inline-block; color:#fff; }
.glitch::before,.glitch::after{ content:attr(data-text); position:absolute; left:0; top:0; width:100%; overflow:hidden; }
.glitch::before{ color:var(--cyan); animation:gl1 2.8s infinite linear alternate; opacity:.85; }
.glitch::after{ color:var(--red); animation:gl2 2.2s infinite linear alternate; opacity:.85; }
@keyframes gl1{ 0%{clip-path:inset(12% 0 74% 0); transform:translate(-2px,0);} 40%{clip-path:inset(48% 0 32% 0); transform:translate(2px,0);}
  80%{clip-path:inset(70% 0 8% 0); transform:translate(-1px,0);} 100%{clip-path:inset(30% 0 52% 0); transform:translate(1px,0);} }
@keyframes gl2{ 0%{clip-path:inset(62% 0 18% 0); transform:translate(2px,0);} 40%{clip-path:inset(10% 0 78% 0); transform:translate(-2px,0);}
  80%{clip-path:inset(40% 0 40% 0); transform:translate(1px,0);} 100%{clip-path:inset(80% 0 4% 0); transform:translate(-1px,0);} }

/* ---------------------------------------------------------------- boot splash */
.splash{ height:72vh; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:16px; }
.splash .bouclier{ font-size:4.2rem; animation:pouls 1.3s ease-in-out infinite;
  filter:drop-shadow(0 0 22px rgba(0,229,255,.7)); }
.splash .titre{ font-family:'Orbitron',sans-serif; font-size:1.7rem; font-weight:900; letter-spacing:6px; }
.splash .texte{ color:var(--soft); font-size:.85rem; letter-spacing:2px; font-family:'Share Tech Mono',monospace; }
.splash .barre{ width:280px; height:5px; background:rgba(255,255,255,.06); border:1px solid var(--line-dim);
  border-radius:99px; overflow:hidden; }
.splash .barre > div{ height:100%; width:40%; background:linear-gradient(90deg,#0077ff,var(--cyan));
  box-shadow:0 0 14px var(--cyan); animation:glisse 1.1s ease-in-out infinite; }
.boot-log{ font-family:'Share Tech Mono',monospace; font-size:.78rem; color:var(--green); width:340px; }
.boot-log .ligne{ opacity:0; animation:apparait .25s forwards; margin:2px 0; }
@keyframes apparait{ to{opacity:1;} }
@keyframes pouls{ 0%,100%{transform:scale(1);} 50%{transform:scale(1.14);} }
@keyframes glisse{ 0%{margin-left:-40%;} 100%{margin-left:100%;} }

/* ---------------------------------------------------------------- radar */
.radar{ width:170px; height:170px; margin:0 auto; border-radius:50%; position:relative; overflow:hidden;
  border:1px solid rgba(0,229,255,.55); background:radial-gradient(circle, rgba(0,229,255,.07) 0%, rgba(0,18,36,.75) 72%);
  box-shadow:0 0 34px rgba(0,229,255,.28), inset 0 0 34px rgba(0,229,255,.16); }
.radar .grid{ position:absolute; inset:0; border-radius:50%;
  background:repeating-radial-gradient(circle, transparent 0 32px, rgba(0,229,255,.20) 32px 33px); }
.radar .cross{ position:absolute; inset:0;
  background:linear-gradient(rgba(0,229,255,.16) 1px, transparent 1px) center/100% 1px no-repeat,
             linear-gradient(90deg, rgba(0,229,255,.16) 1px, transparent 1px) center/1px 100% no-repeat; }
.radar .sweep{ position:absolute; inset:0; border-radius:50%;
  background:conic-gradient(from 0deg, rgba(0,229,255,.6), rgba(0,229,255,.10) 70deg, transparent 95deg);
  animation:sweep 1.8s linear infinite; }
@keyframes sweep{ to{ transform:rotate(360deg); } }
.radar-text{ text-align:center; font-family:'Orbitron',sans-serif; letter-spacing:3px; font-size:.72rem;
  color:var(--cyan); margin-top:14px; animation:blink 1s steps(2) infinite; text-shadow:0 0 12px var(--cyan); }

/* ---------------------------------------------------------------- barre de risque */
.risk-zone{ margin:10px 0 4px 0; }
.risk-meta{ display:flex; justify-content:space-between; font-family:'Share Tech Mono',monospace;
  font-size:.68rem; color:var(--soft); margin-bottom:4px; }
.risk-bar{ height:20px; background:rgba(255,255,255,.05); border:1px solid var(--line-dim); border-radius:3px;
  overflow:hidden; position:relative; }
.risk-fill{ height:100%; position:relative; transition:width 1s cubic-bezier(.2,.8,.2,1);
  box-shadow:0 0 22px rgba(0,229,255,.35); }
.risk-fill::after{ content:""; position:absolute; inset:0;
  background:repeating-linear-gradient(-45deg, rgba(255,255,255,.20) 0 8px, transparent 8px 16px);
  animation:stripes .8s linear infinite; }
@keyframes stripes{ to{ transform:translateX(23px); } }
.risk-mark{ position:absolute; top:-5px; bottom:-5px; width:2px; background:rgba(255,255,255,.45); }

/* ---------------------------------------------------------------- tuiles accueil */
.grille{ display:grid; gap:12px; margin:6px 0 18px 0; }
.g3{ grid-template-columns:repeat(3,1fr); } .g4{ grid-template-columns:repeat(4,1fr); } .g2{ grid-template-columns:repeat(2,1fr); }
@media (max-width:800px){ .g3,.g4,.g2{ grid-template-columns:1fr; } }
.tuile{ background:var(--panel); border:1px solid var(--line-dim); border-radius:4px; padding:16px 18px;
  clip-path:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px);
  transition:all .2s; }
.tuile:hover{ border-color:var(--line); box-shadow:0 0 20px rgba(0,229,255,.15); transform:translateY(-3px); }
.tuile .nombre{ font-family:'Orbitron',sans-serif; font-size:1.8rem; font-weight:900; color:var(--cyan);
  text-shadow:0 0 16px rgba(0,229,255,.6); }
.tuile .nombre.rouge{ color:var(--red); text-shadow:0 0 16px rgba(255,45,85,.6); }
.tuile .nombre.vert{ color:var(--green); text-shadow:0 0 16px rgba(57,255,20,.6); }
.tuile .legende{ color:var(--soft); font-size:.82rem; font-family:'Share Tech Mono',monospace; }
.tuile h4{ margin:6px 0 4px 0; font-size:.95rem; color:#fff; }
.tuile p{ margin:0; color:var(--soft); font-size:.88rem; line-height:1.5; }
.num{ display:inline-flex; width:28px; height:28px; border-radius:50%; align-items:center; justify-content:center;
  font-family:'Orbitron',sans-serif; font-weight:700; font-size:.8rem;
  background:rgba(0,229,255,.12); color:var(--cyan); border:1px solid var(--line); box-shadow:0 0 12px rgba(0,229,255,.3); }
.titre-section{ font-size:1.05rem; font-weight:700; margin:24px 0 10px 0; display:flex; align-items:center; gap:10px;
  font-family:'Orbitron',sans-serif; letter-spacing:1.5px; color:#fff; text-transform:uppercase; }
.titre-section::after{ content:""; flex:1; height:1px; background:linear-gradient(90deg, var(--line), transparent); }
.signe{ background:var(--panel); border:1px solid var(--line-dim); border-left:3px solid var(--amber);
  border-radius:3px; padding:11px 14px; color:#ffe9c4; font-size:.92rem; }
.reflexe{ background:var(--panel); border:1px solid var(--line-dim); border-left:3px solid var(--green);
  border-radius:3px; padding:11px 14px; color:#d9ffd2; font-size:.92rem; }
.source{ color:#41608a; font-size:.75rem; font-family:'Share Tech Mono',monospace; margin-top:4px; }

.footer{ text-align:center; color:#41608a; font-size:.75rem; font-family:'Share Tech Mono',monospace;
  margin-top:2.5rem; padding:1.2rem; border-top:1px solid var(--line-dim); letter-spacing:1px; }

/* fond animé : le conteneur juste après l'ancre devient le canvas plein écran */
div:has(> #bg-anchor) + .element-container{ position:fixed !important; top:0 !important; left:0 !important;
  width:100vw !important; height:100vh !important; z-index:-1 !important; pointer-events:none !important; }
div:has(> #bg-anchor) + .element-container iframe{ width:100% !important; height:100% !important; border:none !important; }

/* cube 3D rotatif (page d'accueil) */
.scene3d{ width:120px; height:120px; perspective:600px; flex:none; }
.cube{ width:100%; height:100%; position:relative; transform-style:preserve-3d; animation:tourne 9s linear infinite; }
.cube .f{ position:absolute; width:120px; height:120px; display:flex; align-items:center; justify-content:center; font-size:2.4rem;
  background:rgba(0,229,255,.07); border:1.5px solid rgba(0,229,255,.75); box-shadow:0 0 24px rgba(0,229,255,.35) inset, 0 0 14px rgba(0,229,255,.25); }
.cube .f1{ transform:translateZ(60px); } .cube .f2{ transform:rotateY(90deg) translateZ(60px); }
.cube .f3{ transform:rotateY(180deg) translateZ(60px); } .cube .f4{ transform:rotateY(-90deg) translateZ(60px); }
.cube .f5{ transform:rotateX(90deg) translateZ(60px); } .cube .f6{ transform:rotateX(-90deg) translateZ(60px); }
@keyframes tourne{ from{ transform:rotateX(-20deg) rotateY(0deg);} to{ transform:rotateX(-20deg) rotateY(360deg);} }
.hero-flex{ display:flex; align-items:center; gap:28px; flex-wrap:wrap; }

/* ---------- fonds blancs -> bleu foncé (tableaux, zones de texte, upload, expander, listes) */
/* tableau sombre maison (remplace st.dataframe, blanc sur certaines versions) */
.tabsombre{ max-height:420px; overflow:auto; border:1px solid var(--line-dim); border-radius:4px; background:rgba(7,14,28,.9); margin-bottom:10px; }
.tabsombre table{ width:100%; border-collapse:collapse; font-family:'Share Tech Mono',monospace; font-size:.82rem; color:var(--txt); }
.tabsombre th{ position:sticky; top:0; background:#0c1b33; color:var(--cyan); text-align:left; padding:8px 12px; letter-spacing:1px; border-bottom:1px solid var(--line); }
.tabsombre td{ padding:7px 12px; border-bottom:1px solid rgba(0,229,255,.08); word-break:break-all; }
.tabsombre tr:hover td{ background:rgba(0,229,255,.07); }
.tabsombre .d-bloquer{ color:#ff2d55; font-weight:700; } .tabsombre .d-vérifier{ color:#ffb020; font-weight:700; } .tabsombre .d-autoriser{ color:#39ff14; font-weight:700; }
[data-testid="stFileUploader"] section, [data-testid="stFileUploaderDropzone"]{ background:rgba(7,14,28,.9) !important; color:var(--txt) !important; border:1px dashed var(--line) !important; }
[data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span, [data-testid="stFileUploader"] p{ color:var(--soft) !important; }
[data-testid="stFileUploader"] button{ background:rgba(0,229,255,.12) !important; color:var(--txt) !important; border:1px solid var(--line) !important; }
.stTextArea textarea, .stTextArea [data-baseweb="textarea"], [data-baseweb="base-input"], [data-baseweb="textarea"]{ background:rgba(4,10,20,.9) !important; color:var(--txt) !important; }
[data-testid="stExpander"] details, [data-testid="stExpander"] summary, [data-testid="stExpanderDetails"]{ background:var(--panel) !important; color:var(--txt) !important; }
[data-testid="stExpander"] summary:hover{ background:rgba(0,229,255,.08) !important; }
[data-baseweb="select"] > div, [data-baseweb="popover"] *, [role="listbox"]{ background:#0a1424 !important; color:var(--txt) !important; }
[data-testid="stMetric"], [data-testid="stMetric"] *{ background-color:transparent; }
[data-testid="stAlert"]{ background:rgba(0,229,255,.08) !important; color:var(--txt) !important; border:1px solid var(--line-dim); }
code, pre, [data-testid="stCode"]{ background:#0a1424 !important; color:#9be7ff !important; }
.stDownloadButton > button{ background:linear-gradient(180deg, rgba(0,229,255,.12), rgba(0,229,255,.03)) !important; color:var(--txt) !important; }

/* ---------- partie « Pourquoi ce score ? » */
.pq{ display:grid; gap:10px; margin:8px 0 12px 0; }
.pq .ligne{ display:flex; align-items:center; gap:14px; background:var(--panel); border:1px solid var(--line-dim);
  border-left:4px solid var(--c); border-radius:3px; padding:11px 14px; }
.pq .ico{ font-size:1.5rem; color:var(--c); text-shadow:0 0 12px var(--c); font-family:'Orbitron',sans-serif; width:30px; text-align:center; }
.pq .nom{ color:#fff; font-weight:700; font-size:.98rem; }
.pq .sens{ color:var(--c); font-size:.82rem; font-family:'Share Tech Mono',monospace; }
.pq .expl{ color:var(--soft); font-size:.85rem; }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------- FOND ANIMÉ 3D (hameçon, grille, particules)
st.markdown('<div id="bg-anchor"></div>', unsafe_allow_html=True)
composant_html("""
<!DOCTYPE html><html><head><style>html,body{margin:0;overflow:hidden;background:transparent}canvas{display:block}</style></head><body><script>
try{var fe=window.frameElement;if(fe){fe.style.setProperty('position','fixed','important');fe.style.setProperty('top','0','important');fe.style.setProperty('left','0','important');fe.style.setProperty('width','100vw','important');fe.style.setProperty('height','100vh','important');fe.style.setProperty('border','0','important');fe.style.setProperty('z-index','-1','important');fe.style.setProperty('pointer-events','none','important');var pc=fe.parentElement;if(pc){pc.style.setProperty('position','fixed','important');pc.style.setProperty('top','0','important');pc.style.setProperty('left','0','important');pc.style.setProperty('width','100vw','important');pc.style.setProperty('height','100vh','important');pc.style.setProperty('z-index','-1','important');pc.style.setProperty('pointer-events','none','important');}}}catch(e){}
function go(){
(function(){
  var W=innerWidth,H=innerHeight;
  var CY=0x00e5ff,BL=0x0066ff,RD=0xff2d55,GR=0x39ff14,i;
  var scene=new THREE.Scene();
  scene.fog=new THREE.FogExp2(0x04070f,0.014);
  var camera=new THREE.PerspectiveCamera(60,W/H,0.1,300);
  camera.position.set(0,3,14);
  var renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));
  renderer.setSize(W,H);
  renderer.setClearColor(0x000000,0);
  document.body.appendChild(renderer.domElement);

  function lineMat(c,o){return new THREE.LineBasicMaterial({color:c,transparent:true,opacity:o,blending:THREE.AdditiveBlending,depthWrite:false});}
  function addMat(c,o){return new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:o,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});}
  function ptsMat(c,s,o){return new THREE.PointsMaterial({color:c,size:s,transparent:true,opacity:o,blending:THREE.AdditiveBlending,depthWrite:false});}
  function label(txt,color,size){
    var c=document.createElement('canvas');c.width=512;c.height=64;
    var x=c.getContext('2d');x.font='bold 30px Courier New, monospace';x.fillStyle=color;x.textBaseline='middle';x.fillText(txt,8,32);
    var sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),transparent:true,opacity:0.9,blending:THREE.AdditiveBlending,depthWrite:false}));
    sp.center.set(0,0.5);sp.scale.set(size*8,size,1);return sp;
  }

  /* ---- HAMECON (phishing) */
  var hook=new THREE.Group();
  var curve=new THREE.CatmullRomCurve3([new THREE.Vector3(0,6,0),new THREE.Vector3(0,2,0),new THREE.Vector3(0,-1.5,0),new THREE.Vector3(0.9,-3.2,0),new THREE.Vector3(2.4,-3.5,0),new THREE.Vector3(3.2,-2.3,0),new THREE.Vector3(2.9,-1,0)]);
  var hm=new THREE.Mesh(new THREE.TubeGeometry(curve,64,0.11,6,false),addMat(RD,0.8));hm.material.wireframe=true;hook.add(hm);
  var barb=new THREE.Mesh(new THREE.ConeGeometry(0.3,0.8,6),addMat(RD,0.9));barb.material.wireframe=true;barb.position.set(2.9,-0.6,0);hook.add(barb);
  var eye=new THREE.Mesh(new THREE.TorusGeometry(0.4,0.06,8,24),addMat(RD,0.9));eye.position.set(0,6.4,0);hook.add(eye);
  var fl=new THREE.BufferGeometry();fl.setAttribute('position',new THREE.BufferAttribute(new Float32Array([0,6.8,0,0,45,0]),3));
  hook.add(new THREE.LineSegments(fl,lineMat(RD,0.45)));
  hook.position.set(-18,-1,-12);scene.add(hook);

  /* ---- sol + onde de scan + particules */
  var grid=new THREE.GridHelper(240,120,CY,CY);
  grid.material.transparent=true;grid.material.opacity=0.2;grid.material.blending=THREE.AdditiveBlending;grid.material.depthWrite=false;
  grid.position.y=-4.5;scene.add(grid);
  var pulse=new THREE.Mesh(new THREE.RingGeometry(0.96,1,64),addMat(CY,0.6));
  pulse.rotation.x=-Math.PI/2;pulse.position.set(0,-4.45,-9);scene.add(pulse);
  var N=1000,pos=new Float32Array(N*3);
  for(i=0;i<N;i++){pos[i*3]=(Math.random()-0.5)*90;pos[i*3+1]=Math.random()*38-6;pos[i*3+2]=-120+Math.random()*140;}
  var pGeo=new THREE.BufferGeometry();pGeo.setAttribute('position',new THREE.BufferAttribute(pos,3));
  var pp=new THREE.Points(pGeo,ptsMat(CY,0.1,0.6));pp.frustumCulled=false;scene.add(pp);

  /* ---- souris + redimensionnement */
  var mx=0,my=0;
  addEventListener('mousemove',function(ev){mx=ev.clientX/innerWidth-0.5;my=ev.clientY/innerHeight-0.5;});
  addEventListener('resize',function(){W=innerWidth;H=innerHeight;camera.aspect=W/H;camera.updateProjectionMatrix();renderer.setSize(W,H);});

  var clock=new THREE.Clock();
  function loop(){
    var t=clock.getElapsedTime(),q;

    
    hook.rotation.y=t*0.5;hook.rotation.z=Math.sin(t*0.8)*0.12;

    

    grid.position.z=(t*5)%2;
    var kk=(t*0.22)%1,sz=1+kk*48;
    pulse.scale.set(sz,sz,sz);pulse.material.opacity=0.6*(1-kk);
    var pa=pGeo.attributes.position.array;
    for(q=0;q<N;q++){pa[q*3+2]+=0.09;if(pa[q*3+2]>20){pa[q*3+2]=-120;pa[q*3]=(Math.random()-0.5)*90;}}
    pGeo.attributes.position.needsUpdate=true;

    camera.position.x+=((Math.sin(t*0.18)*3+mx*5)-camera.position.x)*0.03;
    camera.position.y+=((3+Math.cos(t*0.13)*0.8-my*3)-camera.position.y)*0.03;
    camera.lookAt(0,2,-9);
    renderer.render(scene,camera);
    requestAnimationFrame(loop);
  }
  loop();
})();

}
function load(u,fail){var s=document.createElement('script');s.src=u;s.onload=function(){go();setTimeout(function(){window.dispatchEvent(new Event('resize'));},400);};s.onerror=fail;document.head.appendChild(s);}
load('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js',function(){load('https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js',function(){});});
</script></body></html>
""", height=0)

# --------------------------------------------------------------------------- alertes HUD
ALERTES = {"error": "#ff2d55", "warning": "#ffb020", "info": "#00e5ff", "success": "#39ff14"}

def alerte(genre, texte):
    c = ALERTES[genre]
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texte)
    st.markdown(f'<div style="background:{c}14;border:1px solid {c}66;border-left:4px solid {c};border-radius:3px;'
                f'padding:12px 16px;margin:8px 0;color:#eaffff;font-family:Rajdhani,sans-serif;'
                f'box-shadow:0 0 16px {c}22;">{t}</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------- SONS (effets courts générés par le navigateur, aucun fichier audio)
SON_INSTALL = """
<script>
(function(){
  try{var fe=window.frameElement;var c=fe.closest('.element-container,[data-testid=stElementContainer]');if(c)c.style.setProperty('display','none','important');}catch(e){}
  var P=window.parent;
  if(P.pgSound)return;
  function moteur(){
    var ctx=null,sons={};
    function get(){
      if(!ctx){var C=window.AudioContext||window.webkitAudioContext;ctx=new C();}
      if(ctx.state==='suspended'){ctx.resume();}
      return ctx;
    }
    function ton(f,t0,d,type,vol,f2){
      var c=get(),o=c.createOscillator(),g=c.createGain(),t=c.currentTime+t0;
      o.type=type||'sine';
      o.frequency.setValueAtTime(f,t);
      if(f2){o.frequency.exponentialRampToValueAtTime(f2,t+d);}
      g.gain.setValueAtTime(0.0001,t);
      g.gain.exponentialRampToValueAtTime(vol||0.12,t+0.02);
      g.gain.exponentialRampToValueAtTime(0.0001,t+d);
      o.connect(g);g.connect(c.destination);
      o.start(t);o.stop(t+d+0.05);
    }
    sons.scan=function(){for(var i=0;i<3;i++){ton(500,i*0.5,0.35,'sine',0.07,1500);}};
    sons.bloquer=function(){for(var i=0;i<3;i++){ton(900,i*0.3,0.14,'sawtooth',0.1);ton(640,i*0.3+0.15,0.14,'sawtooth',0.1);}};
    sons.verifier=function(){ton(520,0,0.2,'triangle',0.12);ton(520,0.28,0.2,'triangle',0.12);};
    sons.autoriser=function(){ton(523,0,0.15,'sine',0.12);ton(659,0.13,0.15,'sine',0.12);ton(784,0.26,0.35,'sine',0.12);};
    window.pgSound={
      play:function(n){try{var c=get();if(c.state!=='running'||!sons[n])return;sons[n]();}catch(e){}},
      unlock:function(){try{get();}catch(e){}}
    };
    ['click','keydown','touchstart'].forEach(function(ev){document.addEventListener(ev,function(){window.pgSound.unlock();},{passive:true});});
  }
  var s=P.document.createElement('script');
  s.textContent='('+moteur.toString()+')();';
  P.document.head.appendChild(s);
})();
</script>
"""
SON_PLAY = "<script>try{var fe=window.frameElement;var c=fe.closest('.element-container,[data-testid=stElementContainer]');if(c)c.style.setProperty('display','none','important');}catch(e){}try{window.parent.pgSound.play('%s');}catch(e){}</script>"

composant_html(SON_INSTALL, height=0)


def jouer(nom):
    """Joue un effet sonore court (scan, bloquer, vérifier, autoriser) si les sons sont activés."""
    if st.session_state.get("son", True):
        nom = {"vérifier": "verifier"}.get(nom, nom)
        composant_html(SON_PLAY % nom, height=0)

RADAR_HTML = """
<div class="radar"><div class="grid"></div><div class="cross"></div><div class="sweep"></div></div>
<div class="radar-text">⚡ ANALYSE EN COURS ⚡</div>
"""

# --------------------------------------------------------------------------- boot séquence (une seule fois par session)
if "demarre" not in st.session_state:
    ecran = st.empty()
    ecran.markdown("""
    <div class="splash">
      <div class="bouclier">🛡️</div>
      <div class="titre glitch" data-text="PHISHGUARD">PHISHGUARD</div>
      <div class="barre"><div></div></div>
      <div class="boot-log">
        <div class="ligne" style="animation-delay:.2s">&gt; initialisation du noyau de détection ...</div>
        <div class="ligne" style="animation-delay:.6s">&gt; chargement des signatures de menaces [OK]</div>
        <div class="ligne" style="animation-delay:1.0s">&gt; calibration des heuristiques [OK]</div>
        <div class="ligne" style="animation-delay:1.4s">&gt; système en ligne [OK]</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2.1)
    ecran.empty()
    st.session_state.demarre = True

# --------------------------------------------------------------------------- Exemples
EXEMPLES_SUSPECTS = [
    "http://secure-paypal-login.verify-account.xyz/signin?id=1",
    "http://192.168.0.1/login/verify/account.php"
]
EXEMPLES_SAINS = [
    "https://www.wikipedia.org/",
    "https://www.esprit.tn/"
]

# --------------------------------------------------------------------------- Modèle
@st.cache_resource
def charger():
    return joblib.load("modeles/modele_url.joblib")

try:
    contenu = charger()
except FileNotFoundError:
    alerte("error", "⚠️ Modèle introuvable. Exécutez d'abord le notebook pour créer « modeles/modele_url.joblib ».")
    st.stop()

modele, colonnes = contenu["modele"], contenu["colonnes"]
SEUIL_VERIF, SEUIL_BLOC = contenu["seuil_verif"], contenu["seuil_bloc"]


def analyser(url):
    ligne = pd.DataFrame([caracteristiques(url)], columns=colonnes)
    proba = float(modele.predict_proba(ligne)[0, 1])
    if proba >= SEUIL_BLOC:
        decision = "bloquer"
    elif proba >= SEUIL_VERIF:
        decision = "vérifier"
    else:
        decision = "autoriser"
    return proba, decision


if "historique" not in st.session_state:
    st.session_state.historique = []
if "adresse" not in st.session_state:
    st.session_state.adresse = ""


def choisir(url):
    st.session_state.adresse = url

# --------------------------------------------------------------------------- Modèle complet
BASE_FICHIER = "modeles/base_sites.csv.gz"


@st.cache_data
def charger_base():
    b = pd.read_csv(BASE_FICHIER)
    b["cle"] = b["URL"].astype(str).str.strip().str.lower().str.rstrip("/")
    return b.drop_duplicates("cle").set_index("cle")


def reglages_complet():
    try:
        with open("modeles/reglages.json") as f:
            r = json.load(f)
        return float(r["seuil_verif"]), float(r["seuil_bloc"])
    except Exception:
        return 0.5, 0.9


def tirer_site(reel):
    b = charger_base()
    choix = b[(b["jeu"] == "test") & (b["réel"] == reel)]
    st.session_state.site_cm = choix.sample(1).iloc[0]["URL"]


import html as _html


def tableau_sombre(df):
    """Tableau HTML sombre (lisible sur toutes les versions de Streamlit)."""
    tete = "".join(f"<th>{_html.escape(str(c))}</th>" for c in df.columns)
    lignes = []
    for _, r in df.iterrows():
        tds = []
        for c in df.columns:
            v = _html.escape(str(r[c]))
            cl = f' class="d-{v}"' if c in ("décision",) and v in ("bloquer", "vérifier", "autoriser") else ""
            tds.append(f"<td{cl}>{v}</td>")
        lignes.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tabsombre"><table><thead><tr>{tete}</tr></thead><tbody>{"".join(lignes)}</tbody></table></div>'


VARIABLES_FR = {
    "LineOfCode": ("Taille du code de la page", "nombre de lignes de code HTML de la page"),
    "URLLength": ("Longueur de l'adresse", "nombre de caractères de l'URL"),
    "NoOfImage": ("Images de la page", "nombre d'images présentes sur la page"),
    "IsHTTPS": ("Connexion sécurisée (HTTPS)", "le site utilise-t-il le cadenas HTTPS ?"),
}


def pourquoi_html(raisons, decision):
    """Transforme « LineOfCode (-) ; URLLength (+) ; … » en cartes lisibles."""
    items = re.findall(r"(\w+)\s*\(([+-])\)", str(raisons))
    if not items:
        return "<div class='signe'>Pas de détail disponible pour ce site.</div>"
    cartes = []
    for nom, signe in items:
        titre, expl = VARIABLES_FR.get(nom, (nom, "variable du modèle"))
        if signe == "+":
            c, ico, sens = "#ff2d55", "▲", "AUGMENTE le risque de phishing"
        else:
            c, ico, sens = "#39ff14", "▼", "BAISSE le risque de phishing"
        cartes.append(f'<div class="ligne" style="--c:{c};"><div class="ico">{ico}</div>'
                      f'<div><div class="nom">{titre}</div><div class="sens">{sens}</div>'
                      f'<div class="expl">{expl}</div></div></div>')
    return '<div class="pq">' + "".join(cartes) + "</div>"


def barre_risque(pct, seuil_v, seuil_b, couleur):
    return f"""
    <div class="risk-zone">
      <div class="risk-meta"><span>RISQUE 0%</span><span>SEUILS : {seuil_v*100:.0f}% / {seuil_b*100:.0f}%</span><span>100%</span></div>
      <div class="risk-bar">
        <div class="risk-fill" style="width:{min(max(pct,1),100):.0f}%;background:{couleur};"></div>
        <div class="risk-mark" style="left:{seuil_v*100:.0f}%"></div>
        <div class="risk-mark" style="left:{seuil_b*100:.0f}%"></div>
      </div>
    </div>
    """

def carte_decision(decision, detail):
    if decision == "bloquer":
        return f"""
        <div class="hud hud-danger">
          <h3 class="glitch" data-text="🚫 PHISHING PROBABLE" style="color:#ff2d55;margin:0 0 8px 0;font-size:1.15rem;">🚫 PHISHING PROBABLE</h3>
          <p style="margin:0;color:#ffb3c2;">NIVEAU DE MENACE : <b style="color:#ff2d55;">CRITIQUE</b> — {detail}</p>
        </div>"""
    if decision == "vérifier":
        return f"""
        <div class="hud hud-warning">
          <h3 style="color:#ffb020;margin:0 0 8px 0;font-size:1.15rem;">⚠️ SIGNAL DOUTEUX</h3>
          <p style="margin:0;color:#ffe1a8;">NIVEAU DE MENACE : <b style="color:#ffb020;">ÉLEVÉ</b> — {detail}</p>
        </div>"""
    return f"""
    <div class="hud hud-safe">
      <h3 style="color:#39ff14;margin:0 0 8px 0;font-size:1.15rem;">✅ MENACE NON DÉTECTÉE</h3>
      <p style="margin:0;color:#c8ffc0;">NIVEAU DE MENACE : <b style="color:#39ff14;">FAIBLE</b> — {detail}</p>
    </div>"""

# --------------------------------------------------------------------------- ACCUEIL (contenu)
ACCUEIL_HERO = """
<div class="hud" style="padding:34px 32px;margin-bottom:18px;background:linear-gradient(120deg, rgba(0,80,120,.30), rgba(6,12,26,.92) 60%);">
<div class="hero-flex"><div class="scene3d"><div class="cube"><div class="f f1">🎣</div><div class="f f2">🛡️</div><div class="f f3">🔒</div><div class="f f4">🛡️</div><div class="f f5">⚡</div><div class="f f6">⚡</div></div></div><div style="flex:1;min-width:280px;">
<span style="display:inline-block;font-family:'Share Tech Mono',monospace;font-size:.7rem;letter-spacing:3px;color:var(--cyan);
border:1px solid var(--line);border-radius:2px;padding:4px 14px;margin-bottom:16px;background:rgba(0,229,255,.06);">// CYBERSÉCURITÉ · OPÉRATION ANTI-HAMEÇONNAGE</span>
<h1 class="glitch" data-text="NE MORDEZ PAS À L'HAMEÇON" style="margin:0 0 12px 0;font-size:2.2rem;font-weight:900;line-height:1.15;">NE MORDEZ PAS À <span style="color:var(--cyan);text-shadow:0 0 18px var(--cyan);">L'HAMEÇON</span></h1>
<p style="color:#a9c6e8;font-size:1.02rem;max-width:660px;margin:0;line-height:1.65;">
Le <b style="color:#fff;">phishing</b> (hameçonnage) consiste à se faire passer pour un site ou une personne de confiance
afin de voler vos mots de passe, vos données bancaires ou votre identité. <b style="color:var(--cyan);">PhishGuard OPS</b> scanne
la structure d'une adresse et estime en temps réel son <b style="color:#fff;">niveau de menace</b>.</p>
</div></div>
</div>
"""

ACCUEIL_CORPS = """
<div class="titre-section">📊 Cartographie des menaces</div>
<div class="grille g3">
<div class="tuile"><div class="nombre">235 795</div><div class="legende">// sites étudiés dans le jeu de données</div></div>
<div class="tuile"><div class="nombre rouge">100 945</div><div class="legende">// sites de phishing identifiés</div></div>
<div class="tuile"><div class="nombre vert">134 850</div><div class="legende">// sites légitimes confirmés</div></div>
</div>
<div class="source">SOURCE : PhiUSIIL Phishing URL Dataset (Prasad &amp; Chandra, UCI ML Repository)</div>

<div class="titre-section">🎣 Protocole d'attaque</div>
<div class="grille g4">
<div class="tuile"><span class="num">1</span><h4>L'APPÂT</h4><p>E-mail, SMS ou pub qui crée l'urgence : « votre compte sera bloqué ».</p></div>
<div class="tuile"><span class="num">2</span><h4>LE FAUX SITE</h4><p>Une page imite une banque, un réseau social ou une administration.</p></div>
<div class="tuile"><span class="num">3</span><h4>LE PIÈGE</h4><p>Vous saisissez identifiant, mot de passe ou code reçu.</p></div>
<div class="tuile"><span class="num">4</span><h4>LE VOL</h4><p>Les pirates utilisent vos données pour vous voler ou usurper votre identité.</p></div>
</div>

<div class="titre-section">📨 Vecteurs d'attaque</div>
<div class="grille g4">
<div class="tuile"><h4>✉️ E-MAIL</h4><p>Le plus répandu : faux message avec lien piégé.</p></div>
<div class="tuile"><h4>💬 SMS (SMISHING)</h4><p>Faux colis, fausse amende, faux code de banque.</p></div>
<div class="tuile"><h4>📞 APPEL (VISHING)</h4><p>Un faux conseiller demande vos informations.</p></div>
<div class="tuile"><h4>🔳 QR CODE (QUISHING)</h4><p>Un QR code mène vers un faux site.</p></div>
</div>
<div class="source">PHISHGUARD ANALYSE LE LIEN — QUELLE QUE SOIT LA FORME DU MESSAGE REÇU</div>

<div class="titre-section">🚩 Signaux d'alerte</div>
<div class="grille g2">
<div class="signe">Adresse très longue, pleine de tirets ou de chiffres</div>
<div class="signe">Mots comme <b>login</b>, <b>secure</b>, <b>verify</b>, <b>account</b> dans l'adresse</div>
<div class="signe">Une adresse IP à la place d'un nom de site</div>
<div class="signe">Page de connexion sans HTTPS (pas de cadenas)</div>
<div class="signe">Message urgent ou menaçant</div>
<div class="signe">Nom de marque mal écrit (paypa1, g00gle)</div>
</div>

<div class="titre-section">✅ Protocole de survie</div>
<div class="grille g2">
<div class="reflexe">Ne cliquez pas : tapez vous-même l'adresse officielle</div>
<div class="reflexe">Ne saisissez aucun mot de passe sur un site douteux</div>
<div class="reflexe">Activez la double authentification</div>
<div class="reflexe">Signalez le message à votre équipe de sécurité</div>
</div>
"""

# --------------------------------------------------------------------------- Navigation
PAGES = ["🏠 ACCUEIL", "🔬 MODÈLE COMPLET", "🔎 ADRESSE SEULE", "📋 PLUSIEURS ADRESSES", "🕘 HISTORIQUE", "ℹ️ À PROPOS"]
if "nav" not in st.session_state:
    st.session_state.nav = PAGES[0]


def aller(page_cible):
    st.session_state.nav = page_cible


with st.sidebar:
    st.markdown('<div class="marque"><div class="logo">🛡️</div>'
                '<div><div class="nom">PHISHGUARD</div><div class="sous">// Mission Control</div></div></div>',
                unsafe_allow_html=True)
    st.radio("Navigation", PAGES, key="nav", label_visibility="collapsed")
    st.toggle("🔊 SONS", value=True, key="son")
page = PAGES.index(st.session_state.nav)

# --------------------------------------------------------------------------- HEADER
ENTETE = """
<div class="terminal-header">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
        <div>
            <div class="glitch" data-text="🛡️ PHISHGUARD // OPS" style="font-size:1.55rem; font-weight:900; margin-bottom:6px; letter-spacing:2px;">🛡️ PHISHGUARD // OPS</div>
            <div style="color:#7fa8c9; font-size:0.82rem; font-family:'Share Tech Mono',monospace; letter-spacing:1px;">
                &gt; scan_de_liens.exe — détection de phishing en temps réel
            </div>
        </div>
        <div><span class="status-badge badge-online">● SYSTÈME EN LIGNE</span></div>
    </div>
</div>
"""

if page != 0:
    st.markdown(ENTETE, unsafe_allow_html=True)
    st.caption("> Le modèle ne visite jamais les adresses. Il analyse uniquement la structure de l'URL.")

# ===========================================================================
# ACCUEIL
# ===========================================================================
if page == 0:
    st.markdown(ACCUEIL_HERO, unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    c1.button("▶ Analyser un site du dataset", on_click=aller, args=(PAGES[1],), type="primary", use_container_width=True)
    c2.button("▶ Analyser une adresse libre", on_click=aller, args=(PAGES[2],), use_container_width=True)
    st.markdown(ACCUEIL_CORPS, unsafe_allow_html=True)

# ===========================================================================
# 0. MODÈLE COMPLET
# ===========================================================================
if page == 1:
    if not os.path.exists(BASE_FICHIER):
        alerte("info", "Fichier « modeles/base_sites.csv.gz » absent. Exécutez le notebook et placez les fichiers dans le dossier « modeles ».")
    else:
        base = charger_base()
        seuil_v, seuil_b = reglages_complet()

        col1, col2 = st.columns(2)
        with col1:
            st.button("🎲 Tirer un phishing (jeu de test)", on_click=tirer_site, args=("phishing",), key="t_ph", use_container_width=True)
        with col2:
            st.button("🎲 Tirer un site légitime (jeu de test)", on_click=tirer_site, args=("légitime",), key="t_lg", use_container_width=True)

        site = st.text_input("Adresse d'un site du dataset", key="site_cm", placeholder="https://www.exemple.com")

        if st.button("⚡ LANCER LE SCAN", type="primary", key="go_cm", use_container_width=True):
            cle = site.strip().lower().rstrip("/")
            if cle == "":
                alerte("warning", "Écrivez une adresse ou tirez un site au hasard.")
            elif cle not in base.index:
                alerte("warning", "Cette adresse n'est **pas dans le dataset**. Utilisez l'onglet « Adresse seule ».")
            else:
                zone = st.empty()
                zone.markdown(RADAR_HTML, unsafe_allow_html=True)
                jouer("scan")
                time.sleep(1.5)
                zone.empty()

                ligne = base.loc[cle]
                risque = float(ligne["risque"])

                if risque >= seuil_b:
                    decision = "bloquer"
                    couleur = "linear-gradient(90deg,#ff2d55,#ff7a45)"
                elif risque >= seuil_v:
                    decision = "vérifier"
                    couleur = "linear-gradient(90deg,#ffb020,#ffd45e)"
                else:
                    decision = "autoriser"
                    couleur = "linear-gradient(90deg,#39ff14,#00e5ff)"

                jouer(decision)
                if decision == "bloquer":
                    st.markdown(carte_decision(decision, "il est fortement recommandé de <b>bloquer</b> ce site."), unsafe_allow_html=True)
                elif decision == "vérifier":
                    st.markdown(carte_decision(decision, "une <b>vérification manuelle</b> est conseillée."), unsafe_allow_html=True)
                else:
                    st.markdown(carte_decision(decision, "le site semble légitime selon le modèle."), unsafe_allow_html=True)

                st.session_state.historique.append({
                    "heure": datetime.now().strftime("%H:%M:%S"),
                    "adresse": site,
                    "risque (%)": round(risque * 100),
                    "décision": decision
                })

                m1, m2, m3 = st.columns(3)
                m1.metric("NIVEAU DE MENACE", f"{risque * 100:.1f} %")
                m2.metric("RÉALITÉ (DATASET)", ligne["réel"])
                m3.metric("JEU DE DONNÉES", ligne["jeu"])

                st.markdown(barre_risque(risque * 100, seuil_v, seuil_b, couleur), unsafe_allow_html=True)

                bon = (risque >= seuil_b) == (ligne["réel"] == "phishing")
                if seuil_v <= risque < seuil_b:
                    alerte("info", "Cas incertain → envoyé en vérification humaine.")
                elif bon:
                    alerte("success", "✔️ Le modèle a trouvé la bonne réponse.")
                else:
                    alerte("error", "❌ Le modèle s'est trompé sur ce site.")

                if ligne["jeu"] == "apprentissage":
                    st.caption("⚠️ Ce site a servi à entraîner le modèle → résultat moins significatif.")

                st.subheader("⌬ Pourquoi ce score ?")
                st.markdown(pourquoi_html(ligne["raisons"], decision), unsafe_allow_html=True)
                st.caption("▲ rouge = cette variable pousse vers « phishing » · ▼ vert = elle pousse vers « légitime ». "
                           "Le modèle complet s'appuie surtout sur 4 variables (surtout la taille du code de la page) : "
                           "c'est normal que les explications se ressemblent d'un site à l'autre.")

# ===========================================================================
# 1. ADRESSE SEULE
# ===========================================================================
if page == 2:
    st.markdown("##### ▸ Exemples rapides")
    col_a, col_b = st.columns(2)
    with col_a:
        st.caption("⚠️ // liens suspects")
        for i, u in enumerate(EXEMPLES_SUSPECTS):
            st.button("🔴 " + u[:42] + "…", key=f"s{i}", on_click=choisir, args=(u,), use_container_width=True)
    with col_b:
        st.caption("✅ // liens sains")
        for i, u in enumerate(EXEMPLES_SAINS):
            st.button("🟢 " + u, key=f"l{i}", on_click=choisir, args=(u,), use_container_width=True)

    st.markdown("---")
    url = st.text_input("Adresse à analyser", key="adresse", placeholder="https://exemple.com/connexion")

    if st.button("⚡ LANCER LE SCAN", type="primary", use_container_width=True):
        if url.strip() == "":
            alerte("warning", "Écrivez une adresse.")
        else:
            zone = st.empty()
            zone.markdown(RADAR_HTML, unsafe_allow_html=True)
            jouer("scan")
            time.sleep(1.5)
            zone.empty()

            proba, decision = analyser(url)
            st.session_state.historique.append({
                "heure": datetime.now().strftime("%H:%M:%S"),
                "adresse": url,
                "risque (%)": round(proba * 100),
                "décision": decision
            })

            jouer(decision)
            if decision == "bloquer":
                couleur = "linear-gradient(90deg,#ff2d55,#ff7a45)"
                st.markdown(carte_decision(decision, "ne cliquez pas et ne saisissez aucune information."), unsafe_allow_html=True)
            elif decision == "vérifier":
                couleur = "linear-gradient(90deg,#ffb020,#ffd45e)"
                st.markdown(carte_decision(decision, "passez par le site officiel en tapant l'adresse vous-même."), unsafe_allow_html=True)
            else:
                couleur = "linear-gradient(90deg,#39ff14,#00e5ff)"
                st.markdown(carte_decision(decision, "restez tout de même vigilant."), unsafe_allow_html=True)

            m1, m2 = st.columns(2)
            m1.metric("NIVEAU DE MENACE", f"{proba * 100:.0f} %")
            m2.metric("DÉCISION", decision.upper())
            st.markdown(barre_risque(proba * 100, SEUIL_VERIF, SEUIL_BLOC, couleur), unsafe_allow_html=True)

            st.subheader("⌬ Signaux détectés")
            remarques = indices(url)
            if remarques:
                for r in remarques:
                    st.markdown(f'<div class="signe" style="margin-bottom:8px;">⚠ {r}</div>', unsafe_allow_html=True)
            else:
                st.write("Aucun signal simple détecté dans l'adresse.")

            with st.expander("▸ Voir les caractéristiques extraites"):
                st.markdown(tableau_sombre(pd.DataFrame(caracteristiques(url), index=["valeur"]).T.reset_index().rename(columns={"index": "variable"})), unsafe_allow_html=True)

            st.subheader("▸ Que faire ?")
            if decision == "bloquer":
                alerte("error", "N'ouvrez pas le lien, ne saisissez aucun mot de passe et signalez le message à votre équipe de sécurité.")
            elif decision == "vérifier":
                alerte("warning", "Ne saisissez rien avant d'avoir vérifié : passez par le site officiel.")
            else:
                alerte("info", "Restez vigilant : ce score ne garantit pas que le site est sûr à 100 %.")

# ===========================================================================
# 2. PLUSIEURS ADRESSES
# ===========================================================================
if page == 3:
    st.write("Collez **une adresse par ligne** ou importez un fichier CSV. Les résultats sont classés du plus risqué au moins risqué.")

    texte = st.text_area("Adresses (une par ligne)", height=140, placeholder="http://...\nhttps://...")
    fichier = st.file_uploader("Ou importer un fichier CSV", type=["csv"])

    adresses = [l.strip() for l in texte.splitlines() if l.strip()]
    if fichier is not None:
        tableau = pd.read_csv(fichier)
        colonne = "URL" if "URL" in tableau.columns else tableau.columns[0]
        adresses += [str(u).strip() for u in tableau[colonne].dropna()]

    if st.button("⚡ LANCER LE SCAN GLOBAL", type="primary", use_container_width=True):
        if not adresses:
            alerte("warning", "Aucune adresse à analyser.")
        else:
            if len(adresses) > 500:
                alerte("info", "Seules les 500 premières adresses sont analysées.")
                adresses = adresses[:500]

            zone = st.empty()
            zone.markdown(RADAR_HTML, unsafe_allow_html=True)
            jouer("scan")
            time.sleep(1.2)
            zone.empty()

            lignes = []
            for u in adresses:
                p, dec = analyser(u)
                lignes.append({"adresse": u, "risque (%)": round(p * 100), "décision": dec})

            resultat = pd.DataFrame(lignes).sort_values("risque (%)", ascending=False).reset_index(drop=True)

            _nb_b = int((resultat["décision"] == "bloquer").sum())
            _nb_v = int((resultat["décision"] == "vérifier").sum())
            jouer("bloquer" if _nb_b else ("vérifier" if _nb_v else "autoriser"))

            a, b, c = st.columns(3)
            a.metric("CIBLES SCANNÉES", len(resultat))
            b.metric("⚠ À BLOQUER", int((resultat["décision"] == "bloquer").sum()))
            c.metric("⚠ À VÉRIFIER", int((resultat["décision"] == "vérifier").sum()))

            st.markdown(tableau_sombre(resultat), unsafe_allow_html=True)

            st.download_button(
                "⬇️ TÉLÉCHARGER LE RAPPORT (CSV)",
                resultat.to_csv(index=False).encode("utf-8"),
                file_name="rapport_phishing.csv",
                mime="text/csv",
                use_container_width=True
            )

# ===========================================================================
# 3. HISTORIQUE
# ===========================================================================
if page == 4:
    if st.session_state.historique:
        histo = pd.DataFrame(st.session_state.historique[::-1])
        st.markdown(tableau_sombre(histo), unsafe_allow_html=True)
        if st.button("🗑️ EFFACER LES LOGS", use_container_width=True):
            st.session_state.historique = []
            st.rerun()
    else:
        alerte("info", "Aucune analyse pour le moment. L'historique est conservé uniquement pendant la session.")

# ===========================================================================
# 4. À PROPOS
# ===========================================================================
if page == 5:
    st.subheader("⌬ Architecture du système")
    st.markdown(f"""
    1. L'adresse est transformée en **13 caractéristiques** (longueur, tirets, HTTPS, mots suspects…).
    2. Une **régression logistique** calcule un **score de risque** entre 0 et 100 %.
    3. Décision en 3 niveaux :
       - **AUTORISER** → moins de {SEUIL_VERIF * 100:.0f} %
       - **VÉRIFIER** → entre {SEUIL_VERIF * 100:.0f} % et {SEUIL_BLOC * 100:.0f} %
       - **BLOQUER** → {SEUIL_BLOC * 100:.0f} % et plus
    """)

    st.subheader("⌬ Données & Licence")
    st.markdown("""
    Jeu de données : **PhiUSIIL Phishing URL Dataset** (Prasad & Chandra, 2023, *Computers & Security*).  
    Disponible sur l'UCI Machine Learning Repository (id 967), licence Creative Commons Attribution 4.0.

    Modifications : nettoyage, transformation logarithmique, normalisation, split train/val/test.  
    **Aucune adresse n'est visitée** par l'application.
    """)

    st.subheader("⌬ Crédits")
    st.markdown("""
    Curseur animé : **Sweezy Cursors** — [sweezy-cursors.com](https://sweezy-cursors.com/) (crédit obligatoire).
    """)

    st.subheader("⌬ Projet")
    st.write("Projet de Machine Learning (méthodologie CRISP-DM) — Classification + Clustering + Score de risque.")

    if os.path.exists("modeles/resultats_test.csv"):
        st.subheader("⌬ Performances du modèle (jeu de test)")
        st.markdown(tableau_sombre(pd.read_csv("modeles/resultats_test.csv", index_col=0).reset_index()), unsafe_allow_html=True)

    st.subheader("⌬ Limites")
    st.markdown("""
    - Le modèle **ne visite jamais** l'adresse → il juge uniquement son écriture.
    - Le dataset public ne couvre pas toutes les attaques récentes.
    - C'est une **aide à la décision** : en cas de doute, ne saisissez aucun mot de passe.
    """)

# --------------------------------------------------------------------------- Footer
st.markdown("""
<div class="footer">
    PHISHGUARD OPS // DÉTECTION DE PHISHING BASÉE SUR L'URL // PROJET MACHINE LEARNING // v2.7-HUD-3D
</div>
""", unsafe_allow_html=True)