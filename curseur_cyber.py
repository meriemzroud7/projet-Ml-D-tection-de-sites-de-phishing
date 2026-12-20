"""
curseur_cyber.py : curseur animé « Anonymous Hacker Alert » pour PhishGuard (Streamlit).
Curseur : Sweezy Cursors (https://sweezy-cursors.com/) - credit obligatoire, voir page « À propos ».

Utilisation dans app_phishguard_3d.py (apres st.set_page_config) :
    from curseur_cyber import activer_curseur
    activer_curseur()
"""
from streamlit.components.v1 import html as composant_html

_JS = r'''
(function(){
  if (window.__pgCur) return; window.__pgCur = true;
  if (matchMedia('(hover: none)').matches) return;
  var st = document.createElement('style');
  st.textContent = `
   html, body, .stApp, .stApp * { cursor: none !important; }
   #pg-cur{position:fixed;left:0;top:0;width:48px;height:48px;pointer-events:none;z-index:2147483647;will-change:transform;}
   #pg-cur img{position:absolute;inset:0;width:48px;height:48px;transition:opacity .12s, transform .15s;}
   #pg-cur .a{filter:drop-shadow(0 0 6px rgba(255,176,32,.9));animation:pgwob 1.1s ease-in-out infinite;transform-origin:10% 10%;}
   #pg-cur .h{opacity:0;filter:drop-shadow(0 0 8px rgba(0,229,255,.95));transform-origin:50% 5%;}
   #pg-cur.hot .a{opacity:0;} #pg-cur.hot .h{opacity:1;animation:pgfloat .8s ease-in-out infinite;}
   #pg-cur.down img{transform:scale(.8);}
   @keyframes pgwob{0%,100%{transform:rotate(-7deg);filter:drop-shadow(0 0 4px rgba(255,176,32,.7));}
                    50%{transform:rotate(7deg);filter:drop-shadow(0 0 12px rgba(255,45,85,.95));}}
   @keyframes pgfloat{0%,100%{transform:translateY(0);}50%{transform:translateY(-3px);}}
   .pg-ping{position:fixed;width:10px;height:10px;margin:-5px 0 0 -5px;border:2px solid #00e5ff;border-radius:50%;
     pointer-events:none;z-index:2147483646;animation:pgping .5s ease-out forwards;}
   @keyframes pgping{to{transform:scale(5);opacity:0;}}
   .pg-dot{position:fixed;width:5px;height:5px;margin:-2px 0 0 -2px;border-radius:50%;background:#00e5ff;
     box-shadow:0 0 8px #00e5ff;pointer-events:none;z-index:2147483645;animation:pgdot .45s linear forwards;}
   @keyframes pgdot{to{transform:scale(.2);opacity:0;}}
  `;
  document.head.appendChild(st);
  var c = document.createElement('div'); c.id = 'pg-cur';
  c.innerHTML = '<img class="a" src="data:image/png;base64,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"><img class="h" src="data:image/png;base64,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">';
  document.body.appendChild(c);
  var x = innerWidth/2, y = innerHeight/2, tx = x, ty = y, hot = false, last = 0;
  var SEL = 'button,a,input,textarea,select,summary,label,[role="radio"],[role="tab"],[role="button"],[data-baseweb="select"]';
  document.addEventListener('mousemove', function(e){
    tx = e.clientX; ty = e.clientY;
    var h = !!(e.target.closest && e.target.closest(SEL));
    if (h !== hot){ hot = h; c.classList.toggle('hot', h); }
    var n = Date.now();
    if (n - last > 45){ last = n; var d = document.createElement('div'); d.className='pg-dot';
      d.style.left = tx+'px'; d.style.top = ty+'px'; document.body.appendChild(d); setTimeout(function(){d.remove();},450); }
  }, true);
  document.addEventListener('mousedown', function(e){
    c.classList.add('down');
    var p = document.createElement('div'); p.className='pg-ping'; p.style.left=e.clientX+'px'; p.style.top=e.clientY+'px';
    document.body.appendChild(p); setTimeout(function(){p.remove();},520);
  }, true);
  document.addEventListener('mouseup', function(){ c.classList.remove('down'); }, true);
  document.addEventListener('mouseleave', function(){ c.style.display='none'; });
  document.addEventListener('mouseenter', function(){ c.style.display='block'; });
  (function loop(){
    x += (tx - x) * 0.45; y += (ty - y) * 0.45;
    var ox = hot ? 24 : 4, oy = hot ? 2 : 4;   /* point chaud : coin du panneau / haut de la capuche */
    c.style.transform = 'translate(' + (x - ox) + 'px,' + (y - oy) + 'px)';
    requestAnimationFrame(loop);
  })();
})();
'''


def activer_curseur():
    """Injecte le curseur dans la page Streamlit (une seule fois, meme apres un rerun)."""
    composant_html(
        "<script>(function(){"
        "try{var f=window.frameElement;"
        "if(f&&f.parentElement){var p=f.parentElement;"
        "p.style.cssText='position:absolute;width:0;height:0;overflow:hidden;margin:0;padding:0;';}"
        "var P=window.parent;if(P.__pgCurLoaded)return;P.__pgCurLoaded=true;"
        "var s=P.document.createElement('script');"
        "s.textContent=" + repr(_JS) + ";"
        "P.document.head.appendChild(s);"
        "}catch(e){console.log('curseur: '+e);}"
        "})();</script>",
        height=0,
    )