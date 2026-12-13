#!/usr/bin/env bash
# Rebuild every Welcome slide graphic from source/Welcome.png.
#   _design/welcome-slide/build.sh
# Outputs land in _design/welcome-slide/build/out (git-ignored).
# Needs macOS Google Chrome (override with CHROME=...) and python3; fonts load from Google Fonts.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
B="$HERE/build"
OUT="$B/out"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
VENV="$HERE/.venv"

if [ ! -x "$VENV/bin/python" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" -q install opencv-python-headless numpy pillow segno pypdfium2
fi
PY="$VENV/bin/python"

rm -rf "$B"
mkdir -p "$B/fonts" "$B/pack" "$B/img" "$OUT/mockups-1920x1080"
cp "$HERE"/templates/*.html "$B"/
cd "$B"

echo "Preparing photo and assets"
"$PY" -I "$HERE/scripts/clean_photo.py" "$HERE/source/Welcome.png" clean.png
"$PY" -I "$HERE/scripts/grade_photo.py" clean.png night.png
"$PY" -I "$HERE/scripts/grade_photo.py" clean.png dusk.png dusk
"$PY" -I "$HERE/scripts/make_assets.py" "$REPO/images"

# shot <out.png> <width> <height> <scale> <page and query>
shot() {
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor="$4" \
    --window-size="$2,$3" --virtual-time-budget=6000 --screenshot="$1" "file://$B/$5" 2>/dev/null
}

echo "Christmas slides (1470x827, the old slide's size)"
shot "$OUT/Welcome-Christmas.png"       1470 827 1 "christmas-dark.html"
shot "$OUT/Welcome-Christmas-Light.png" 1470 827 1 "christmas-light.html"
shot bg-dark.png 1470 827 1 "christmas-dark.html?notext"
shot bg-dusk.png 1470 827 1 "christmas-light.html?notext"

echo "Photo draft and font options"
shot "$OUT/Welcome-Accessible-Draft.png" 1470 827 1 "photo-welcome.html"
shot bg-general.png 1470 827 1 "photo-welcome.html?notext"
for f in madi cardo cardoi inter atk lex cav; do
  shot "fonts/$f.png" 1470 827 1 "photo-welcome.html?font=$f"
done
shot "$OUT/1-font-options.png" 1636 1720 1 "font-sheet.html"

echo "Mock-ups (1920x1080)"
for d in a b c o; do
  for m in welcome quiet goodbye xmas; do
    shot "pack/$d-$m.png" 1470 827 1.3061225 "mockups.html?d=$d&m=$m"
  done
done

"$PY" -I - "$OUT" <<'EOF'
import sys, glob, os, shutil, cv2
out = sys.argv[1]
names = {'a': 'A-Hero', 'b': 'B-Street', 'c': 'C-Circle', 'o': 'D-Updated-original'}
modes = {'welcome': '1-Welcome', 'quiet': '2-Quiet', 'goodbye': '3-Goodbye', 'xmas': '4-Christmas'}
for f in glob.glob('pack/*.png'):
    im = cv2.imread(f)
    if im.shape[:2] != (1080, 1920):  # device-scale rounding can add a pixel
        im = cv2.resize(im[:1080, :1920], (1920, 1080), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f, im)
    d, m = os.path.basename(f)[:-4].split('-')
    shutil.copy(f, f'{out}/mockups-1920x1080/{names[d]}_{modes[m]}.png')
    small = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'img/{d}-{m}.jpg', small, [cv2.IMWRITE_JPEG_QUALITY, 84])
for f in glob.glob('fonts/*.png'):
    small = cv2.resize(cv2.imread(f), (960, 540), interpolation=cv2.INTER_AREA)
    cv2.imwrite('img/font-' + os.path.basename(f)[:-4] + '.jpg', small, [cv2.IMWRITE_JPEG_QUALITY, 84])
EOF

echo "Design sheets and review PDF"
for p in a:A-Hero b:B-Street c:C-Circle o:D-Updated-original; do
  shot "$OUT/sheet-${p#*:}.png" 1636 1290 1 "design-sheet.html?d=${p%%:*}"
done
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
  --print-to-pdf="$OUT/Welcome-slide-options.pdf" "file://$B/review-print.html" 2>/dev/null

echo "Contrast report"
"$PY" -I "$HERE/scripts/contrast_report.py" "$HERE/source/Welcome.png" | tee "$OUT/contrast.txt"

echo "Done: $OUT"
