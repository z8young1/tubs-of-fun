"""Package the preview as a self-contained artifact: landing page + a copy of the live thank-you page.

The artifact host blocks outside images and outside fetches, so every photo is saved into artifact/img
as WebP, and the quiz finishes on artifact/thank-you.html instead of the live thank-you page
(so test runs never fire the live page's conversion tracking). The webhook is blocked as well.
"""
import pathlib, re, subprocess

here = pathlib.Path(__file__).parent
root = here.parent
art = root / "artifact"
(art / "img").mkdir(parents=True, exist_ok=True)

PROXY = "https://images.leadconnectorhq.com/image/f_webp/q_80/r_{w}/u_{src}"
MEDIA = "https://assets.cdn.filesafe.space/Q8i1yKqsccON1uqGARTN/media/"
HOLIDAY = "https://files.leadconnectorhq.com/file/6b104460862bba97e4c65025/ed40dbad-636f-4a45-9de4-88a30e4eb474.png"

def fetch(src, name, w):
    dest = art / "img" / name
    if not dest.exists():
        subprocess.run(["curl", "-sfL", "-o", str(dest), PROXY.format(w=w, src=src)], check=True)
    return "img/" + name

def stem(f):
    return f.rsplit(".", 1)[0] + ".webp"

# ---------- landing page ----------
page = (root / "preview.html").read_text()

def swap_media(m):
    name = m.group(2)
    return fetch(MEDIA + name, stem(name), 2000 if name.startswith("6acfae84") else 1200)

page = re.sub(r"https://images\.leadconnectorhq\.com/image/f_webp/q_80/r_(\d+)/u_" + re.escape(MEDIA) + r"([\w.]+)", swap_media, page)
page = re.sub(r"https://images\.leadconnectorhq\.com/image/f_webp/q_80/r_\d+/u_" + re.escape(HOLIDAY), fetch(HOLIDAY, "holiday.webp", 1000), page)
page = page.replace('"src/preview-thanks.html"', '"thank-you.html"', 1)
page = page.replace('url("' + MEDIA + '67b3852d551acb27b820f9b6.jpeg")', 'url("img/67b3852d551acb27b820f9b6.webp")')
assert MEDIA not in page
page = page.replace("<title>PREVIEW | Ultimate Gift Event | Tubs of Fun!</title>",
    '<title>Ultimate Gift Event Preview</title>\n<meta name="claude:search" content="Preview of a holiday hot tub promotion landing page with a dark hero, offer tiles, a step-by-step section, an embedded eight-question hot tub finder quiz, photo cards, a trade-in section, FAQs and a closing call to action. Finishing the quiz opens a preview of the thank-you page with the recommended model.">')
assert "images.leadconnectorhq.com" not in page and "files.leadconnectorhq.com/file" not in page
(art / "index.html").write_text(page)

# ---------- thank-you page (copy of the live custom code) ----------
ty = (here.parent.parent / "holiday-promo-landing" / "src" / "ty-live-original.html").read_text()
ty = ty.replace('url("' + MEDIA + '67b3852d551acb27b820f9b6.jpeg")', 'url("' + fetch(MEDIA + "67b3852d551acb27b820f9b6.jpeg", "67b3852d551acb27b820f9b6.webp", 1200) + '")')
ty = ty.replace('var IMG = "https://images.leadconnectorhq.com/image/f_webp/q_80/r_1200/u_' + MEDIA + '";', 'var IMG = "img/";')
ty = ty.replace("'67b3852d551acb27b820f9b6.jpeg\"", "'67b3852d551acb27b820f9b6.webp\"")
for name in re.findall(r'img:"([\w.]+)"', ty):
    fetch(MEDIA + name, stem(name), 900)
    ty = ty.replace('img:"' + name + '"', 'img:"' + stem(name) + '"')
ty = re.sub(r'url:"(/\w+)"', r'url:"https://tubsoffun.com\1"', ty)
assert "images.leadconnectorhq.com" not in ty

head = page[:page.index('<div id="tofp">')]
head = head.replace("<title>Ultimate Gift Event Preview</title>", "<title>Thank You Preview</title>")
head = re.sub(r'<meta name="claude:search"[^>]*>\n', "", head)
head = head.replace("Quiz answers in this preview are not sent anywhere.", "This is a copy of the live thank-you page at tubsoffun.com/quiz-thank-you-geo.")
foot = page[page.index('<footer class="mock-f">'):]
(art / "thank-you.html").write_text(head + ty + "\n" + foot)
print("artifact files:", sorted(p.name for p in art.rglob("*") if p.is_file()))
