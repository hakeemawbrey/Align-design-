# Engraving -> alpha mask of its ink lines (paper transparent), used to print the lines as foil.
import sys, os, cv2, numpy as np
src_dir, out_dir = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(src_dir)):
    if not f.endswith('.jpg'): continue
    img = cv2.imread(os.path.join(src_dir, f)); h, w = img.shape[:2]
    k = int(os.environ.get('MAXPX', '640')) / max(h, w)
    if k < 1: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    # paper tone varies by scan: measure it locally and keep only what is darker than the paper
    paper = cv2.dilate(g, np.ones((9, 9), np.uint8)); paper = cv2.GaussianBlur(paper, (0, 0), 12)
    d = np.clip((paper - g) / np.maximum(paper, 0.2), 0, 1)
    lo, hi = np.percentile(d, [50, 98.5])
    a = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1) ** 0.6
    rgba = np.dstack([np.full_like(g, 255), np.full_like(g, 255), np.full_like(g, 255), a * 255]).astype(np.uint8)
    cv2.imwrite(os.path.join(out_dir, f[:-4] + '.png'), rgba, [cv2.IMWRITE_PNG_COMPRESSION, 9])
