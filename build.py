import os
import glob
import textwrap
import markdown
from datetime import datetime
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw, ImageFont

# --- CONFIGURATION ---
SITE_URL = "https://pmohapat.github.io"
BLOG_TITLE = "Essays"
AUTHOR_NAME = "Pradosh Mohapatra"
AUTHOR_BIO = "Essays on building things"
ANALYTICS_SCRIPT = '''<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "89f48b7ac8254970855839887740932d"}'></script><!-- End Cloudflare Web Analytics -->'''
# ---------------------

os.makedirs("_site/essays", exist_ok=True)
os.makedirs("_site/og", exist_ok=True)

# Copy style.css to _site
with open("style.css", "r", encoding="utf-8") as f:
    css_content = f.read()
with open("_site/style.css", "w", encoding="utf-8") as f:
    f.write(css_content)


def generate_og_image(title_text, subtitle_text, output_path):
    """Generates a minimalist 1200x627 OG preview card."""
    width, height = 1200, 627
    img = Image.new("RGB", (width, height), color="#ffffff")
    draw = ImageDraw.Draw(img)

    # Load clean sans-serif font available on Ubuntu runners (fallback to default)
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    sub_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]

    title_font = ImageFont.load_default()
    sub_font = ImageFont.load_default()

    for fp in font_paths:
        if os.path.exists(fp):
            title_font = ImageFont.truetype(fp, 54)
            break
    for sp in sub_paths:
        if os.path.exists(sp):
            sub_font = ImageFont.truetype(sp, 30)
            break

    # Wrap long essay titles cleanly
    wrapped_lines = textwrap.wrap(title_text, width=34)
    line_height = 68
    total_text_height = len(wrapped_lines) * line_height
    start_y = (height - total_text_height) // 2 - 20

    for idx, line in enumerate(wrapped_lines):
        draw.text((100, start_y + idx * line_height), line, fill="#111111", font=title_font)

    # Draw subtle author/date subtitle below title
    draw.text((100, start_y + total_text_height + 25), subtitle_text, fill="#555555", font=sub_font)
    img.save(output_path, "PNG")


# Generate homepage OG image
generate_og_image(BLOG_TITLE, AUTHOR_BIO, "_site/og/home.png")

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

    # Generate essay-specific OG image
    og_filename = f"{slug}.png"
    generate_og_image(title, f"{AUTHOR_NAME} · {formatted_date}", f"_site/og/{og_filename}")

    # Generate individual essay HTML
    essay_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)} - {escape(BLOG_TITLE)}</title>
  <meta name="author" content="{escape(AUTHOR_NAME)}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(AUTHOR_BIO)}">
  <meta property="og:url" content="{SITE_URL}/essays/{slug}.html">
  <meta property="og:image" content="{SITE_URL}/og/{og_filename}">
  <meta property="article:author" content="{escape(AUTHOR_NAME)}">
  <meta property="article:published_time" content="{date_str}T00:00:00Z">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "{escape(title)}",
    "author": {{
      "@type": "Person",
      "name": "{escape(AUTHOR_NAME)}",
      "url": "{SITE_URL}/"
    }},
    "datePublished": "{date_str}T00:00:00Z",
    "image": "{SITE_URL}/og/{og_filename}"
  }}
  </script>
  <link rel="stylesheet" href="../style.css">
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

# Generate index.html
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
  <meta property="og:type" content="website">
  <meta property="og:title" content="{escape(BLOG_TITLE)}">
  <meta property="og:description" content="{escape(AUTHOR_BIO)}">
  <meta property="og:url" content="{SITE_URL}/">
  <meta property="og:image" content="{SITE_URL}/og/home.png">
  <meta name="author" content="{escape(AUTHOR_NAME)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="style.css">
  <link rel="alternate" type="application/rss+xml" title="{escape(BLOG_TITLE)}" href="rss.xml">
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
