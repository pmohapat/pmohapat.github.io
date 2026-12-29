import os
import glob
import markdown
from datetime import datetime
from xml.sax.saxutils import escape

# --- CONFIGURATION ---
SITE_URL = "https://pmohapat.github.io"
BLOG_TITLE = "Thoughts"
AUTHOR_BIO = "Essays on random things"
ANALYTICS_SCRIPT = '''<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "89f48b7ac8254970855839887740932d"}'></script><!-- End Cloudflare Web Analytics -->'''

# ---------------------

os.makedirs("_site/essays", exist_ok=True)

# Copy style.css to _site
with open("style.css", "r", encoding="utf-8") as f:
    css_content = f.read()
with open("_site/style.css", "w", encoding="utf-8") as f:
    f.write(css_content)

posts = []

for filepath in glob.glob("posts/*.md"):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # Parse simple metadata headers
    title = lines[0].replace("Title:", "").strip()
    date_str = lines[1].replace("Date:", "").strip()
    body_md = "\n".join(lines[3:])

    slug = os.path.splitext(os.path.basename(filepath))[0]
    html_body = markdown.markdown(body_md, extensions=["fenced_code", "footnotes"])
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    formatted_date = date_obj.strftime("%B %Y")

    # Generate individual essay HTML
    essay_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)} - {escape(BLOG_TITLE)}</title>
  <link rel="stylesheet" href="../style.css">
  <link rel="alternate" type="application/rss+xml" title="{escape(BLOG_TITLE)}" href="../rss.xml">
  <link rel="alternate" type="application/rss+xml" title="{escape(BLOG_TITLE)}" href="../rss.xml">
  {ANALYTICS_SCRIPT}
</head>
<body>
  <p><a href="../index.html">&larr; {escape(BLOG_TITLE)}</a></p>
  <h1>{escape(title)}</h1>
  <p class="date">{formatted_date}</p>
  {html_body}
</body>
</html>"""

    with open(f"_site/essays/{slug}.html", "w", encoding="utf-8") as f:
        f.write(essay_html)

    posts.append({
        "title": title,
        "date_str": date_str,
        "formatted_date": formatted_date,
        "date_obj": date_obj,
        "slug": slug,
        "html_body": html_body
    })

# Sort newest first
posts.sort(key=lambda x: x["date_obj"], reverse=True)

# Generate sample index.html
list_items = "\n    ".join(
    f'<li><a href="essays/{p["slug"]}.html">{escape(p["title"])}</a> <span class="date">({p["formatted_date"]})</span></li>'
    for p in posts
)

index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(BLOG_TITLE)}</title>
  <link rel="stylesheet" href="style.css">
  <link rel="alternate" type="application/rss+xml" title="{escape(BLOG_TITLE)}" href="rss.xml">
  <link rel="alternate" type="application/rss+xml" title="{escape(BLOG_TITLE)}" href="../rss.xml">
  {ANALYTICS_SCRIPT}
</head>
<body>
  <h1>{escape(BLOG_TITLE)}</h1>
  <p>{escape(AUTHOR_BIO)}</p>
  <h2>Essays</h2>
  <ul>
    {list_items}
  </ul>
  <p><a href="rss.xml">RSS</a></p>
</body>
</html>"""

with open("_site/index.html", "w", encoding="utf-8") as f:
    f.write(index_html)

# Generate rss.xml
rss_items = ""
for p in posts:
    pub_date = p["date_obj"].strftime("%a, %d %b %Y 00:00:00 +0000")
    link = f"{SITE_URL}/essays/{p['slug']}.html"
    rss_items += f"""
    <item>
      <title>{escape(p["title"])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <pubDate>{pub_date}</pubDate>
      <description><![CDATA[{p["html_body"]}]]></description>
    </item>"""

rss_xml = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0" xmlns:atom="http://w3.org">
<channel>
  <title>{escape(BLOG_TITLE)}</title>
  <link>{SITE_URL}</link>
  <description>{escape(AUTHOR_BIO)}</description>
  <atom:link href="{SITE_URL}/rss.xml" rel="self" type="application/rss+xml" />
  {rss_items}
</channel>
</rss>"""

with open("_site/rss.xml", "w", encoding="utf-8") as f:
    f.write(rss_xml)

