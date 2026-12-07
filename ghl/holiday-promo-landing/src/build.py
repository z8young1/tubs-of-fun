"""Build the GHL paste-in block and a local preview for the holiday promo landing page.

landing-template.html  the landing page sections, with <!--QUIZ--> where the quiz goes
quiz-live-original.html  the live quiz custom code from /perfect-hot-tub-quiz-geo, untouched

Only the quiz's left-hand intro column is swapped for holiday copy (and its H1 becomes an H2).
Its <style> and <script> are copied byte for byte, so the webhook and thank-you redirect are the live ones.
"""
import pathlib, re, sys

here = pathlib.Path(__file__).parent
out = here.parent
tpl = (here / "landing-template.html").read_text()
quiz = (here / "quiz-live-original.html").read_text()

OLD_INTRO_START = '  <div class="intro">'
OLD_INTRO_END = '  </div>\n\n  <!-- RIGHT: quiz card -->'
a = quiz.index(OLD_INTRO_START)
b = quiz.index(OLD_INTRO_END)
NEW_INTRO = '''  <div class="intro">
    <span class="eyebrow">Free 60-second hot tub quiz</span>
    <h2 class="qh">Find your <em>perfect</em> Bullfrog hot tub.</h2>
    <p class="lead">Eight quick taps tell us who will soak, how you will use it and how much room you have. You will see the Bullfrog model that fits right away, and a local Tubs of Fun specialist will call with its holiday payment and what is in stock.</p>
    <div class="stats">
      <div class="stat"><b>0%</b><span>Interest financing</span></div>
      <div class="stat"><b>$0</b><span>Down payment</span></div>
    </div>
    <p class="fine">On in-stock tubs with approved credit. See store for details. Promotion not offered with any other discount.</p>
    <ul class="ticks">
      <li>See your match on screen right away</li>
      <li>A local specialist from our West Fargo store calls you</li>
      <li>Try your match in our showroom with a Test Dip</li>
    </ul>
'''
quiz_new = quiz[:a] + NEW_INTRO + quiz[b:]

# Safety: everything from <script> on must be identical to the live quiz.
assert quiz_new[quiz_new.index("<script>"):] == quiz[quiz.index("<script>"):]
assert quiz_new[:quiz_new.index("</style>")] == quiz[:quiz.index("</style>")]

block = tpl.replace("<!--QUIZ-->", quiz_new.strip())
assert "<!--QUIZ-->" not in block

# House rules: no em or en dashes in visible copy, no "quietly".
text = re.sub(r"<style.*?</style>|<script.*?</script>|<!--.*?-->", "", block, flags=re.S)
bad = [c for c in ("—", "–") if c in text] + (["quietly"] if "quietly" in text.lower() else [])
if bad:
    sys.exit(f"Copy check failed: {bad}")

(out / "ghl-custom-code.html").write_text(block)

LOGO = "https://images.leadconnectorhq.com/image/f_webp/q_80/r_600/u_https://assets.cdn.filesafe.space/Q8i1yKqsccON1uqGARTN/media/67f6c7da0a62175425d4b48c.png"
preview = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PREVIEW | Ultimate Gift Event | Tubs of Fun!</title>
<style>
body{{margin:0;font-family:Arial,Helvetica,sans-serif;background:#fff}}
.mock-h{{background:#fff;border-bottom:1px solid #e6ebf2;font-family:Poppins,Arial,sans-serif}}
.mock-h .i{{max-width:1240px;margin:0 auto;padding:14px 22px;display:flex;align-items:center;gap:30px}}
.mock-h img{{height:54px}}
.mock-h .c{{font-size:12px;color:#0b2c63;line-height:1.5}}
.mock-h nav{{margin-left:auto;display:flex;gap:20px;font-size:13px;font-weight:600;color:#0b2c63;letter-spacing:.03em}}
.mock-f{{background:linear-gradient(90deg,#7c9c9c,#c98a5a);color:#fff;text-align:center;padding:40px 20px;font-family:Poppins,Arial,sans-serif;font-size:14px}}
.mock-note{{background:#fff7d6;color:#5b4a00;font:13px Arial;text-align:center;padding:6px}}
@media(max-width:760px){{.mock-h nav,.mock-h .c{{display:none}}}}
</style></head><body>
<div class="mock-note">Preview only. The header and footer here are stand-ins for the GHL global sections. Quiz answers in this preview are not sent anywhere.</div>
<script>
/* Preview guard: stop test answers from reaching the real GHL webhook. */
(function(){{ var f = window.fetch; window.fetch = function(u, o){{
  if (String(u).indexOf("leadconnectorhq.com/hooks/") > -1) {{ console.log("PREVIEW: webhook call blocked", o && o.body); return Promise.resolve(new Response("{{}}", {{status: 200}})); }}
  return f.apply(this, arguments); }}; }})();
</script>
<header class="mock-h"><div class="i"><img src="{LOGO}" alt="Tubs of Fun!"><div class="c">(701) 234 0705<br>601 Main Ave W. West Fargo, ND 58078</div>
<nav><span>HOT TUBS</span><span>SAUNAS</span><span>POOL</span><span>SWIM SPAS</span><span>PROMOTION</span><span>BLOG</span></nav></div></header>
{block}
<footer class="mock-f"><b>Tubs of Fun!</b> &nbsp;·&nbsp; Showroom Mon to Fri 9 to 6, Sat 9 to 2 &nbsp;·&nbsp; 601 Main Ave W, West Fargo, ND 58078</footer>
</body></html>
"""
preview = preview.replace('"https://tubsoffun.com/quiz-thank-you-geo"', '"src/preview-thanks.html"', 1)
(out / "preview.html").write_text(preview)
print("built", len(block), "bytes")
