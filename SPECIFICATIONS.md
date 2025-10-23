Overview

Goal: A desktop app where users load (a) an SVG that already has data-links, or (b) an SVG + a JSON “links map”. They choose the output variants (Static/D3/Vue), pick interactivity options, hit Create, and the app writes the requested HTML files (offline-friendly).

Primary stack (recommended): Python + PySide6 (Qt) + Jinja2 + lxml → tiny, easy to ship on macOS/Linux, great for XML/SVG munging, and trivial file I/O.

Packaging: PyInstaller (one binary per OS).
(Alternative: Tauri for a slimmer binary; see end.)

UX / Screens

Source

Radio: “SVG with data-links already” / “SVG + JSON connections”

File pickers: SVG file (required), JSON file (conditional)

(Optional) Checkbox: “Also embed a small thumbnail preview” (opens a modal preview)

Target methods

Checkboxes: Static, D3, Vue 3

Output dir + base filename (e.g., my_figure → my_figure-static.html, my_figure-d3.html, my_figure-vue.html)

Interactivity options

Highlight style:

radio: “Outline only”

radio: “Outline + brightness”

Click behavior:

checkbox: “Persist highlight on click (toggle)”

checkbox: “Zoom to selection on click”

Zoom/pan:

checkbox: “Enable wheel/drag zoom & pan”

Accessibility:

checkbox: “Make sources focusable (tabindex=0) and add ARIA labels”

Validation & Summary

Table of sources and targets detected/mapped; warn on missing IDs.

Preview CSS/JS options that will be applied.

Create

Button: Create files (logs any missing targets and lists generated files)

Data formats
A) Using data-links already in the SVG

App simply reads the SVG and uses it unchanged (except optional cleanup like stripping the XML declaration for Vue if needed).

Validation pass: report unknown data-links targets.

B) Using an SVG without links + a JSON connection map

JSON schema (simple, user-friendly):

{
  "links": [
    { "source": "ellipse102-6", "targets": ["ellipse102", "path515-4-4"] },
    { "source": "#panelB rect.bar", "targets": ["A_cell1"] }
  ],
  "match": "auto"  // "id" | "selector" | "auto"
}


source can be an element id (e.g., ellipse102-6) or a CSS selector (e.g., #panelB rect.bar).

targets are element IDs (comma list in output).

match: "auto" → if the string is a valid CSS selector and matches nodes, use it; otherwise treat as an id.

(Power users could extend with inkscape:label matching later.)

Processing pipeline

Load SVG (with lxml):

Keep namespaces intact.

Optional: remove XML declaration and metadata only for the Vue template (the template itself can handle it too).

If JSON provided:

For each link:

Select sources (via CSS or id).

Validate that each target id exists; if not, record a warning.

Write data-links="id1,id2,…" on each source (append if already present).

Optionally add tabindex="0", role="button", aria-label="Highlights linked elements: …" when the Accessibility toggle is checked.

Generate HTML for each chosen method using a Jinja2 template:

Inline the SVG markup in the HTML (not <img>), so the DOM is accessible.

Inject CSS and JS according to chosen interactivity toggles.

Offline-friendly:

Static: Pure vanilla JS, no external deps.

D3: Try to keep no CDN by bundling a tiny local d3-like shim (only select, selectAll, classed, on, attr) or ship d3.min.js locally with MIT license.

Vue 3: Include local vue.global.prod.js (MIT) or fallback to vanilla if user unticks “Bundle Vue”.

Write files:

my_figure-static.html, my_figure-d3.html, my_figure-vue.html

A generation report (txt/json) listing: counts, missing targets, chosen toggles.

Interactivity options → how they map to CSS/JS
CSS snippets

Outline only:

.hl { stroke: currentColor; stroke-width: 3; fill-opacity: 1; vector-effect: non-scaling-stroke; }


Outline + brightness:

.hl { stroke: currentColor; stroke-width: 3; filter: brightness(1.35); vector-effect: non-scaling-stroke; }


Dim others when active (optional enhancement):

.dim-all .dim-candidate { opacity: 0.35; transition: opacity 120ms; }
.dim-all .hl { opacity: 1; }

JS behavior flags (per template)
const PERSIST_ON_CLICK = /* bool */;
const ZOOM_ON_CLICK = /* bool */;
const DIM_OTHERS = /* bool */;
const ZOOM_WHEEL_DRAG = /* bool */;

Zoom behaviors

Static/Vue: Use svg-pan-zoom (MIT) shipped locally or a ~50-line mini zoom utility that manipulates viewBox and adds wheel/drag handlers.

D3 variant: use d3-zoom (if bundling d3) or the same mini zoom utility to keep the page offline.

Zoom to selection on click: compute getBBox() for the source and linked targets, union their bounds, pad by ~10px, and animate a viewBox tween.

Templates (skeletons)
1) Static (vanilla)

No frameworks; just attach listeners to [data-links].

Always works offline.

<!doctype html>
<html>
<meta charset="utf-8">
<title>{{ title }} — Static</title>
<style>
  svg { width:min(1200px,95vw); height:auto; border:1px solid #ddd; display:block; margin:16px auto; }
  {{ css_highlight }}
</style>
<body>
  {{ inline_svg | safe }}
  <script>
    const PERSIST_ON_CLICK = {{ persist | tojson }};
    const ZOOM_ON_CLICK = {{ zoom_click | tojson }};
    const ZOOM_WHEEL_DRAG = {{ zoom_wheel | tojson }};
    const DIM_OTHERS = {{ dim_others | tojson }};

    const svg = document.querySelector('svg');
    function clearHighlights() {
      svg.querySelectorAll('.hl').forEach(n => n.classList.remove('hl'));
      if (DIM_OTHERS) svg.classList.remove('dim-all');
    }
    function highlightLinks(el) {
      clearHighlights();
      el.classList.add('hl');
      (el.getAttribute('data-links')||'').split(',').map(s=>s.trim()).filter(Boolean).forEach(id=>{
        const t = svg.querySelector('#'+CSS.escape(id));
        if (t) t.classList.add('hl');
      });
      if (DIM_OTHERS) svg.classList.add('dim-all');
      if (ZOOM_ON_CLICK) zoomTo([el, ...svg.querySelectorAll('.hl')]);
    }
    svg.querySelectorAll('[data-links]').forEach(el=>{
      {% if a11y %} if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex','0'); el.setAttribute('role','button'); {% endif %}
      el.addEventListener('mouseenter', ()=>!PERSIST_ON_CLICK && highlightLinks(el));
      el.addEventListener('focus', ()=>!PERSIST_ON_CLICK && highlightLinks(el));
      el.addEventListener('mouseleave', ()=>!PERSIST_ON_CLICK && clearHighlights());
      el.addEventListener('blur', ()=>!PERSIST_ON_CLICK && clearHighlights());
      el.addEventListener('click', ()=>{
        if (PERSIST_ON_CLICK) {
          if (el.classList.contains('hl')) clearHighlights();
          else highlightLinks(el);
        } else {
          highlightLinks(el);
        }
      });
    });

    // Optional zoom utils injected here if any zoom option is true
    {% if zoom_wheel or zoom_click %} {{ zoom_utils_js | safe }} {% endif %}
  </script>
</body>
</html>

2) D3

Bundle local d3.min.js (or include the tiny shim you saw earlier).

Same behavior, but use d3.select / selectAll for selections; d3-zoom if shipping real d3.

3) Vue 3

Include local vue.global.prod.js and mount an app; wiring still done using plain DOM in mounted() (keeps logic identical to Static).

Fallback: if Vue fails to load, auto-run the Static wiring.

Core modules (Python)
app/
  gui.py                  # PySide6 windows, widgets, validation panel, Create button
  generator/
    svg_io.py             # load/save; strip XML header if needed; namespace helpers
    link_builder.py       # apply JSON mappings -> write data-links; a11y attrs
    validate.py           # collect missing targets, report duplicates
    templates/
      static.html.j2
      d3.html.j2
      vue.html.j2
    assets/
      d3.min.js           # optional; MIT
      vue.global.prod.js  # MIT
      svg-pan-zoom.min.js # optional; MIT
    render.py             # Jinja2 render; inject CSS/JS toggles, inline SVG
  packaging/
    pyinstaller.spec

Key functions (pseudo)
def load_svg(path) -> lxml.etree._ElementTree: ...

def apply_links(svg_tree, json_map, match_mode):
    for entry in json_map['links']:
        sources = resolve_sources(svg_tree, entry['source'], match_mode)
        for s in sources:
            ids = [t for t in entry['targets'] if element_by_id(svg_tree, t)]
            warn_missing = set(entry['targets']) - set(ids)
            append_data_links_attr(s, ids)
            if opts.a11y: set_a11y_attrs(s, ids)

def render_variant(name, svg_markup, options, out_path):
    ctx = {
      'title': Path(out_path).stem,
      'inline_svg': svg_markup,  # already string
      'persist': options.persist_on_click,
      'zoom_click': options.zoom_on_click,
      'zoom_wheel': options.zoom_wheel_drag,
      'dim_others': options.dim_others,
      'a11y': options.a11y,
      'css_highlight': css_for(options.highlight_style),
      'zoom_utils_js': zoom_utils_if_enabled(options),
    }
    html = jinja_env.get_template(f'{name}.html.j2').render(ctx)
    out_path.write_text(html, encoding='utf-8')

Validation & reporting

Missing targets: list per source (don’t block generation).

Unreferenced data-links: sources with empty/invalid targets.

Duplicate IDs: flag (SVGs should have unique ids).

App shows a summary panel and writes my_figure-report.json:

{ "sources": 12, "links": 27, "missingTargets": ["foo","bar"], "variants": ["static","d3"], "options": {...} }

Packaging & distribution

macOS & Linux

pyinstaller -F -w app/gui.py

-F single binary; -w hides console on macOS.

Include assets/*.js and template directory via PyInstaller datas.

Test on both platforms; notarization optional on macOS.

CLI (optional)

python -m app.cli --svg in.svg --json links.json --out outdir --variants static,d3 --persist --zoom-click.

Edge cases & safeguards

External image links (<image href="file://…">): leave untouched; note in report if not found.

Non-scaling strokes: set vector-effect: non-scaling-stroke in .hl.

Transforms: getBBox() respects transforms for zoom-to-selection in modern browsers; if nested svgs exist, compute union across targets.

Large files: keep DOM work minimal; avoid re-serializing entire SVG multiple times.

Alternative stack (if you prefer smaller binaries)

Tauri (Rust + WebView) UI, plus a tiny Rust or Node backend:

Same pipeline & templates, but logic in Rust (use roxmltree/xmltree) or Node (xmldom/cheerio).

Output identical HTML files.

Binaries often <10 MB.

What you’ll get

A one-click desktop app that:

Loads SVG (± JSON),

Validates link targets,

Lets you pick Static/D3/Vue + interactivity features,

Spits out clean, offline HTML files ready to open or publish.

