from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, DictLoader

app = FastAPI(title="All-in-One Dynamic Site")
TEMPLATES = {
    "base.html": """
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>{{ title }}</title>
      <style>
        body { margin: 0; font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; }
        nav { display: flex; gap: 1.5rem; padding: 1rem 2rem; background: #1e293b; border-bottom: 1px solid #334155; }
        nav a { color: #38bdf8; text-decoration: none; font-weight: 600; }
        nav a:hover { text-decoration: underline; }
        .typing-box { font-size: 1.6rem; font-weight: 700; min-height: 2.4rem; color: #a5f3fc; }
        .cursor { display: inline-block; width: 2px; height: 1.4rem; background: #38bdf8; animation: blink 0.8s infinite; vertical-align: middle; }
        @keyframes blink { 50% { opacity: 0; } }

        /* Har page ka alag alignment */
        .layout-asymmetric { display: grid; grid-template-columns: 1.6fr 1fr; gap: 2rem; padding: 3rem 2rem; text-align: left; }
        .layout-split { display: grid; grid-template-columns: 260px 1fr; gap: 2.5rem; padding: 3rem 2rem; align-items: start; }
        .layout-centered { max-width: 680px; margin: 3rem auto; padding: 0 1.5rem; text-align: center; }
        .card { background: #1e293b; padding: 1.5rem; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); }
        code { background: #0f172a; padding: 0.2rem 0.4rem; border-radius: 4px; color: #38bdf8; }
      </style>
    </head>
    <body>
      <nav>
        <a href="/">Home (Asymmetric)</a>
        <a href="/studio">Studio (Split)</a>
        <a href="/contact">Contact (Centered)</a>
      </nav>

      <main class="{{ layout_class }}">
        {% block content %}{% endblock %}
      </main>

      <script>
        const phrases = {{ phrases | tojson }};
        const target = document.getElementById("typed-output");
        let pIdx = 0, cIdx = 0, deleting = false;

        function typeLoop() {
          if (!target || !phrases.length) return;
          const current = phrases[pIdx];
          target.textContent = current.slice(0, cIdx);

          if (!deleting && cIdx < current.length) {
            cIdx++;
            setTimeout(typeLoop, 55);
          } else if (!deleting && cIdx === current.length) {
            deleting = true;
            setTimeout(typeLoop, 1400);
          } else if (deleting && cIdx > 0) {
            cIdx--;
            setTimeout(typeLoop, 30);
          } else {
            deleting = false;
            pIdx = (pIdx + 1) % phrases.length;
            setTimeout(typeLoop, 300);
          }
        }
        typeLoop();
      </script>
    </body>
    </html>
    """,
    "home.html": """
    {% extends "base.html" %}
    {% block content %}
      <section class="card">
        <p class="typing-box"><span id="typed-output"></span><span class="cursor"></span></p>
        <p>Welcome, <strong>{{ visitor }}</strong>! Page rendered at: {{ timestamp }}</p>
      </section>
      <aside class="card">
        <h2>Asymmetric Sidebar</h2>
        <p>URL ke aakhir mein <code>?visitor=Ali</code> likh kar dynamic greeting check karein.</p>
      </aside>
    {% endblock %}
    """,
    "studio.html": """
    {% extends "base.html" %}
    {% block content %}
      <aside class="card">
        <h2>Left Rail</h2>
        <p>Yeh split layout ka left navigation panel hai.</p>
      </aside>
      <section class="card">
        <p class="typing-box"><span id="typed-output"></span><span class="cursor"></span></p>
        <p>Studio live time: {{ timestamp }}</p>
      </section>
    {% endblock %}
    """,
    "contact.html": """
    {% extends "base.html" %}
    {% block content %}
      <section class="card">
        <p class="typing-box"><span id="typed-output"></span><span class="cursor"></span></p>
        <p>Centered single-column alignment. Generated at: {{ timestamp }}</p>
      </section>
    {% endblock %}
    """,
}

env = Environment(loader=DictLoader(TEMPLATES), autoescape=True)

PAGES = {
    "home": {
        "title": "Home — Asymmetric Grid",
        "layout_class": "layout-asymmetric",
        "phrases": [
            "Ek hi file se chalne wali dynamic website!",
            "Har page ka apna unique layout alignment.",
            "Powered by Python FastAPI."
        ],
    },
    "studio": {
        "title": "Studio — Split Rail",
        "layout_class": "layout-split",
        "phrases": [
            "Left rail aur right content ka split alignment.",
            "Har refresh par live server time update hota hai."
        ],
    },
    "contact": {
        "title": "Contact — Centered Editorial",
        "layout_class": "layout-centered",
        "phrases": [
            "Clean aur centered single-column layout.",
            "Ready to run anywhere."
        ],
    },
}

def render_page(template_name: str, page_key: str, **extra):
    template = env.get_template(template_name)
    html = template.render(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        **PAGES[page_key],
        **extra,
    )
    return HTMLResponse(content=html)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, visitor: str = "Developer"):
    return render_page("home.html", "home", visitor=visitor)

@app.get("/studio", response_class=HTMLResponse)
async def studio(request: Request):
    return render_page("studio.html", "studio")

@app.get("/contact", response_class=HTMLResponse)
async def contact(request: Request):
    return render_page("contact.html", "contact")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
