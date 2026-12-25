"""Check a finished PDF: page count, words outside the page, half-empty pages. Saves a PNG per page.

Usage: python check_pdf.py output.pdf [expected_pages]
Exit code 0 means the machine checks passed. The PNGs still need to be looked at.
Requires: pdfplumber
"""
import os
import sys

try:
    import pdfplumber
except ImportError:
    sys.exit('Missing package. Run: pip install pdfplumber')

EDGE = 10         # pt. Text closer to the edge than this is cut off by most printers
FOOTER = 50       # pt. Ignore the footer when measuring how full a page is
MIN_FILL = 0.6    # a page whose body text ends above 60% of the height looks unfinished
DPI = 90          # large enough to see crowding, small enough to read cheaply


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    want = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if not os.path.exists(path):
        sys.exit(f'FAIL: {path} does not exist')
    outside, short, images, words_seen = [], [], [], 0
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
        for i, page in enumerate(pdf.pages, 1):
            w, h = page.width, page.height
            words = page.extract_words()
            words_seen += len(words)
            outside += [f'p{i} "{x["text"]}"' for x in words
                        if x['x0'] < EDGE or x['x1'] > w - EDGE or x['top'] < EDGE or x['bottom'] > h - EDGE]
            body = [x['bottom'] for x in words if x['bottom'] < h - FOOTER]
            if i < n and body and max(body) < h * MIN_FILL:   # the last page may be short
                short.append(i)
            png = f'{os.path.splitext(path)[0]}-{i}.png'
            page.to_image(resolution=DPI).save(png, quantize=False)   # quantizing hides light tints
            images.append(png)
    print('Images:', ', '.join(images))
    if want and n != want:
        sys.exit(f'FAIL: {n} pages, wanted {want}')
    if not words_seen:
        sys.exit('FAIL: no text found in the PDF')
    if outside:
        sys.exit(f'FAIL: {len(outside)} words outside the page, first: {outside[:5]}')
    if short:
        print(f'WARNING: pages {short} are under {MIN_FILL:.0%} full')
    print(f'PASS: {n} page(s), all words on the page. Now look at the images.')


if __name__ == '__main__':
    main()
