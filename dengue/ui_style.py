"""Identidade visual da interface Streamlit, sem conteúdo do paciente."""

STYLE = """<style>
:root { color-scheme: light; }
html { scroll-behavior: smooth; }
body { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }

/* O tema oficial controla widgets; estas regras estilizam regiões com key. */
.st-key-brand-bar { border-bottom: 1px solid #dce8e4; padding: .15rem 0 .65rem; margin-bottom: 1.25rem; }
.brand { display:flex; align-items:center; gap:.72rem; }
.brand-mark { display:grid; place-items:center; width:38px; height:38px; border-radius:12px; background:#0f766e; color:#fff; font-size:21px; font-weight:750; line-height:1; box-shadow:0 8px 20px rgba(15,118,110,.18); }
.brand-name { font-size:1.08rem; font-weight:760; letter-spacing:-.035em; color:#193238; line-height:1.15; }
.brand-sub { color:#647a7b; font-size:.73rem; line-height:1.4; }
.eyebrow { color:#0f766e; text-transform:uppercase; letter-spacing:.15em; font-size:.73rem; font-weight:760; margin:0 0 .75rem; }
.hero-title { color:#193238; font-size:clamp(2.15rem, 5vw, 3.7rem); line-height:1.08; font-weight:790; letter-spacing:-.055em; margin:0 0 1rem; max-width:850px; }
.hero-title em { color:#0f766e; font-style:normal; }
.hero-copy { color:#52686b; font-size:1.08rem; line-height:1.7; max-width:680px; margin:0 0 1.7rem; }
.hero-kicker { display:inline-flex; align-items:center; gap:.5rem; color:#0f766e; background:#e4f3ee; border:1px solid #cbe7dd; border-radius:100px; padding:.42rem .8rem; font-size:.78rem; font-weight:680; margin-bottom:1.25rem; }
.hero-kicker i { display:block; width:7px; height:7px; border-radius:50%; background:#0f766e; }
.intro-panel { background:#fff; border:1px solid #dce8e4; border-radius:22px; padding:1.45rem; box-shadow:0 14px 40px rgba(23,57,55,.045); margin:.35rem 0 1rem; }
.intro-panel h3 { font-size:1rem; margin:0 0 .8rem; color:#193238; }
.intro-list { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; }
.intro-item { border-left:2px solid #b6ded1; padding-left:.8rem; }
.intro-item b { display:block; font-size:.88rem; color:#203c3c; margin-bottom:.25rem; }
.intro-item span { display:block; font-size:.79rem; line-height:1.5; color:#637879; }
.section-heading { margin:0 0 .3rem; color:#193238; font-size:clamp(1.65rem,4vw,2.35rem); font-weight:760; letter-spacing:-.04em; line-height:1.18; }
.section-copy { color:#5b7272; line-height:1.65; font-size:.95rem; margin:0 0 1rem; }
.step-label { color:#0f766e; text-transform:uppercase; letter-spacing:.12em; font-size:.73rem; font-weight:740; margin:0 0 .4rem; }
.section-tag { display:inline-block; background:#e5f3ee; border:1px solid #cbe8dc; color:#0f675f; border-radius:100px; font-size:.76rem; font-weight:650; padding:.3rem .7rem; margin-bottom:1rem; }
.privacy-note { color:#687f7e; font-size:.8rem; line-height:1.5; margin:.8rem 0 0; }
.urgent-inline { background:#fff2eb; border:1px solid #f0d4c4; border-radius:13px; color:#8d392b; font-size:.82rem; line-height:1.5; padding:.75rem .95rem; margin:.4rem 0 1rem; }
.urgent-inline b { font-weight:760; }
.trust-strip { display:flex; flex-wrap:wrap; gap:.65rem; margin:1.1rem 0 1.5rem; }
.trust-strip span { display:inline-flex; gap:.4rem; align-items:center; border:1px solid #dce8e4; background:#fff; border-radius:100px; padding:.37rem .7rem; color:#4c6969; font-size:.77rem; }
.sidebar-note { color:#506c69; font-size:.84rem; line-height:1.62; margin:.6rem 0 1.1rem; }
.sidebar-small { color:#6d8480; font-size:.75rem; line-height:1.55; }
.st-key-main-cta button { min-height:3.1rem; font-weight:720; box-shadow:0 10px 20px rgba(15,118,110,.16); }
.st-key-chat-shell { background:#fff; border:1px solid #dce8e4; border-radius:20px; padding:1.25rem 1.35rem .55rem; box-shadow:0 14px 35px rgba(23,57,55,.035); }
.result-panel { background:#eaf5f0; border:1px solid #cfe7da; border-radius:20px; padding:1.25rem 1.45rem .55rem; margin:.7rem 0 1.1rem; }
.result-panel.urgent { background:#fff3ec; border-color:#efc2ad; }
.result-label { color:#0b7269; font-size:.74rem; font-weight:750; text-transform:uppercase; letter-spacing:.13em; margin:0 0 .45rem; }
.result-title { color:#17463f; font-size:clamp(1.5rem,3vw,2rem); font-weight:760; line-height:1.24; letter-spacing:-.035em; margin:0 0 .65rem; }
.result-copy { color:#466761; line-height:1.65; margin:0 0 .8rem; }
.urgent .result-label, .urgent .result-title { color:#a83e2c; }
.urgent .result-copy { color:#6f4e44; }

@media (max-width: 700px) {
  .intro-list { grid-template-columns:1fr; gap:.8rem; }
  .intro-panel { border-radius:16px; padding:1.1rem; }
  .st-key-chat-shell { padding:.8rem .75rem .35rem; border-radius:16px; }
  .hero-copy { font-size:1rem; }
  .hero-title { font-size:2.15rem; }
}
</style>"""
