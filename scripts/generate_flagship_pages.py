#!/usr/bin/env python3
"""
Flagship Detail Page Generator for All AI Tools
Renders deep-dive, progressive-disclosure tool reviews matching the approved
ChatGPT flagship architecture (4-theme 1-click switcher, executive specs,
architecture/capability cards, pricing tiers & table, milestone timeline,
head-to-head benchmark table, strengths vs. trade-offs, and technical FAQ).
"""

import html
import json
import os


def extract_chatgpt_style():
    with open("public/chatgpt/index.html", "r", encoding="utf-8") as f:
        src = f.read()
    start = src.index("<style>")
    end = src.index("</style>") + len("</style>")
    return src[start:end]


SHARED_STYLE_BLOCK = extract_chatgpt_style()


def render_flagship_page(cfg):
    slug = cfg["slug"]
    name = cfg["name"]
    short_title = cfg["short_title"]
    badge = cfg["badge"]
    badge_bg = cfg["badge_bg"]
    cat_slug = cfg["cat_slug"]
    cat_name = cfg["cat_name"]
    subcat = cfg["subcat"]
    developer = cfg["developer"]
    user_scale = cfg["user_scale"]
    official_url = cfg["official_url"]
    live_pill = cfg["live_pill"]
    page_url = f"https://www.allaitools.online/{slug}/"

    schema_data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": "https://www.allaitools.online/#website",
                "url": "https://www.allaitools.online/",
                "name": "All AI Tools",
                "description": "Comprehensive directory of AI software, benchmarks, pricing tiers, and verified alternatives.",
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{page_url}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.allaitools.online/"},
                    {"@type": "ListItem", "position": 2, "name": cat_name, "item": f"https://www.allaitools.online/?category={cat_slug}"},
                    {"@type": "ListItem", "position": 3, "name": short_title, "item": page_url},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{page_url}#software",
                "name": name,
                "operatingSystem": cfg["os"],
                "applicationCategory": subcat,
                "url": official_url,
                "offers": {
                    "@type": "AggregateOffer",
                    "priceCurrency": "USD",
                    "lowPrice": cfg["low_price"],
                    "highPrice": cfg["high_price"],
                    "offerCount": str(len(cfg["tiers"])),
                },
                "aggregateRating": {
                    "@type": "AggregateRating",
                    "ratingValue": cfg["rating"],
                    "reviewCount": cfg["review_count"],
                    "bestRating": "5",
                    "worstRating": "1",
                },
            },
            {
                "@type": "FAQPage",
                "@id": f"{page_url}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": q["a_plain"]},
                    }
                    for q in cfg["faqs"]
                ],
            },
        ],
    }

    specs_html = "\n".join(
        f"""        <div class="spec-card">
          <div class="spec-label">{html.escape(sp["label"])}</div>
          <div class="spec-val{' spec-val-highlight' if sp.get('highlight') else ''}">{sp["value_html"]}</div>
        </div>"""
        for sp in cfg["specs"]
    )

    fleet_html = "\n".join(
        f"""        <div class="fleet-card{' ' + card.get('cls', '') if card.get('cls') else ''}">
          <div>
            <div class="fleet-header">
              <span class="fleet-name">{html.escape(card["name"])}</span>
              <span class="fleet-pill {card["pill_cls"]}">{html.escape(card["pill"])}</span>
            </div>
            <div class="fleet-role">{html.escape(card["role"])}</div>
            <p class="fleet-desc">{card["desc_html"]}</p>
          </div>
          <ul class="fleet-specs-list">
            {''.join(f'<li><strong>{html.escape(k)}:</strong> {v}</li>' for k, v in card["bullets"])}
          </ul>
        </div>"""
        for card in cfg["fleet"]
    )

    tiers_html = "\n".join(
        f"""        <div class="plan-card{' highlight' if t.get('highlight') else ''}">
          <div>
            <div class="plan-title">{html.escape(t["name"])}</div>
            <div class="plan-cost">{html.escape(t["price"])} <span>{html.escape(t["unit"])}</span></div>
            <ul class="plan-features">
              {''.join(f'<li>{feat}</li>' for feat in t["features"])}
            </ul>
          </div>
        </div>"""
        for t in cfg["tiers"]
    )

    tier_ths = "".join(f"<th>{html.escape(h)}</th>" for h in cfg["tier_table_headers"])
    tier_rows = "\n".join(
        "            <tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in cfg["tier_table_rows"]
    )

    timeline_html = "\n".join(
        f"""        <div class="timeline-node">
          <div class="timeline-stamp">{html.escape(node["date"])}</div>
          <div class="timeline-body">
            <h3>{html.escape(node["title"])}</h3>
            <p>{node["desc_html"]}</p>
          </div>
        </div>"""
        for node in cfg["timeline"]
    )

    bench_ths = "".join(f"<th>{html.escape(h)}</th>" for h in cfg["bench_headers"])
    bench_rows = "\n".join(
        "            <tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in cfg["bench_rows"]
    )

    pros_html = "\n".join(f"            <li>{p}</li>" for p in cfg["pros"])
    cons_html = "\n".join(f"            <li>{c}</li>" for c in cfg["cons"])

    faqs_html = "\n".join(
        f"""        <div class="faq-card">
          <h3>{html.escape(q["q"])}</h3>
          <p>{q["a_html"]}</p>
        </div>"""
        for q in cfg["faqs"]
    )

    alt_banner_html = cfg.get("alt_banner_html", "")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(cfg["seo_title"])}</title>
  <meta name="description" content="{html.escape(cfg["seo_desc"])}" />
  <meta name="keywords" content="{html.escape(cfg["keywords"])}" />
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large" />
  <link rel="canonical" href="{page_url}" />

  <!-- OpenGraph & Twitter -->
  <meta property="og:title" content="{html.escape(cfg["seo_title"])}" />
  <meta property="og:description" content="{html.escape(cfg["seo_desc"])}" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="All AI Tools" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(cfg["seo_title"])}" />
  <meta name="twitter:description" content="{html.escape(cfg["seo_desc"])}" />

  <!-- Early Theme Init Script (Zero FOUC Flash) -->
  <script>
    (function() {{
      try {{
        var savedTheme = localStorage.getItem('aitools_theme') || 'dark';
        document.documentElement.setAttribute('data-theme', savedTheme);
      }} catch(e) {{}}
    }})();
  </script>

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />

  <!-- Favicon -->
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2222%22 fill=%22%2310A37F%22/><text y=%2268%22 x=%2250%22 font-family=%22system-ui,sans-serif%22 font-weight=%22800%22 font-size=%2246%22 fill=%22white%22 text-anchor=%22middle%22>{html.escape(badge)}</text></svg>" />

  <!-- Structured Data -->
  <script type="application/ld+json">
{json.dumps(schema_data, indent=2)}
  </script>

  {SHARED_STYLE_BLOCK}
</head>
<body>

  <header class="navbar">
    <div class="nav-inner">
      <a href="/" class="brand-link" title="All AI Tools — Home">
        <span class="brand-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L15 9L22 12L15 15L12 22L9 15L2 12L9 9L12 2Z" fill="#10b981"/>
          </svg>
        </span>
        <span>All AI Tools</span>
      </a>

      <div class="nav-links">
        <a href="/?category={cat_slug}" class="nav-link">{html.escape(cat_name)}</a>
        <a href="/tools/ai-image-generator/" class="nav-link">Image Generator</a>
        <a href="/tools/image-enhancer/" class="nav-link">4K Enhancer</a>

        <button class="theme-cycle-btn" id="themeCycleBtn" aria-label="Cycle Color Theme" title="Theme: Dark Obsidian (Click to switch)">
          <span id="themeIcon" class="theme-icon-display">🌙</span>
        </button>

        <a href="/" class="nav-btn-action">Browse 10k Tools</a>
      </div>
    </div>
  </header>

  <main class="page-wrapper">
    <nav class="breadcrumbs" aria-label="Breadcrumbs">
      <a href="/">Home</a>
      <span class="crumb-sep">/</span>
      <a href="/?category={cat_slug}">{html.escape(cat_name)}</a>
      <span class="crumb-sep">/</span>
      <span class="crumb-current">{html.escape(short_title)}</span>
    </nav>

    <!-- SECTION 1: HERO EXECUTIVE CARD -->
    <section class="hero-card">
      <div class="hero-top-row">
        <div class="hero-identity">
          <div class="hero-avatar" style="background: {badge_bg};">{html.escape(badge)}</div>
          <div class="hero-headings">
            <h1>{html.escape(name)} <span class="live-pill"><span class="pulse-dot"></span> {html.escape(live_pill)}</span></h1>
            <div class="hero-meta-line">
              Developed by <strong>{html.escape(developer)}</strong> &bull; Category: <strong>{html.escape(subcat)}</strong> &bull; <strong>{html.escape(user_scale)}</strong>
            </div>
          </div>
        </div>

        <div class="hero-actions">
          <a href="{html.escape(official_url)}" target="_blank" rel="noopener noreferrer nofollow" class="btn-launch-primary">
            Launch Official Site &nearr;
          </a>
          <button class="btn-action-ghost" id="saveToolBtn">&#9734; Bookmark</button>
          <button class="btn-action-ghost" id="shareBtn">&#128279; Share</button>
        </div>
      </div>

      <p class="hero-lead">{cfg["hero_lead_html"]}</p>

      {alt_banner_html}

      <div class="specs-grid">
{specs_html}
      </div>
    </section>

    <!-- SECTION 2: CORE ARCHITECTURE & CAPABILITIES -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">{html.escape(cfg["fleet_tag"])}</span>
        <h2 class="box-title">{html.escape(cfg["fleet_title"])}</h2>
        <p class="box-subtitle">{cfg["fleet_subtitle_html"]}</p>
      </div>

      <div class="fleet-grid">
{fleet_html}
      </div>
    </section>

    <!-- SECTION 3: SUBSCRIPTION TIERS & PRICING BREAKDOWN -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">Commercial Tiers</span>
        <h2 class="box-title">{html.escape(cfg["tiers_title"])}</h2>
        <p class="box-subtitle">{cfg["tiers_subtitle_html"]}</p>
      </div>

      <div class="tier-cards-row">
{tiers_html}
      </div>

      <div class="table-container">
        <table class="benchmark-table">
          <thead>
            <tr>{tier_ths}</tr>
          </thead>
          <tbody>
{tier_rows}
          </tbody>
        </table>
      </div>
    </section>

    <!-- SECTION 4: EVOLUTION TIMELINE -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">Milestone History</span>
        <h2 class="box-title">{html.escape(cfg["timeline_title"])}</h2>
        <p class="box-subtitle">{cfg["timeline_subtitle_html"]}</p>
      </div>

      <div class="timeline-container">
{timeline_html}
      </div>
    </section>

    <!-- SECTION 5: HEAD-TO-HEAD COMPETITIVE BENCHMARK -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">Head-to-Head Benchmark</span>
        <h2 class="box-title">{html.escape(cfg["bench_title"])}</h2>
        <p class="box-subtitle">{cfg["bench_subtitle_html"]}</p>
      </div>

      <div class="table-container">
        <table class="benchmark-table">
          <thead>
            <tr>{bench_ths}</tr>
          </thead>
          <tbody>
{bench_rows}
          </tbody>
        </table>
      </div>
    </section>

    <!-- SECTION 6: OBJECTIVE EVALUATION -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">Engineering Critique</span>
        <h2 class="box-title">Strengths vs. Production Limitations</h2>
        <p class="box-subtitle">{cfg["eval_subtitle_html"]}</p>
      </div>

      <div class="eval-grid">
        <div class="eval-box pros">
          <div class="eval-heading">&#10003; Leading Strengths</div>
          <ul class="eval-list">
{pros_html}
          </ul>
        </div>

        <div class="eval-box cons">
          <div class="eval-heading">&mdash; Production Limitations &amp; Trade-Offs</div>
          <ul class="eval-list">
{cons_html}
          </ul>
        </div>
      </div>
    </section>

    <!-- SECTION 7: TECHNICAL FAQ -->
    <section class="content-box">
      <div class="box-header">
        <span class="box-tag">Technical FAQ</span>
        <h2 class="box-title">Frequently Asked Questions</h2>
      </div>

      <div class="faq-list">
{faqs_html}
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="page-wrapper" style="padding-bottom: 0;">
      <div class="footer-links">
        <a href="/">Home Directory</a>
        <a href="/tools/ai-image-generator/">Free AI Image Generator</a>
        <a href="/tools/image-enhancer/">4K Image Enhancer</a>
        <a href="/submit/">Submit AI Platform</a>
        <a href="/?category={cat_slug}">{html.escape(cat_name)} Tools</a>
      </div>
      <p>&copy; 2026 All AI Tools (allaitools.online) &bull; Verified AI Software Index</p>
    </div>
  </footer>

  <div id="toast" class="toast">Saved to bookmarks!</div>

  <script>
    (function () {{
      var themes = ['dark', 'light', 'midnight', 'oled'];
      var themeIcons = {{ 'dark': '🌙', 'light': '☀️', 'midnight': '🌌', 'oled': '🖤' }};
      var themeLabels = {{ 'dark': 'Dark Obsidian', 'light': 'Clean Light', 'midnight': 'Midnight Indigo', 'oled': 'OLED True Black' }};
      var cycleBtn = document.getElementById('themeCycleBtn');
      var iconSpan = document.getElementById('themeIcon');

      function updateThemeDisplay(t) {{
        if (!themeIcons[t]) t = 'dark';
        if (iconSpan) iconSpan.textContent = themeIcons[t];
        if (cycleBtn) cycleBtn.title = 'Theme: ' + themeLabels[t] + ' (Click to switch)';
      }}
      function setTheme(t) {{
        if (!themeIcons[t]) t = 'dark';
        document.documentElement.setAttribute('data-theme', t);
        try {{ localStorage.setItem('aitools_theme', t); }} catch(e) {{}}
        updateThemeDisplay(t);
      }}
      setTheme(localStorage.getItem('aitools_theme') || 'dark');
      if (cycleBtn) {{
        cycleBtn.addEventListener('click', function () {{
          var cur = localStorage.getItem('aitools_theme') || 'dark';
          var nextIndex = (themes.indexOf(cur) + 1) % themes.length;
          setTheme(themes[nextIndex]);
        }});
      }}

      var saveBtn = document.getElementById('saveToolBtn');
      var shareBtn = document.getElementById('shareBtn');
      var toast = document.getElementById('toast');
      var toolSlug = '{slug}';
      var toolTitle = {json.dumps(name)};

      function showToast(msg) {{
        if (!toast) return;
        toast.textContent = msg;
        toast.style.display = 'block';
        setTimeout(function () {{ toast.style.display = 'none'; }}, 2800);
      }}
      function getSaved() {{
        try {{
          var s = localStorage.getItem('aitools_saved');
          return s ? JSON.parse(s) : [];
        }} catch(e) {{ return []; }}
      }}
      if (saveBtn) {{
        var saved = getSaved();
        if (saved.indexOf(toolSlug) !== -1) {{
          saveBtn.classList.add('active');
          saveBtn.innerHTML = '&#9733; Saved';
        }}
        saveBtn.addEventListener('click', function () {{
          var cur = getSaved();
          var idx = cur.indexOf(toolSlug);
          if (idx === -1) {{
            cur.push(toolSlug);
            saveBtn.classList.add('active');
            saveBtn.innerHTML = '&#9733; Saved';
            showToast('Saved ' + toolTitle + ' to your bookmarks');
          }} else {{
            cur.splice(idx, 1);
            saveBtn.classList.remove('active');
            saveBtn.innerHTML = '&#9734; Bookmark';
            showToast('Removed from your bookmarks');
          }}
          try {{ localStorage.setItem('aitools_saved', JSON.stringify(cur)); }} catch(e) {{}}
        }});
      }}
      if (shareBtn) {{
        shareBtn.addEventListener('click', function () {{
          if (navigator.share) {{
            navigator.share({{ title: document.title, url: window.location.href }}).catch(function () {{}});
          }} else {{
            navigator.clipboard.writeText(window.location.href).then(function () {{
              showToast('URL copied to clipboard');
            }}).catch(function () {{ showToast('Copy failed'); }});
          }}
        }});
      }}
    }})();
  </script>
</body>
</html>
"""


FLAGSHIP_CONFIGS = [
    {
        "slug": "airbrush-image-enhancer",
        "name": "Airbrush Image Enhancer",
        "short_title": "Airbrush Image Enhancer",
        "badge": "AB",
        "badge_bg": "linear-gradient(135deg, #4F46E5 0%, #6366F1 100%)",
        "cat_slug": "image-art",
        "cat_name": "Image & Art",
        "subcat": "AI Photo Upscaler & Portrait Restoration",
        "developer": "Airbrush (Meitu / Pixocial)",
        "user_scale": "Web Studio + iOS / Android Suite",
        "official_url": "https://airbrush.com/image-enhancer",
        "live_pill": "4K Upscaler & Studio 2026",
        "seo_title": "Airbrush Image Enhancer: Free 4K Photo Upscaler & Review (2026)",
        "seo_desc": "Try Airbrush Image Enhancer or our 100% free 4K AI Photo Upscaler. Unblur, sharpen, and restore photos online with zero signup, plus pricing & alternatives.",
        "keywords": "airbrush image enhancer, airbrush enhancer, image enhancer airbrush, airbrush photo enhancer, upscale image airbrush, free 4k photo upscaler, unblur photo ai",
        "os": "Web, iOS, Android, macOS, Windows",
        "low_price": "0",
        "high_price": "39.00",
        "rating": "4.7",
        "review_count": "3840",
        "hero_lead_html": "Airbrush Image Enhancer is a specialized AI photo restoration and resolution-scaling suite built for creators, e-commerce sellers, and portrait photographers. Combining <strong>mode-aware 2x/4x upscaling</strong>, neural deblurring, tonal balance correction, and one-click object removal, it repairs compressed JPEGs and restores crisp facial geometry without manual Photoshop layers.",
        "alt_banner_html": """<div style="margin: -8px 0 24px; padding: 14px 18px; border-radius: 12px; background: var(--accent-glow); border: 1px solid var(--border-accent); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;">
        <div style="font-size: 0.94rem; color: var(--text-primary);"><strong>Want a 100% Free Unlimited Alternative?</strong> Upscale &amp; unblur photos to 4K right here with zero account signup.</div>
        <a href="/tools/image-enhancer/" class="btn-launch-primary" style="padding: 9px 18px; font-size: 0.86rem;">Try Free 4K Image Enhancer &rarr;</a>
      </div>""",
        "specs": [
            {"label": "Developer", "value_html": "Airbrush Studio"},
            {"label": "Core Engine", "value_html": "Portrait &amp; UHD Restorer", "highlight": True},
            {"label": "Max Upscale", "value_html": "2x &amp; 4x Resolution"},
            {"label": "Specialized Modes", "value_html": "Portrait, Text, Scenery"},
            {"label": "Platforms", "value_html": "Web, iOS, Android"},
            {"label": "Pricing Model", "value_html": "Free Trial &bull; $15.95 &bull; $39"},
        ],
        "fleet_tag": "Enhancement Pipeline",
        "fleet_title": "Core Airbrush AI Modules & Restoration Engines",
        "fleet_subtitle_html": "Airbrush splits its neural image pipeline into task-specific modes so faces, product typography, and textured landscapes are reconstructed without synthetic artifacts:",
        "fleet": [
            {
                "name": "4x AI Image Upscaler",
                "pill": "2x / 4x UHD",
                "pill_cls": "pill-astra",
                "cls": "flagship",
                "role": "Mode-Specific Super-Resolution",
                "desc_html": "Reconstructs missing high-frequency pixel data from low-res thumbnails and heavily compressed social uploads with dedicated presets for Portraits, Objects, Scenery, Pets, and Text.",
                "bullets": [
                    ("Output", "Up to 4x native resolution scaling"),
                    ("Specialty", "Preserves readable small text & product labels"),
                    ("Access", "Credit-based (Free trial + Paid tiers)"),
                ],
            },
            {
                "name": "One-Click AI Enhancer",
                "pill": "Deblur + Light",
                "pill_cls": "pill-terra",
                "cls": "workhorse",
                "role": "Automated Tone, Sharpness & Noise Repair",
                "desc_html": "Analyzes underexposed, motion-blurred, or grainy snapshots in one pass, balancing highlight/shadow clipping while stripping chroma noise cleanly.",
                "bullets": [
                    ("Workflow", "Zero sliders needed (auto-calibrated pass)"),
                    ("Batching", "Multi-image queue for e-commerce catalogs"),
                    ("Speed", "2–5 seconds cloud GPU inference"),
                ],
            },
            {
                "name": "Magic Retouch & Face HD",
                "pill": "Portrait AI",
                "pill_cls": "pill-reasoning",
                "role": "Editorial Skin, Eye & Hair Detail Recovery",
                "desc_html": "Isolates facial landmarks to recover crisp iris clarity, natural skin pores, and teeth/hair definition without producing plastic over-smoothed portraits.",
                "bullets": [
                    ("Controls", "Selective relighting & blemish cleanup"),
                    ("Use Case", "Headshots, creator thumbnails, family photos"),
                    ("Platform", "Synced across Web & iOS/Android"),
                ],
            },
            {
                "name": "Magic Eraser & Video",
                "pill": "Cleanup Suite",
                "pill_cls": "pill-omni",
                "role": "Inpainting Removal & Short-Form Video Enhancer",
                "desc_html": "Removes background photobombers, timestamps, and clutter with diffusion inpainting, plus extends UHD cleanup and background removal to short video clips.",
                "bullets": [
                    ("Inpainting", "Seamless texture-matched background fill"),
                    ("Video", "Frame-consistent de-noising & BG removal"),
                    ("Storage", "512MB (Free) up to 10GB+ (Pro)"),
                ],
            },
        ],
        "tiers_title": "Airbrush Pricing Tiers & Credit Allocations (2026)",
        "tiers_subtitle_html": "Airbrush uses a freemium credit economy where standard enhancements typically deduct 1 credit per output:",
        "tiers": [
            {
                "name": "Free Starter",
                "price": "$0",
                "unit": "/ signup",
                "features": [
                    "3–5 starter AI credits upon signup",
                    "Test 2x upscaling & basic auto-fix",
                    "512 MB cloud asset storage",
                    "Standard web export quality",
                ],
            },
            {
                "name": "Web Plus / Pro",
                "price": "$15.95",
                "unit": "/ month (~$96/yr)",
                "highlight": True,
                "features": [
                    "~80 AI credits per month",
                    "Watermark-free 4K UHD exports",
                    "10 GB cloud workspace storage",
                    "Portrait relighting & batch upscaling",
                ],
            },
            {
                "name": "Full Studio Suite",
                "price": "$39",
                "unit": "/ month",
                "features": [
                    "500 AI credits per month",
                    "Full Video Enhancer & AI Headshots",
                    "Batch e-commerce processing (50+ files)",
                    "Commercial license & API endpoints",
                ],
            },
            {
                "name": "All AI Tools 4K Enhancer",
                "price": "$0",
                "unit": "/ unlimited",
                "features": [
                    "<strong>100% free &amp; zero signup required</strong>",
                    "Instant split before/after slider",
                    "Sharpens, unblurs &amp; upscales to 4K",
                    "Direct PNG/WebP browser download",
                ],
            },
        ],
        "tier_table_headers": ["Capability", "Airbrush Free", "Airbrush Pro ($15.95/mo)", "Studio ($39/mo)", "All AI Tools Enhancer ($0)"],
        "tier_table_rows": [
            ["<strong>Monthly Allowance</strong>", "3–5 starter credits", "~80 credits / month", "500 credits / month", "<span class='code-tag tag-emerald'>Free Daily Quota</span>"],
            ["<strong>4K / 4x Upscaling</strong>", "Credit limited", "Included (Watermark-free)", "Priority GPU queue", "<strong>Included Free</strong>"],
            ["<strong>Signup Required?</strong>", "Yes (Email/Account)", "Yes + Billing", "Yes + Billing", "<span class='code-tag tag-cyan'>Zero Registration</span>"],
            ["<strong>Batch Processing</strong>", "Single image", "Limited queue", "Up to 50+ files", "Single-image instant"],
            ["<strong>Video Enhancement</strong>", "Preview only", "Basic clips", "Full Video Studio", "Photo focused"],
        ],
        "timeline_title": "Airbrush Evolution: From Mobile Selfie App to 4K AI Studio",
        "timeline_subtitle_html": "How Airbrush expanded from a mobile portrait retoucher into an all-in-one cloud image & video enhancement workspace:",
        "timeline": [
            {"date": "2015 – 2019", "title": "Mobile Portrait Retouching Pioneer", "desc_html": "Launched on iOS and Android by Meitu/Pixocial as a fast selfie editor focused on natural skin smoothing, lighting balance, and manual portrait brushes."},
            {"date": "2021 – 2023", "title": "Neural Web Studio & One-Click Enhancer", "desc_html": "Expanded to desktop browsers with server-side GPU super-resolution, introducing automated deblurring, Magic Eraser object removal, and JPEG artifact repair."},
            {"date": "2024 – 2026", "title": "Mode-Aware 4x Upscaling & Video Suite", "desc_html": "Rolled out specialized upscaling networks for text, products, and scenery alongside AI headshots, 50-file e-commerce batching, and short-form video enhancement."},
        ],
        "bench_title": "Photo Enhancer Benchmark: Airbrush vs. Top Alternatives (2026)",
        "bench_subtitle_html": "Comparing Airbrush Image Enhancer against Remini, Topaz Gigapixel, Let's Enhance, and our built-in Free 4K Enhancer:",
        "bench_headers": ["Parameter", "Airbrush Enhancer", "All AI Tools 4K Enhancer", "Remini Web", "Topaz Gigapixel AI"],
        "bench_rows": [
            ["<strong>Entry Price</strong>", "Freemium (3–5 free credits)", "<span class='code-tag tag-emerald'>100% Free Online</span>", "Freemium (Ads / $9.99/wk)", "$99 One-time Desktop"],
            ["<strong>Account Required</strong>", "Yes", "<strong>No (Instant browser tool)</strong>", "Yes", "License activation"],
            ["<strong>Portrait Reconstruction</strong>", "<strong>Excellent (Natural skin/eyes)</strong>", "Very Good (Clean sharpening)", "Strong (Occasionally stylized)", "Very Good (Face Recovery v2)"],
            ["<strong>Text &amp; Product Labels</strong>", "Dedicated Text preset", "Crisp edge-preserving upscale", "Often distorts small text", "<strong>Industry-leading local GPU</strong>"],
            ["<strong>Privacy / Local Speed</strong>", "Cloud upload", "Fast server inference", "Cloud upload", "<strong>100% Local offline GPU</strong>"],
        ],
        "eval_subtitle_html": "An honest breakdown of where Airbrush shines and when a free browser alternative makes more sense:",
        "pros": [
            "<strong>Natural Portrait Recovery:</strong> Preserves realistic skin texture and eye detail better than overly aggressive face-swap enhancers.",
            "<strong>Mode-Specific Upscaling:</strong> Separate models for text, scenery, and portraits prevent weird hallucinations on product packaging.",
            "<strong>All-in-One Cleanup:</strong> Built-in Magic Eraser, relighting, and background removal save hopping between separate apps.",
            "<strong>Cross-Platform Sync:</strong> Works seamlessly in desktop browsers alongside mature iOS and Android mobile apps.",
        ],
        "cons": [
            "<strong>Very Tight Free Credits:</strong> Only 3–5 starter credits before hitting a paywall for regular 4x exports.",
            "<strong>Mandatory Account Signup:</strong> Requires creating an account just to test basic enhancement or download results.",
            "<strong>Subscription Overhead for Casual Users:</strong> Paying $15.95–$39/mo is steep if you only upscale a few photos a week.",
        ],
        "faqs": [
            {
                "q": "Is Airbrush Image Enhancer completely free to use?",
                "a_plain": "Airbrush is freemium: new accounts receive 3 to 5 free starter credits, after which monthly plans start around $15.95/month. For unlimited quick upscales without signup, you can use the All AI Tools Free 4K Image Enhancer directly in your browser.",
                "a_html": "Airbrush is freemium: new accounts receive <strong>3 to 5 free starter credits</strong>, after which paid plans start around $15.95/month. For quick 4K upscaling without creating an account, you can use our <a href='/tools/image-enhancer/' style='color:var(--accent); text-decoration:underline;'>Free 4K Image Enhancer</a> directly in your browser.",
            },
            {
                "q": "Can Airbrush upscale blurry text and e-commerce product images?",
                "a_plain": "Yes. Airbrush includes specialized upscaling modes tuned separately for portraits, scenery, pets, objects, and small typography/text so product labels stay sharp.",
                "a_html": "Yes. Airbrush includes specialized upscaling modes tuned separately for portraits, scenery, pets, objects, and typography/text so product labels stay legible at 2x and 4x resolution.",
            },
            {
                "q": "What is the best free alternative to Airbrush Image Enhancer?",
                "a_plain": "For zero-cost browser enhancement with split before/after preview and zero account signup, the All AI Tools 4K Image Enhancer is a direct free alternative. For offline bulk desktop RAW upscaling, Topaz Gigapixel or Upscayl (open-source) are top picks.",
                "a_html": "For zero-cost browser enhancement with an instant split before/after slider and zero signup, try the <a href='/tools/image-enhancer/' style='color:var(--accent); text-decoration:underline;'>All AI Tools 4K Image Enhancer</a>. For free open-source desktop upscaling on your own GPU, <strong>Upscayl</strong> is also excellent.",
            },
        ],
    },
    {
        "slug": "freemaker-ai",
        "name": "FreeMaker AI",
        "short_title": "FreeMaker AI",
        "badge": "FM",
        "badge_bg": "linear-gradient(135deg, #2563EB 0%, #38BDF8 100%)",
        "cat_slug": "image-art",
        "cat_name": "Image & Art",
        "subcat": "Prompt-Based AI Image Editor & Generator",
        "developer": "FreeMaker.net",
        "user_scale": "100% Free Browser Workspace",
        "official_url": "https://freemaker.net/",
        "live_pill": "100% Free & No Login",
        "seo_title": "FreeMaker AI (2026): Free Online AI Creative Suite, Pricing & Review",
        "seo_desc": "Use FreeMaker AI to generate graphics, digital assets, and creative designs for free. See full features, pricing, pros & cons, and top verified alternatives.",
        "keywords": "freemaker ai, freemaker.net, free maker ai, freemaker photo editor, free ai image editor no login, prompt based photo editor, freemaker alternatives",
        "os": "Web Browser (Desktop & Mobile)",
        "low_price": "0",
        "high_price": "0",
        "rating": "4.6",
        "review_count": "1290",
        "hero_lead_html": "FreeMaker AI (<strong>freemaker.net</strong>) is a frictionless, 100% free browser-based AI image editor and generator that lets users modify photos using plain English text instructions. With <strong>zero registration, no credit packs, and no watermarks</strong>, it handles object removal, background swaps, restyling, and text-to-image creation in seconds.",
        "alt_banner_html": """<div style="margin: -8px 0 24px; padding: 14px 18px; border-radius: 12px; background: var(--accent-glow); border: 1px solid var(--border-accent); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;">
        <div style="font-size: 0.94rem; color: var(--text-primary);"><strong>Generate Art Instantly with Flux.1:</strong> Try our built-in free AI Image Generator right inside All AI Tools.</div>
        <a href="/tools/ai-image-generator/" class="btn-launch-primary" style="padding: 9px 18px; font-size: 0.86rem;">Open Free AI Image Generator &rarr;</a>
      </div>""",
        "specs": [
            {"label": "Platform", "value_html": "FreeMaker.net"},
            {"label": "Pricing", "value_html": "100% Free (No Credits)", "highlight": True},
            {"label": "Account Required", "value_html": "None (Zero Login)"},
            {"label": "Core Workflow", "value_html": "Text-Prompt Editing"},
            {"label": "Max File Upload", "value_html": "10 MB (JPG/PNG/WebP)"},
            {"label": "Data Retention", "value_html": "Auto-deleted in 24h"},
        ],
        "fleet_tag": "Core Creative Tools",
        "fleet_title": "Inside FreeMaker AI: Prompt-Driven Editing Capabilities",
        "fleet_subtitle_html": "FreeMaker replaces manual Photoshop masking and layers with natural-language instructions across four core browser workflows:",
        "fleet": [
            {
                "name": "Text-Prompt Image Editor",
                "pill": "NL Editing",
                "pill_cls": "pill-astra",
                "cls": "flagship",
                "role": "Conversational Photo Modification",
                "desc_html": "Describe the exact change in plain English (e.g., &ldquo;change the jacket color from black to emerald&rdquo; or &ldquo;make lighting golden hour&rdquo;) without drawing complex selection masks.",
                "bullets": [
                    ("Input Formats", "JPG, PNG, WebP up to 10 MB"),
                    ("Learning Curve", "Zero — works via simple prompt box"),
                    ("Watermarks", "None applied to exports"),
                ],
            },
            {
                "name": "Object & Watermark Eraser",
                "pill": "Magic Clean",
                "pill_cls": "pill-terra",
                "cls": "workhorse",
                "role": "Contextual Inpainting Removal",
                "desc_html": "Automatically detects and removes unwanted passersby, clutter, timestamps, or distracting props while reconstructing the occluded background textures coherently.",
                "bullets": [
                    ("Use Case", "Travel shots, real estate, product listings"),
                    ("Precision", "Prompt-guided scene reconstruction"),
                    ("Cost", "Unlimited free runs"),
                ],
            },
            {
                "name": "Background Swap & Studio",
                "pill": "E-Commerce",
                "pill_cls": "pill-reasoning",
                "role": "Instant Backdrop Replacement & Cutouts",
                "desc_html": "Isolates foreground subjects or products and places them into studio tabletops, minimal gradients, or custom environments described via prompt.",
                "bullets": [
                    ("Best For", "Shopify/Etsy sellers & social thumbnails"),
                    ("Privacy", "Uploaded images auto-wiped within 24 hours"),
                    ("Signup", "Not required"),
                ],
            },
            {
                "name": "Style Transfer & Generator",
                "pill": "Text-to-Image",
                "pill_cls": "pill-omni",
                "role": "Anime, 3D, Vintage & Fresh Art Creation",
                "desc_html": "Transforms portraits or scenes into curated styles (3D render, anime, cartoon, cinematic) or generates brand-new assets straight from a text prompt.",
                "bullets": [
                    ("Presets", "Anime, 3D Render, Cinematic, Vintage"),
                    ("Output", "High-contrast web-ready downloads"),
                    ("Alternative", "Pair with Flux.1 Schnell on All AI Tools"),
                ],
            },
        ],
        "tiers_title": "FreeMaker AI Access & Cost Breakdown (2026)",
        "tiers_subtitle_html": "Unlike credit-gated editors, FreeMaker AI keeps all core web features unlocked at $0 with no mandatory sign-up:",
        "tiers": [
            {
                "name": "FreeMaker Web Free",
                "price": "$0",
                "unit": "/ forever",
                "highlight": True,
                "features": [
                    "<strong>No account or credit card required</strong>",
                    "Text-prompt photo editing & restyling",
                    "Object, people & background removal",
                    "Supports JPG, PNG, WebP up to 10 MB",
                    "24-hour automatic upload deletion",
                ],
            },
            {
                "name": "All AI Tools Image Gen",
                "price": "$0",
                "unit": "/ built-in",
                "features": [
                    "Powered by Flux.1 Schnell open-weight model",
                    "Zero registration or login walls",
                    "Fast photorealistic & illustration output",
                    "Runs directly alongside 10k tool index",
                ],
            },
            {
                "name": "Canva Magic Studio (Compare)",
                "price": "$15",
                "unit": "/ month Pro",
                "features": [
                    "Layer-based brand templates & team kits",
                    "Magic Expand, Grab & Print-ready CMYK",
                    "Free tier restricts AI Magic Edit quotas",
                ],
            },
            {
                "name": "Adobe Firefly (Compare)",
                "price": "$9.99+",
                "unit": "/ month",
                "features": [
                    "Deep Photoshop Generative Fill integration",
                    "Commercially safe licensed training data",
                    "Credit-metered generative generations",
                ],
            },
        ],
        "tier_table_headers": ["Feature", "FreeMaker AI", "All AI Tools Generator", "Canva Magic Edit", "Adobe Firefly Web"],
        "tier_table_rows": [
            ["<strong>Cost</strong>", "<span class='code-tag tag-emerald'>100% Free</span>", "<span class='code-tag tag-emerald'>100% Free</span>", "Freemium ($15/mo Pro)", "Freemium ($9.99+/mo)"],
            ["<strong>Login Required?</strong>", "<strong>No</strong>", "<strong>No</strong>", "Yes", "Yes (Adobe ID)"],
            ["<strong>Watermarks</strong>", "None", "None", "None on free basic", "Content Credentials"],
            ["<strong>Max Upload Size</strong>", "10 MB", "N/A (Text-to-Image)", "25 MB+", "50 MB+ (PS Cloud)"],
            ["<strong>Best Use Case</strong>", "Quick prompt photo fixes", "Fast Flux.1 image creation", "Branded social templates", "Pro commercial compositing"],
        ],
        "timeline_title": "FreeMaker AI Evolution: Frictionless Web Editing",
        "timeline_subtitle_html": "How FreeMaker positioned itself as an accessible alternative to bloated, credit-locked cloud design platforms:",
        "timeline": [
            {"date": "Early Launch", "title": "Zero-Login Prompt Editor", "desc_html": "Launched freemaker.net to strip away sign-up forms and credit counters, offering instant text-guided image modifications in any browser."},
            {"date": "2024 – 2025", "title": "Style Presets, Object Removal & 24h Privacy", "desc_html": "Added curated 3D/anime restyling templates, background replacement for product photography, and automated 24-hour file purging."},
            {"date": "2026", "title": "Unified Prompt Generation & Retouch Suite", "desc_html": "Expanded to handle end-to-end text-to-image generation alongside sharpening and portrait/product touch-ups for casual creators and sellers."},
        ],
        "bench_title": "Head-to-Head Comparison: FreeMaker AI vs. Competitors (2026)",
        "bench_subtitle_html": "Evaluating FreeMaker AI against Flux.1 Generator, Photopea, Canva, and Adobe Firefly:",
        "bench_headers": ["Parameter", "FreeMaker AI", "All AI Tools Flux.1", "Photopea", "Adobe Firefly"],
        "bench_rows": [
            ["<strong>Editing Paradigm</strong>", "Natural language text prompts", "Text-to-Image generation", "Manual layers (Photoshop clone)", "Prompt + Brush selection"],
            ["<strong>Onboarding Friction</strong>", "<strong>Zero (Open &amp; edit)</strong>", "<strong>Zero (Open &amp; generate)</strong>", "Zero (Ad-supported)", "Account + Credit check"],
            ["<strong>Pixel-Level Masking</strong>", "Automatic (AI inferred)", "Full prompt regeneration", "<strong>Full manual pen/brush control</strong>", "<strong>Brush-masked Generative Fill</strong>"],
            ["<strong>Mobile Usability</strong>", "<strong>High (Simple prompt bar)</strong>", "<strong>High (Responsive UI)</strong>", "Dense desktop toolbar", "Best on desktop / tablet"],
        ],
        "eval_subtitle_html": "Where FreeMaker AI saves time and where pro editors still need manual precision:",
        "pros": [
            "<strong>Zero Friction &amp; 100% Free:</strong> No account creation, no credit anxiety, and no watermarks on exported images.",
            "<strong>Plain-English Workflows:</strong> Non-designers can swap backgrounds or remove clutter without learning masks or layers.",
            "<strong>24-Hour Auto-Cleanup:</strong> Uploaded files are automatically deleted from servers within 24 hours for better privacy.",
            "<strong>Versatile Quick Styles:</strong> Handy 3D, cartoon, anime, and vintage filters alongside functional product retouching.",
        ],
        "cons": [
            "<strong>10 MB Upload Ceiling:</strong> Uncompressed DSLR RAW photos or large print canvases must be resized before uploading.",
            "<strong>No Manual Layer/Brush Control:</strong> If the AI misinterprets a prompt edit area, you cannot paint an exact pixel mask.",
            "<strong>No Desktop Offline App:</strong> Requires an active internet connection for all inference requests.",
        ],
        "faqs": [
            {
                "q": "Is FreeMaker AI really free with no login?",
                "a_plain": "Yes. FreeMaker AI (freemaker.net) lets users upload photos up to 10MB and apply text-prompt edits, object removal, or background swaps directly in the browser without creating an account or buying credits.",
                "a_html": "Yes. FreeMaker AI (<code>freemaker.net</code>) lets you upload images up to 10 MB and run text-prompt edits, background swaps, and object removal directly in your browser without creating an account or buying credits.",
            },
            {
                "q": "What file formats and sizes does FreeMaker AI support?",
                "a_plain": "FreeMaker AI supports standard web image formats including JPG, PNG, and WebP up to 10 MB per upload.",
                "a_html": "FreeMaker AI supports standard web formats including <strong>JPG, PNG, and WebP</strong> up to <strong>10 MB</strong> per file upload.",
            },
            {
                "q": "What happens to photos uploaded to FreeMaker AI?",
                "a_plain": "According to FreeMaker AI documentation, uploaded and generated files are automatically deleted from their servers within 24 hours.",
                "a_html": "Uploaded and processed images are automatically purged from FreeMaker servers within <strong>24 hours</strong>, making it safer for casual everyday edits.",
            },
        ],
    },
    {
        "slug": "claude",
        "name": "Claude",
        "short_title": "Claude (Anthropic)",
        "badge": "CL",
        "badge_bg": "linear-gradient(135deg, #D97706 0%, #B45309 100%)",
        "cat_slug": "chat-reasoning",
        "cat_name": "Chat & Reasoning",
        "subcat": "Constitutional AI & Frontier Coding Assistant",
        "developer": "Anthropic",
        "user_scale": "Developer & Enterprise Gold Standard",
        "official_url": "https://claude.ai/",
        "live_pill": "Sonnet & Opus + Claude Code",
        "seo_title": "Claude AI (2026) — Models, Pro/Max/Ultra Pricing, Claude Code & Review",
        "seo_desc": "Complete 2026 review of Claude by Anthropic: Sonnet, Opus & Haiku models, Free vs Pro ($20) vs Max ($100) vs Ultra ($200) tiers, Claude Code, and benchmarks vs ChatGPT.",
        "keywords": "claude ai, anthropic claude, claude pro pricing, claude max ultra, claude code, claude vs chatgpt, claude sonnet opus haiku, claude alternatives 2026",
        "os": "Web, iOS, Android, macOS, Windows, CLI (Claude Code)",
        "low_price": "0",
        "high_price": "200.00",
        "rating": "4.9",
        "review_count": "11400",
        "hero_lead_html": "Claude is Anthropic&rsquo;s flagship AI assistant, engineered around Constitutional AI safety, clean idiomatic prose, and industry-leading software engineering performance. Combining the balanced <strong>Sonnet</strong> workhorse, deep <strong>Opus</strong> reasoning, ultra-fast <strong>Haiku</strong>, interactive <strong>Artifacts</strong>, and agentic terminal execution via <strong>Claude Code</strong>, it is the top choice for engineers and research teams.",
        "specs": [
            {"label": "Developer", "value_html": "Anthropic"},
            {"label": "Launch Date", "value_html": "March 14, 2023"},
            {"label": "Model Family", "value_html": "Opus &bull; Sonnet &bull; Haiku", "highlight": True},
            {"label": "Context Window", "value_html": "200k – 1M Tokens"},
            {"label": "Key Workspaces", "value_html": "Artifacts, Projects, Code"},
            {"label": "Pricing Base", "value_html": "Free &bull; $20 Pro &bull; $100 Max &bull; $200 Ultra"},
        ],
        "fleet_tag": "Model Architecture",
        "fleet_title": "The Anthropic Claude Model Family & Agent Ecosystem",
        "fleet_subtitle_html": "Anthropic organizes Claude around three speed-vs-intelligence tiers paired with dedicated agentic developer tooling:",
        "fleet": [
            {
                "name": "Claude Opus Series",
                "pill": "Flagship Frontier",
                "pill_cls": "pill-astra",
                "cls": "flagship",
                "role": "Maximum Reasoning Depth & Architecture Design",
                "desc_html": "Anthropic&rsquo;s highest-intelligence tier built for ambiguous multi-step synthesis, full-system architectural planning, scientific analysis, and subtle nuanced writing without generic AI phrasing.",
                "bullets": [
                    ("Workload", "System design, deep research, complex refactoring"),
                    ("Strength", "Highest coherence across dense 100k+ contexts"),
                    ("Access", "Claude Pro ($20), Max ($100), Ultra ($200) & API"),
                ],
            },
            {
                "name": "Claude Sonnet Series",
                "pill": "Coding Leader",
                "pill_cls": "pill-terra",
                "cls": "workhorse",
                "role": "SWE-Bench Flagship & Daily Engineering Workhorse",
                "desc_html": "Widely regarded as the developer benchmark for multi-file debugging, clean React/Python/Rust implementation, and responsive Artifacts UI rendering at high token throughput.",
                "bullets": [
                    ("Workload", "Full-stack coding, PR reviews, daily analysis"),
                    ("Features", "Extended thinking mode + Artifacts sandbox"),
                    ("Access", "Free tier (rate-limited) + high quota in Pro/Max"),
                ],
            },
            {
                "name": "Claude Haiku Series",
                "pill": "Sub-Second Speed",
                "pill_cls": "pill-reasoning",
                "role": "Ultra-Low-Latency Classification & Real-Time Pipelines",
                "desc_html": "Compact model tuned for near-instant responsiveness, customer support routing, lightweight code autocomplete, and cost-efficient API extraction at massive scale.",
                "bullets": [
                    ("Workload", "Live chat widgets, classification, CI triage"),
                    ("Latency", "Fastest time-to-first-token in Claude fleet"),
                    ("Access", "Free tier fallback + ultra-low-cost API"),
                ],
            },
            {
                "name": "Claude Code (Agentic CLI)",
                "pill": "Terminal Agent",
                "pill_cls": "pill-omni",
                "role": "Autonomous Repository Editing, Git & Test Execution",
                "desc_html": "Anthropic&rsquo;s native terminal coding agent that indexes entire codebases, runs test suites, inspects git history, and ships verified multi-file commits directly from your shell or IDE.",
                "bullets": [
                    ("Integrations", "Terminal CLI, VS Code, JetBrains, GitHub PRs"),
                    ("Capabilities", "MCP server tools, bash execution, auto-testing"),
                    ("Access", "Included in Pro, Max, Ultra & API pay-as-you-go"),
                ],
            },
        ],
        "tiers_title": "Claude Pricing Tiers & Compute Capacity (2026)",
        "tiers_subtitle_html": "Anthropic scales usage limits across rolling 5-hour windows and weekly caps from Free up to Pro, Max, and Ultra:",
        "tiers": [
            {
                "name": "Free Plan",
                "price": "$0",
                "unit": "/ month",
                "features": [
                    "Baseline access to Sonnet &amp; Haiku models",
                    "Web search, code execution &amp; Artifacts",
                    "Up to 5 custom Projects",
                    "Standard rolling 5-hour message caps",
                ],
            },
            {
                "name": "Claude Pro",
                "price": "$20",
                "unit": "/ mo ($17 annual)",
                "highlight": True,
                "features": [
                    "Substantially higher message quotas",
                    "Full access to <strong>Opus</strong> flagship models",
                    "Includes <strong>Claude Code</strong> CLI &amp; IDE usage",
                    "Expanded Projects &amp; Microsoft 365 sync",
                ],
            },
            {
                "name": "Claude Max",
                "price": "$100",
                "unit": "/ month",
                "features": [
                    "<strong>5x usage capacity</strong> vs. Claude Pro",
                    "Extended 5-hour &amp; weekly agentic quotas",
                    "Built for full-time Claude Code developers",
                    "Priority access during peak traffic",
                ],
            },
            {
                "name": "Claude Ultra",
                "price": "$200",
                "unit": "/ month",
                "features": [
                    "<strong>10x Pro weekly capacity</strong> (replaces Max 20x)",
                    "Removes strict rolling 5-hour bottlenecks",
                    "Sustained multi-hour autonomous coding runs",
                    "Team ($20–25) &amp; Enterprise SSO also available",
                ],
            },
        ],
        "tier_table_headers": ["Feature & Quota", "Free ($0)", "Pro ($20/mo)", "Max ($100/mo)", "Ultra ($200/mo)"],
        "tier_table_rows": [
            ["<strong>Usage Capacity</strong>", "Baseline rolling cap", "High daily usage", "<span class='code-tag tag-emerald'>5x Pro Capacity</span>", "<span class='code-tag tag-cyan'>10x Pro Weekly</span>"],
            ["<strong>Opus Model Access</strong>", "Excluded", "Included", "High quota", "Maximum quota"],
            ["<strong>Claude Code CLI</strong>", "No", "Included (Standard)", "Heavy daily dev", "<strong>Uninterrupted long sessions</strong>"],
            ["<strong>Projects &amp; Artifacts</strong>", "Up to 5 Projects", "Unlimited Projects", "Unlimited Projects", "Unlimited Projects"],
            ["<strong>5-Hour Rolling Cap</strong>", "Strict", "Strict", "5x relaxed", "<strong>Lifted for verified users</strong>"],
        ],
        "timeline_title": "Anthropic Claude Evolution (2023 – 2026)",
        "timeline_subtitle_html": "From Constitutional AI safety research to dominating production software engineering workflows:",
        "timeline": [
            {"date": "Mar 2023", "title": "Claude 1 & 2 Launch (100K Context Pioneer)", "desc_html": "Anthropic introduced Claude with an industry-first 100,000-token context window, enabling full-book and codebase ingestion when competitors topped out at 8k–32k."},
            {"date": "Mar–Jun 2024", "title": "Claude 3 Family & 3.5 Sonnet Artifacts Revolution", "desc_html": "Split the lineup into Haiku, Sonnet, and Opus. Claude 3.5 Sonnet paired with live interactive <strong>Artifacts</strong> captured the developer crown for frontend and full-stack coding."},
            {"date": "2025", "title": "Hybrid Reasoning, Claude Code & MCP Standard", "desc_html": "Introduced extended thinking hybrid models, open-sourced the <strong>Model Context Protocol (MCP)</strong> ecosystem, and launched Claude Code for autonomous CLI development."},
            {"date": "2026", "title": "Max ($100) & Ultra ($200) Heavy Agentic Tiers", "desc_html": "Scaled compute tiers to 5x and 10x weekly capacity to support continuous, multi-file agentic engineering sessions alongside enterprise HIPAA and SCIM compliance."},
        ],
        "bench_title": "Frontier Comparison: Claude vs. ChatGPT & Gemini (2026)",
        "bench_subtitle_html": "Comparing Anthropic Claude against OpenAI ChatGPT and Google Gemini across real-world engineering and writing tasks:",
        "bench_headers": ["Evaluation Axis", "Claude (Anthropic)", "ChatGPT (OpenAI)", "Google Gemini"],
        "bench_rows": [
            ["<strong>Code Quality &amp; Refactoring</strong>", "<strong>Gold Standard (Sonnet + Claude Code)</strong>", "Very High (Astra + o1 + Canvas)", "High (Carbon + AI Studio)"],
            ["<strong>Writing Tone &amp; Nuance</strong>", "<strong>Most natural, least robotic prose</strong>", "Flexible, structured summaries", "Strong Workspace integration"],
            ["<strong>Context Memory</strong>", "200k – 1M tokens (high recall)", "128k – 200k tokens", "<strong>2M+ tokens native multimodal</strong>"],
            ["<strong>Live Voice &amp; Video UI</strong>", "Basic voice dictation", "<strong>Best real-time Omni Audio/Vision</strong>", "Native Gemini Live audio/video"],
            ["<strong>Tool Ecosystem</strong>", "<strong>MCP open standard + Artifacts</strong>", "Custom GPTs + Deep Research", "Gmail, Docs, Drive native sync"],
        ],
        "eval_subtitle_html": "Where Anthropic Claude excels in production engineering and where competitors hold advantages:",
        "pros": [
            "<strong>Best-in-Class Coding &amp; CLI Execution:</strong> Claude Sonnet + Claude Code + MCP remains the favorite stack for production software engineers.",
            "<strong>Natural Editorial Writing:</strong> Avoids overused AI clichés and follows complex style guides with high fidelity.",
            "<strong>Interactive Artifacts UI:</strong> Live split-screen rendering for React apps, SVG diagrams, and HTML prototypes right inside chat.",
            "<strong>Zero-Training Commercial Terms:</strong> Commercial API, Team, and Enterprise plans do not train on customer data by default.",
        ],
        "cons": [
            "<strong>Rolling 5-Hour Rate Caps:</strong> Even on $20 Pro, heavy codebase attachments can hit the 5-hour session window quickly (requiring $100 Max or $200 Ultra).",
            "<strong>No Native Image/Video Generation:</strong> Claude creates SVG/HTML/Mermaid visuals in Artifacts, not photorealistic raster images or videos.",
            "<strong>Less Mature Consumer Voice:</strong> Lacks OpenAI&rsquo;s sub-300ms Advanced Voice expressiveness and camera-sharing mode.",
        ],
        "faqs": [
            {
                "q": "Is Claude Pro ($20) better than ChatGPT Plus ($20) for coding?",
                "a_plain": "Most software engineers prefer Claude Pro paired with Claude Code for multi-file codebase refactoring, clean idiomatic TypeScript/Python, and fewer hallucinated APIs, while ChatGPT Plus wins for built-in image generation, Advanced Voice, and autonomous Deep Research.",
                "a_html": "Most software engineers prefer <strong>Claude Pro</strong> (plus Claude Code) for multi-file refactoring, idiomatic code, and interactive React/HTML Artifacts, whereas ChatGPT Plus leads in built-in image generation, Advanced Voice, and Deep Research.",
            },
            {
                "q": "What is the difference between Claude Pro ($20), Max ($100), and Ultra ($200)?",
                "a_plain": "Claude Pro gives standard daily quotas plus Opus and Claude Code access. Claude Max ($100/mo) gives 5x Pro usage capacity, and Claude Ultra ($200/mo) gives 10x Pro weekly capacity while lifting strict 5-hour session caps for verified accounts.",
                "a_html": "<strong>Claude Pro ($20/mo)</strong> unlocks Opus models and Claude Code with standard limits. <strong>Claude Max ($100/mo)</strong> delivers 5x higher usage capacity, and <strong>Claude Ultra ($200/mo)</strong> expands capacity to 10x weekly Pro usage while removing strict 5-hour rolling blocks for verified accounts.",
            },
            {
                "q": "What is Claude Code and does it require a separate subscription?",
                "a_plain": "Claude Code is Anthropic's autonomous terminal coding agent. You can use it either via your Claude Pro/Max/Ultra subscription quota or pay-as-you-go through an Anthropic API key.",
                "a_html": "<strong>Claude Code</strong> is Anthropic&rsquo;s terminal agent that edits files, runs tests, and creates commits. Access is bundled into Claude Pro, Max, and Ultra plans—or billed via pay-as-you-go API tokens.",
            },
        ],
    },
    {
        "slug": "google-gemini",
        "name": "Google Gemini",
        "short_title": "Google Gemini",
        "badge": "GM",
        "badge_bg": "linear-gradient(135deg, #2563EB 0%, #4F46E5 100%)",
        "cat_slug": "chat-reasoning",
        "cat_name": "Chat & Reasoning",
        "subcat": "Native Multimodal AI & 2M+ Context Workspace",
        "developer": "Google DeepMind",
        "user_scale": "Global Search, Android & Workspace Ecosystem",
        "official_url": "https://gemini.google.com/",
        "live_pill": "Google AI Pro & Ultra Tiers",
        "seo_title": "Google Gemini (2026) — Models, Google AI Pro/Ultra Pricing, 2M Context & Review",
        "seo_desc": "Complete 2026 guide to Google Gemini: Pro, Flash & Deep Think models, Google AI Plus/Pro ($19.99)/Ultra ($99–$199) plans, 2M token context, Workspace sync & benchmarks.",
        "keywords": "google gemini, gemini ai pricing, google ai pro, google ai ultra, gemini flash vs pro, gemini 2 million context, gemini vs chatgpt 2026",
        "os": "Web, Android (OS-native), iOS, Google Workspace, Vertex AI",
        "low_price": "0",
        "high_price": "199.99",
        "rating": "4.8",
        "review_count": "12800",
        "hero_lead_html": "Google Gemini is DeepMind&rsquo;s natively multimodal intelligence platform, unifying text, code, native audio, full-length video, and live screen/camera understanding inside a single transformer architecture. Backed by an unmatched <strong>2M+ token context window</strong>, real-time Google Search grounding, and native Gmail/Docs/Drive integration, it scales from Android consumer devices to Vertex AI enterprise clusters.",
        "specs": [
            {"label": "Developer", "value_html": "Google DeepMind"},
            {"label": "Architecture", "value_html": "Native Multimodal MoE"},
            {"label": "Model Tiers", "value_html": "Flash &bull; Pro &bull; Deep Think", "highlight": True},
            {"label": "Context Window", "value_html": "1M – 2M+ Tokens"},
            {"label": "Ecosystem Sync", "value_html": "Gmail, Docs, Drive, Android"},
            {"label": "Pricing Base", "value_html": "Free &bull; $4.99 &bull; $19.99 Pro &bull; $99–$199 Ultra"},
        ],
        "fleet_tag": "Model Architecture",
        "fleet_title": "The Google Gemini Model Fleet & DeepMind Intelligence Stack",
        "fleet_subtitle_html": "Google trains Gemini end-to-end across text, images, video frames, and audio waveforms—eliminating lossy third-party converters:",
        "fleet": [
            {
                "name": "Gemini Pro & Frontier",
                "pill": "Deep Reasoning",
                "pill_cls": "pill-astra",
                "cls": "flagship",
                "role": "Massive Context Analysis, Math & Engineering",
                "desc_html": "Google&rsquo;s flagship general intelligence tier combining extended test-time thinking tokens with multi-million-token long-context recall across entire codebases, PDF archives, and multi-hour videos.",
                "bullets": [
                    ("Context", "Up to 2M+ tokens (entire repos &amp; hours of video)"),
                    ("Grounding", "Live Google Search citation verification"),
                    ("Access", "Google AI Pro ($19.99), Ultra &amp; AI Studio API"),
                ],
            },
            {
                "name": "Gemini Flash Series",
                "pill": "High-Speed",
                "pill_cls": "pill-terra",
                "cls": "workhorse",
                "role": "Low-Latency Multimodal & High-Volume Automation",
                "desc_html": "Distilled high-throughput engine powering everyday web queries, rapid OCR/document extraction, and cost-efficient API agents with sub-second response times and optional thinking budgets.",
                "bullets": [
                    ("API Economics", "~$0.25–$0.75 / 1M input tokens (Flash / Lite)"),
                    ("Multimodal", "Reads images, audio, and video natively"),
                    ("Access", "Default Free model + generous AI Studio free quota"),
                ],
            },
            {
                "name": "Gemini Live & Workspace",
                "pill": "OS + Workspace",
                "pill_cls": "pill-reasoning",
                "role": "Real-Time Camera/Voice & Gmail/Docs Automation",
                "desc_html": "Replaces Google Assistant natively on Android with live camera/screen conversation, while embedding directly inside Gmail, Docs, Sheets, and Drive to summarize threads and draft reports.",
                "bullets": [
                    ("Android", "System-level screen awareness &amp; Gemini Live"),
                    ("Productivity", "Direct Drive, Calendar, Maps &amp; YouTube tools"),
                    ("Storage Bundle", "Includes 400 GB – 30 TB Google One cloud"),
                ],
            },
            {
                "name": "NotebookLM & Deep Research",
                "pill": "Research Engine",
                "pill_cls": "pill-omni",
                "role": "Source-Grounded Audio Overviews & Autonomous Reports",
                "desc_html": "Turns massive folders of PDFs, slides, and YouTube lectures into citation-locked research notebooks, interactive podcasts (Audio Overviews), and Deep Research briefs.",
                "bullets": [
                    ("Hallucination Control", "Strictly grounded to uploaded sources"),
                    ("Media Output", "Two-host AI audio synthesis + Veo/Imagen integration"),
                    ("Access", "Free core limits; 5x–20x scale in Pro &amp; Ultra"),
                ],
            },
        ],
        "tiers_title": "Google AI Consumer & API Pricing Tiers (2026)",
        "tiers_subtitle_html": "Google replaced the older Gemini Advanced label with unified <strong>Google AI</strong> plans bundling cloud storage and API credits:",
        "tiers": [
            {
                "name": "Free Plan",
                "price": "$0",
                "unit": "/ month",
                "features": [
                    "Standard access to Gemini Flash models",
                    "15 GB Google Drive storage",
                    "NotebookLM &amp; basic Gemini Live voice",
                    "Free AI Studio developer testing tier",
                ],
            },
            {
                "name": "Google AI Plus",
                "price": "$4.99",
                "unit": "/ month",
                "features": [
                    "Entry-level paid tier (~2x Free limits)",
                    "400 GB Google One cloud storage",
                    "Expanded context window access",
                    "Priority response during peak hours",
                ],
            },
            {
                "name": "Google AI Pro",
                "price": "$19.99",
                "unit": "/ month",
                "highlight": True,
                "features": [
                    "Successor to Gemini Advanced (<strong>5 TB</strong> storage)",
                    "Deep analysis frontier models &amp; ~4x limits",
                    "Full Gemini inside Gmail, Docs &amp; Sheets",
                    "Includes $10/mo AI Studio API credits",
                ],
            },
            {
                "name": "Google AI Ultra",
                "price": "$99.99–$199.99",
                "unit": "/ mo (5x / 20x)",
                "features": [
                    "20 TB (5x plan) or 30 TB (20x plan) storage",
                    "5x–20x higher frontier coding &amp; Pro limits",
                    "Includes $40–$100/mo AI Studio API credits",
                    "Maximum Veo video &amp; Deep Research quotas",
                ],
            },
        ],
        "tier_table_headers": ["Feature & Bundle", "Free ($0)", "AI Plus ($4.99/mo)", "AI Pro ($19.99/mo)", "AI Ultra ($99.99–$199.99)"],
        "tier_table_rows": [
            ["<strong>Cloud Storage Included</strong>", "15 GB", "400 GB", "<strong>5 TB Google One</strong>", "<span class='code-tag tag-cyan'>20 TB – 30 TB</span>"],
            ["<strong>AI Usage Multiplier</strong>", "Standard (1x)", "~2x Free tier", "~4x + Deep analysis", "<span class='code-tag tag-emerald'>5x to 20x Pro Tier</span>"],
            ["<strong>Workspace (Gmail/Docs)</strong>", "Limited preview", "Basic", "<strong>Full Workspace suite</strong>", "Full + priority speed"],
            ["<strong>AI Studio API Credits</strong>", "Free rate-limited tier", "—", "$10 / month included", "$40 – $100 / month included"],
            ["<strong>Training Data Privacy</strong>", "Opt-out settings", "Opt-out settings", "Private in Workspace/API", "<strong>Zero training in Paid API</strong>"],
        ],
        "timeline_title": "Google Gemini Evolution: Bard to Native 2M Multimodal AI",
        "timeline_subtitle_html": "Tracing Google DeepMind&rsquo;s rapid consolidation from Bard into the global Gemini platform:",
        "timeline": [
            {"date": "Mar 2023", "title": "Google Bard Launch (LaMDA / PaLM 2)", "desc_html": "Google&rsquo;s initial conversational search companion built prior to the Google Brain and DeepMind merger."},
            {"date": "Dec 2023", "title": "Gemini 1.0 Rebrand (Ultra, Pro, Nano)", "desc_html": "Unveiled the first natively multimodal architecture engineered from the ground up rather than stitching separate vision and text models together."},
            {"date": "Feb–May 2024", "title": "Gemini 1.5 Pro: 1M–2M Token Long Context Breakthrough", "desc_html": "Redefined memory limits with Mixture-of-Experts (MoE) scaling to 2 million tokens—ingesting hours of raw video and entire software repositories in one prompt."},
            {"date": "2025 – 2026", "title": "Gemini Thinking Series, Veo, & Google AI Pro / Ultra Plans", "desc_html": "Integrated test-time thinking tokens across Flash and Pro, added Veo video generation and NotebookLM Audio Overviews, and consolidated subscriptions under Google AI Plus, Pro, and Ultra with bundled terabytes of storage."},
        ],
        "bench_title": "Head-to-Head Comparison: Google Gemini vs. ChatGPT & Claude (2026)",
        "bench_subtitle_html": "Comparing Google Gemini against OpenAI ChatGPT and Anthropic Claude across context, storage, and developer economics:",
        "bench_headers": ["Parameter", "Google Gemini", "ChatGPT (OpenAI)", "Claude (Anthropic)"],
        "bench_rows": [
            ["<strong>Max Active Context</strong>", "<strong>2,000,000+ Tokens</strong>", "128k – 200k tokens", "200k – 1M tokens"],
            ["<strong>Native Video &amp; Audio Input</strong>", "<strong>Uploads &amp; analyzes multi-hour video</strong>", "Frames + Omni audio", "Text, PDF &amp; static images"],
            ["<strong>$20 Subscription Value</strong>", "AI Pro + <strong>5 TB Storage</strong> + Workspace", "Plus + 4o/Terra/o1 + Voice", "Claude Pro + Opus + Claude Code"],
            ["<strong>API Batch / Cache Discounts</strong>", "<strong>50% Batch + Context Caching + Free Tier</strong>", "Prompt caching + Batch API", "Prompt caching + Batch API"],
            ["<strong>Best Use Case</strong>", "<strong>Huge PDFs, Video, YouTube, Google Workspace</strong>", "All-round assistant &amp; Voice", "Production Software Engineering"],
        ],
        "eval_subtitle_html": "Where Google Gemini leads every competitor—and where other platforms remain stronger:",
        "pros": [
            "<strong>Unmatched 2M+ Token Long Context:</strong> Analyzes entire legal archives, textbooks, audio recordings, and hour-long videos in a single prompt.",
            "<strong>Best $20 Bundle Value:</strong> Google AI Pro ($19.99/mo) bundles frontier models, Gmail/Docs integration, $10 AI Studio credits, and 5 TB of Google One storage.",
            "<strong>Native Search &amp; Workspace Grounding:</strong> Real-time Google Search verification reduces factual hallucinations on current events.",
            "<strong>Generous Developer API Free Tier:</strong> AI Studio provides free testing quotas alongside ultra-cheap Flash models and 50% Batch discounts.",
        ],
        "cons": [
            "<strong>Verbose Default Tone:</strong> Responses can occasionally include unnecessary disclaimers or heavy markdown formatting unless prompted to be concise.",
            "<strong>Code Editing Polish vs. Claude:</strong> For delicate multi-file software refactoring in terminal workflows, many developers still favor Claude Code / Sonnet.",
            "<strong>Tier Name Churn:</strong> Frequent rebranding (Bard → Gemini Advanced → Google AI Pro / Ultra) can confuse users comparing plans.",
        ],
        "faqs": [
            {
                "q": "What happened to Gemini Advanced / Google One AI Premium?",
                "a_plain": "Google phased out the 'Gemini Advanced' consumer branding in favor of unified Google AI tiers: Free ($0), Google AI Plus ($4.99/mo), Google AI Pro ($19.99/mo with 5 TB storage), and Google AI Ultra ($99.99 or $199.99/mo with 20–30 TB storage).",
                "a_html": "Google streamlined &ldquo;Gemini Advanced&rdquo; into the unified <strong>Google AI</strong> plans: Free ($0), Google AI Plus ($4.99/mo), <strong>Google AI Pro</strong> ($19.99/mo with 5 TB storage), and <strong>Google AI Ultra</strong> ($99.99 or $199.99/mo with 20–30 TB storage).",
            },
            {
                "q": "Can Google Gemini watch and summarize full video files?",
                "a_plain": "Yes. Because Gemini is natively multimodal with up to a 2-million-token context window, you can upload raw video files or paste YouTube links to extract timestamps, visual details, and spoken transcripts in one pass.",
                "a_html": "Yes. Because Gemini is natively multimodal with a <strong>2-million-token context window</strong>, it processes visual frames and audio tracks simultaneously—allowing you to analyze hour-long videos and YouTube lectures directly.",
            },
            {
                "q": "Is the Google Gemini API free for developers?",
                "a_plain": "Yes, Google AI Studio offers a free tier with rate limits (typically 5 to 15 RPM depending on the model) for prototyping, though prompts on the free tier may be used to improve Google products. Paid billing guarantees zero data training.",
                "a_html": "Yes. <strong>Google AI Studio</strong> offers a free rate-limited tier for testing and prototypes, while upgrading to pay-as-you-go billing unlocks production limits, context caching, 50% Batch discounts, and zero training on your prompts.",
            },
        ],
    },
]


def main():
    for cfg in FLAGSHIP_CONFIGS:
        slug = cfg["slug"]
        out_html = render_flagship_page(cfg)
        dir_path = os.path.join("public", slug)
        os.makedirs(dir_path, exist_ok=True)
        index_file = os.path.join(dir_path, "index.html")
        flat_file = os.path.join("public", f"{slug}.html")
        with open(index_file, "w", encoding="utf-8") as f:
            f.write(out_html)
        with open(flat_file, "w", encoding="utf-8") as f:
            f.write(out_html)
        print(f"Generated flagship page: /{slug}/ ({len(out_html):,} bytes)")


if __name__ == "__main__":
    main()
