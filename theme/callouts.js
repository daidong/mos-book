/*
 * Theme-side DOM enhancements for the printed-textbook reading style.
 *
 * 1. Classify mdBook blockquotes by their leading bold label so the
 *    stylesheet can render each as a distinct LaTeX-style environment:
 *      > **Note:** …             -> .callout-note
 *      > **Warning:** …          -> .callout-warning
 *      > **Key insight:** …      -> .callout-insight
 *      > **Tip:** …              -> .callout-tip
 *      > **Learning objectives** -> .callout-objectives
 *
 * 2. Split the chapter H1 ("Chapter N: Title — Subtitle") into structured
 *    spans so the CSS can render a small-caps eyebrow above a serif
 *    display title with an optional italic subtitle, like a printed book.
 *
 * 3. Wrap the leading "Figure N.X:" of italic figure captions in a
 *    small-caps label span for the same scholarly-press treatment.
 *
 * 4. Split the "N.M" prefix of each entry in the sidebar's "on this
 *    page" list into its own span so it can hang in a number column.
 *    (toc.js builds that list on DOMContentLoaded; this file is loaded
 *    after toc.js, so our listener runs after it.)
 *
 * Runs once at DOMContentLoaded. No dependencies.
 */
(function () {
    // The <strong> that opens a paragraph, ignoring leading whitespace.
    function leadingStrong(p) {
        for (var n = p.firstChild; n; n = n.nextSibling) {
            if (n.nodeType === 3 && !n.textContent.trim()) continue;
            return (n.nodeType === 1 && n.tagName === "STRONG") ? n : null;
        }
        return null;
    }

    // Drop the trailing colon of a label that is set on its own line.
    function stripColon(strong) {
        var last = strong.lastChild;
        if (last && last.nodeType === 3) {
            last.textContent = last.textContent.replace(/\s*:\s*$/, "");
        }
    }

    var LAB_META = { "estimated time": 1, "prerequisites": 1, "tools used": 1 };

    function classifyCallouts() {
        var quotes = document.querySelectorAll(".content blockquote");
        for (var i = 0; i < quotes.length; i++) {
            var bq = quotes[i];
            var firstP = bq.querySelector(":scope > p");
            if (!firstP) continue;
            var firstStrong = leadingStrong(firstP);
            if (!firstStrong) continue;
            var label = (firstStrong.textContent || "").trim().toLowerCase();
            label = label.replace(/[:.]\s*$/, "").trim();

            var cls = null;
            if (label === "note" || label === "vm note") cls = "callout-note";
            else if (label === "warning" || label === "caution" || label === "important") cls = "callout-warning";
            else if (
                label === "key insight" || label === "insight"
                || label === "key idea" || label === "takeaway"
            ) cls = "callout-insight";
            else if (label === "tip" || label === "pro tip") cls = "callout-tip";
            else if (label === "deep dive") cls = "callout-aside";
            else if (
                label === "learning objectives" || label === "learning goals"
            ) cls = "callout-objectives";

            if (cls) {
                // Known environment: label on its own line, no colon.
                bq.classList.add("callout", cls);
                firstStrong.classList.add("callout-label");
                stripColon(firstStrong);
            } else if (LAB_META[label]) {
                // Lab front matter (Estimated time / Prerequisites / Tools
                // used): a two-column facts panel.
                bq.classList.add("callout", "callout-labmeta");
                var ps = bq.querySelectorAll(":scope > p");
                for (var j = 0; j < ps.length; j++) {
                    var s = leadingStrong(ps[j]);
                    if (!s) continue;
                    s.classList.add("meta-label");
                    stripColon(s);
                }
            } else {
                // Any other bold run-in ("**Election restriction.** …",
                // "**Scheduling latency** is …"): a neutral aside panel;
                // the bold stays inline because it is part of the sentence.
                bq.classList.add("callout", "callout-aside", "callout-runin");
            }
        }
    }

    /*  Chapter opener.
     *
     *  STYLE_GUIDE.md mandates exactly one H1 per chapter, of the form
     *      "Chapter N: Title — Subtitle"
     *  or sometimes
     *      "Chapter N: Title"
     *
     *  We rebuild that H1 as:
     *      <span class="chapter-eyebrow">Chapter N</span>
     *      <span class="chapter-title">Title</span>
     *      <span class="chapter-subtitle">Subtitle</span>     (if present)
     *  and add a `.has-chapter-eyebrow` class so the CSS can reset
     *  default H1 spacing for this case.
     */
    function styleChapterOpeners() {
        // Every H1, not just the first: print.html holds the whole book.
        var h1s = document.querySelectorAll(".content main h1");
        for (var i = 0; i < h1s.length; i++) styleChapterOpener(h1s[i]);
    }

    function styleChapterOpener(h1) {
        // Skip if mdBook has already injected anchor children we'd lose.
        // We preserve any <a class="header"> wrapper by writing inside it.
        var target = h1.querySelector("a.header") || h1;
        var raw = target.textContent || "";
        // Match "Chapter N:" / "Appendix X:" / "Part II:" / "Lab:" / "Lab 12:".
        var m = raw.match(/^\s*(Chapter\s+[A-Za-z0-9]+|Appendix\s+[A-Za-z]+|Part\s+[IVXLC0-9]+|Lab(?:\s+[0-9A-Z]+)?)\s*[:\.\u2014\-]\s*(.+?)\s*$/);
        if (!m) return;

        var eyebrow = m[1].trim();
        var rest    = m[2].trim();

        // Split off an em-dash subtitle if present.
        var title = rest, subtitle = "";
        var dashIdx = rest.indexOf(" \u2014 ");
        if (dashIdx === -1) dashIdx = rest.indexOf(" - ");
        if (dashIdx > 0) {
            title    = rest.slice(0, dashIdx).trim();
            subtitle = rest.slice(dashIdx + 3).trim();
        }

        // Preserve the anchor-link icon (mdBook's <a class="header">).
        var anchor = h1.querySelector("a.header") ? h1.querySelector("a.header").cloneNode(false) : null;

        h1.classList.add("has-chapter-eyebrow");
        h1.innerHTML = "";

        var eyeEl = document.createElement("span");
        eyeEl.className = "chapter-eyebrow";
        eyeEl.textContent = eyebrow;
        h1.appendChild(eyeEl);

        var titleEl = document.createElement("span");
        titleEl.className = "chapter-title";
        titleEl.textContent = title;
        h1.appendChild(titleEl);

        if (subtitle) {
            var subEl = document.createElement("span");
            subEl.className = "chapter-subtitle";
            subEl.textContent = subtitle;
            h1.appendChild(subEl);
        }

        if (anchor) {
            // Re-apply the anchor link as a trailing decoration so
            // permalinks still work without disturbing the layout.
            anchor.className = "header chapter-anchor";
            anchor.textContent = "";
            h1.appendChild(anchor);
        }
    }

    /*  Figure captions.
     *
     *  STYLE_GUIDE.md convention is:
     *      ![alt](file.png)
     *      *Figure N.X: Caption text...*
     *
     *  mdBook renders the second line as <p><em>Figure N.X: …</em></p>.
     *  We wrap the "Figure N.X" prefix in a span so the CSS can render
     *  it in small caps oxblood, like a printed-book caption label.
     */
    /*  Both layouts are handled:
     *    - caption on the line right after the image (same <p>), which is
     *      what every figure in this book uses:
     *          <p><img …>\n<em>Figure N.X: …</em></p>
     *    - caption as its own paragraph after an image-only paragraph.
     *  Either way the pair becomes
     *      <figure class="mos-figure"><img …>
     *        <figcaption class="figure-caption">
     *          <span class="figure-caption-label">Figure N.X</span>
     *          <span class="figure-caption-body">…</span>
     *  Inline markup inside the caption (code, links) is preserved.
     */
    var CAPTION_RE = /^\s*(Figure|Table|Listing|Equation)\s+([0-9]+(?:\.[0-9]+)?[a-z]?)\s*[:\.]\s*/;

    function significantChildren(node) {
        var out = [];
        for (var n = node.firstChild; n; n = n.nextSibling) {
            if (n.nodeType === 3 && !n.textContent.trim()) continue;
            out.push(n);
        }
        return out;
    }

    function buildFigure(imgP, img, em) {
        var first = em.firstChild;
        if (!first || first.nodeType !== 3) return false;
        var m = first.textContent.match(CAPTION_RE);
        if (!m) return false;
        first.textContent = first.textContent.slice(m[0].length);

        var fig = document.createElement("figure");
        fig.className = "mos-figure";
        var cap = document.createElement("figcaption");
        cap.className = "figure-caption";
        var label = document.createElement("span");
        label.className = "figure-caption-label";
        label.textContent = m[1] + " " + m[2];
        var body = document.createElement("span");
        body.className = "figure-caption-body";
        while (em.firstChild) body.appendChild(em.firstChild);
        cap.appendChild(label);
        cap.appendChild(document.createTextNode(" "));
        cap.appendChild(body);

        var emP = em.parentNode;
        imgP.parentNode.insertBefore(fig, imgP);
        fig.appendChild(img);
        fig.appendChild(cap);
        imgP.remove();
        if (emP !== imgP && emP.parentNode) emP.remove();
        return true;
    }

    function styleFigureCaptions() {
        var imgs = document.querySelectorAll(".content main p > img");
        for (var i = 0; i < imgs.length; i++) {
            var img = imgs[i];
            var p = img.parentNode;
            var kids = significantChildren(p);
            if (kids.length === 2 && kids[0] === img && kids[1].tagName === "EM") {
                buildFigure(p, img, kids[1]);
            } else if (kids.length === 1) {
                var next = p.nextElementSibling;
                if (!next || next.tagName !== "P") continue;
                var nk = significantChildren(next);
                if (nk.length === 1 && nk[0].tagName === "EM") buildFigure(p, img, nk[0]);
            }
        }
    }

    function styleOnThisPage() {
        var links = document.querySelectorAll("#mdbook-sidebar .on-this-page a.header-in-summary");
        for (var i = 0; i < links.length; i++) {
            var a = links[i];
            var first = a.firstChild;
            if (!first || first.nodeType !== 3) continue;
            var m = first.textContent.match(/^(\s*[0-9A-Z]+\.[0-9]+(?:\.[0-9]+)*)\s+/);
            if (!m) continue;
            first.textContent = first.textContent.slice(m[0].length);
            // Title (which may contain <code>) goes in one span so the
            // CSS grid sees exactly two cells: number, title.
            var title = document.createElement("span");
            title.className = "toc-sec-title";
            while (a.firstChild) title.appendChild(a.firstChild);
            var num = document.createElement("span");
            num.className = "toc-sec-num";
            num.textContent = m[1].trim();
            a.appendChild(num);
            a.appendChild(title);
        }
    }

    function run() {
        classifyCallouts();
        styleChapterOpeners();
        styleFigureCaptions();
        styleOnThisPage();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", run);
    } else {
        run();
    }
})();
