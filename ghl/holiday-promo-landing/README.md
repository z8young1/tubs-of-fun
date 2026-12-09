# Ultimate Gift Event landing page (GHL)

Holiday promo landing page for tubsoffun.com, built on the old site's look. Every CTA scrolls to the Perfect Hot Tub Quiz, which replaces the GHL form used on /ultimate-gift-promo.

- `ghl-custom-code.html`: paste into one GHL Custom Code element in a full-width section with no padding. Global header and footer stay as they are.
- `preview.html`: local preview with stand-in header and footer. Test answers never reach the webhook and finish on `src/preview-thanks.html`.
- `src/build.py`: builds both files from `src/landing-template.html` and `src/quiz-live-original.html` (the live quiz code from /perfect-hot-tub-quiz-geo, saved 2026-12-07).

The quiz script is copied byte for byte, so leads post to the same GHL webhook and land on https://tubsoffun.com/quiz-thank-you-geo. Only the quiz's left-hand intro copy changes (holiday offer, H2 instead of H1).
