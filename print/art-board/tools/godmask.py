# God plate -> foil mask: the engraved lines, kept only on the god (the lit figure), faded on the niche.
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
img = cv2.imread(src); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
h, w = g.shape
# line mask (ink darker than local paper)
paper = cv2.GaussianBlur(cv2.dilate(g, np.ones((9, 9), np.uint8)), (0, 0), 12)
d = np.clip((paper - g) / np.maximum(paper, 0.2), 0, 1)
lo, hi = np.percentile(d, [50, 98.5]); lines = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1) ** 0.6
# figure region: where the print is lit (flesh, drapery), smoothed into a soft silhouette
L = cv2.GaussianBlur(g, (0, 0), w / 160)
lo, hi = np.percentile(L, [35, 97]); L = np.clip((L - lo) / (hi - lo), 0, 1)
reg = (L > 0.42).astype(np.uint8)
reg = cv2.morphologyEx(reg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(w / 14),) * 2))
reg = cv2.dilate(reg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(w / 40),) * 2))
reg = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), w / 60)
reg = np.clip(reg * 1.4, 0, 1)
# inscription band and plate border stay out
reg[int(h * 0.9):] = 0; reg[:, :int(w * 0.05)] = 0; reg[:, int(w * 0.95):] = 0
a = np.clip(lines * 1.45, 0, 1) * (0.04 + 0.96 * reg)
k = 640 / max(h, w); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
cv2.imwrite(dst, np.dstack([np.full_like(a, 255), np.full_like(a, 255), np.full_like(a, 255), a * 255]).astype(np.uint8))
