"""Reels 02 v2 — arkadaşına gösteriyor (yan yana, telefon el değiştiriyor).
LTX hareketli klipleri + yeşil ekran her karede ölçülüp takip edilir, gerçek kayıt oturtulur; takip tutmayan karede
ekran kapalı (koyu) gösterilir. Altyazı, kafe sesi, imza kartı.
Kullanım: py -X utf8 kurgu_v2.py [cikti.mp4] [--yalniz s1,s2] [--olc]
"""
import os, sys, math, subprocess, glob, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W0 = os.path.dirname(os.path.abspath(__file__))
KAYIT = r"C:\Users\muzaf\Documents\GitHub\sosyal\kaynak\tanitim_tr\dusty-blue-champagne"
KART = r"C:\Users\muzaf\Documents\GitHub\sosyal\reels_motion\02-arkadas\son\kart.png"
OW, OH, FPS = 1080, 1920, 30
SON = 1.5
SES_SONU = 31.00

CEKIM = json.load(open(os.path.join(W0, "cekim.json"), encoding="utf-8"))
# her çekim: {ad, kaynak (ltx/*.mp4 ya da kare/*.png), t0, t1, ekran: [kayıt, kayıt_sn] | null,
#             k0: klip başlangıç sn, hiz: klip hızı, z: [z0, z1], odak: [x, y] (0..1, kaynak kare oranı)}

ALT = [
    ("A", 0.00, 2.05, "Bak, düğün davetiyemiz geldi!"),
    ("Z", 2.20, 4.20, "Aa, zarf mı açılıyor?"),
    ("Z", 4.20, 5.75, "Çok tatlıymış!"),
    ("A", 5.85, 8.15, "Evet, misafir dokununca açılıyor,"),
    ("A", 8.15, 9.70, "sonra fotoğrafımız çıkıyor."),
    ("Z", 9.75, 12.20, "Bunu nasıl yaptın, tasarımcı mı tuttun?"),
    ("A", 12.25, 13.95, "Yok canım, kendim yaptım!"),
    ("A", 13.95, 16.65, "Tasarımı seçtim, isimleri telefondan yazdım."),
    ("A", 16.65, 17.90, "On dakika sürmedi."),
    ("Z", 17.95, 20.05, "Peki kim geliyor, nasıl bileceksin?"),
    ("A", 20.10, 23.35, "LCV formu var, cevaplar direkt panelime düşüyor."),
    ("A", 23.40, 25.20, "WhatsApp'tan linki attım, o kadar."),
    ("Z", 25.25, 27.33, "Ben de istiyorum! Nereden yaptın?"),
    ("A", 27.34, 29.05, "BKE Studio."),
    ("A", 29.10, 31.00, "Kendi isimlerinle deneyebiliyorsun."),
]
FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 60)
RENK = {"A": ((43, 21, 38, 215), (255, 255, 255)), "Z": ((232, 238, 222, 232), (36, 52, 34))}


def alt_gorsel(kim, metin):
    kutu, yazi = RENK[kim]
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    sat, cur = [], ""
    for w in metin.split():
        t = (cur + " " + w).strip()
        if d0.textlength(t, font=FONT) > 860 and cur:
            sat.append(cur); cur = w
        else:
            cur = t
    sat.append(cur)
    lh = 80; bw = int(max(d0.textlength(s, font=FONT) for s in sat)) + 76; bh = lh * len(sat) + 40
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=30, fill=kutu)
    for i, s in enumerate(sat):
        d.text(((bw - d.textlength(s, font=FONT)) / 2, 14 + i * lh), s, font=FONT, fill=yazi)
    g = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0))
    gm = Image.new("L", (bw + 60, bh + 60), 0)
    ImageDraw.Draw(gm).rounded_rectangle((30, 36, bw + 30, bh + 36), radius=30, fill=90)
    g.putalpha(gm.filter(ImageFilter.GaussianBlur(14))); g.alpha_composite(im, (30, 30))
    return np.asarray(g).astype(np.float32)


ALTIM = [(k, a, b, alt_gorsel(k, m)) for k, a, b, m in ALT]


def kayit_kareleri(ad):
    d = os.path.join(W0, "kayit_kare", ad)
    if not os.path.isdir(d):
        os.makedirs(d)
        subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(KAYIT, ad + ".mp4"), "-vf", "fps=30", "-q:v", "2",
                        os.path.join(d, "f%05d.jpg")], check=True)
    return sorted(glob.glob(os.path.join(d, "f*.jpg")))


def persp(dst, s):
    A = []
    for (x, y), (u, v) in zip(dst, s):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    return np.linalg.solve(np.array(A, float), np.array(s, float).reshape(8))


def yesil(a):
    return np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 30.0) / 50.0, 0, 1)


def ekran_olc(a):
    """yeşil ekranın 4 köşesi: kenar doğruları oturtulur (kayıt pilinden ve parmaklardan etkilenmesin diye orta
    bölgelerden, aykırı noktalar atılarak). Tutmazsa None."""
    al = yesil(a); m = al > 0.5
    if m.sum() < 1500:
        return None
    ys, xs = np.where(m)
    y0, y1 = np.percentile(ys, [1, 99]).astype(int); x0, x1 = np.percentile(xs, [1, 99]).astype(int)
    h, w = y1 - y0, x1 - x0
    if h < 40 or w < 25:
        return None
    L, R, T, B = [], [], [], []
    for y in range(y0 + h // 6, y1 - h // 6, 2):
        c = np.where(m[y, max(0, x0 - 30):x1 + 30])[0] + max(0, x0 - 30)
        if len(c) > w * 0.5: L.append((y, c.min())); R.append((y, c.max() + 1))
    for x in range(x0 + w // 5, x1 - w // 5, 2):
        c = np.where(m[max(0, y0 - 30):y1 + 30, x])[0] + max(0, y0 - 30)
        if len(c) > h * 0.5: T.append((x, c.min())); B.append((x, c.max() + 1))
    if min(len(L), len(T)) < 6:
        return None

    def fit(P):
        P = np.array(P, float); f = np.polyfit(P[:, 0], P[:, 1], 1)
        for _ in range(2):
            r = np.abs(np.polyval(f, P[:, 0]) - P[:, 1]); k = r < max(1.5, np.percentile(r, 60) * 1.5)
            if k.sum() >= 4: f = np.polyfit(P[k, 0], P[k, 1], 1)
        return f
    fl, fr, ft, fb = fit(L), fit(R), fit(T), fit(B)

    def kes(fx, fy):
        y = (fy[0] * fx[1] + fy[1]) / (1 - fy[0] * fx[0]); return [fx[0] * y + fx[1], y]
    return np.array([kes(fl, ft), kes(fr, ft), kes(fr, fb), kes(fl, fb)], float)


class Kaynak:
    """Durağan kare ya da LTX klibi; ekran varsa her karede köşeler (önceden ölçülüp yumuşatılmış)."""
    def __init__(self, c):
        p = os.path.join(W0, c["kaynak"])
        if p.endswith(".png"):
            fr = np.asarray(Image.open(p).convert("RGB"))[None]
            self.fps = 1.0
        else:
            pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
            Wd, Hd = int(pr[0]), int(pr[1])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            fr = np.frombuffer(raw, np.uint8).reshape(-1, Hd, Wd, 3)
            self.fps = 24.0
        self.fr = fr; self.n = len(fr); self.H, self.W = fr.shape[1:3]
        self.k0 = c.get("k0", 0.0); self.hiz = c.get("hiz", 1.0); self.kmax = c.get("k1", None)
        self.ekran = c.get("ekran"); self.tam = c.get("tam_ekran", False)
        if self.ekran:
            self.kk = kayit_kareleri(self.ekran[0]); self.s0 = self.ekran[1]
            self.sw, self.sh = Image.open(self.kk[0]).size
            r = 0.115 * self.sw
            mk = Image.new("L", (self.sw * 2, self.sh * 2), 0)
            ImageDraw.Draw(mk).rounded_rectangle((0, 0, self.sw * 2 - 1, self.sh * 2 - 1), radius=int(r * 2), fill=255)
            self.mk = mk.resize((self.sw, self.sh), Image.LANCZOS)
            self.Q = self.olc_hepsi(c["kaynak"])

    def olc_hepsi(self, ad):
        onbellek = os.path.join(W0, "kontrol", os.path.basename(ad) + ".koseler.json")
        if os.path.exists(onbellek):
            Q = json.load(open(onbellek))
        else:
            Q = [None if (q := ekran_olc(f.astype(np.float32))) is None else q.tolist() for f in self.fr]
            json.dump(Q, open(onbellek, "w"))
        # yumuşatma + aykırı kare işaretleme
        ok = [q is not None for q in Q]
        A = np.array([q if q is not None else [[np.nan] * 2] * 4 for q in Q], float)  # n,4,2
        S = A.copy()
        for i in range(self.n):
            lo, hi = max(0, i - 2), min(self.n, i + 3)
            S[i] = np.nanmedian(A[lo:hi], axis=0) if np.isfinite(A[lo:hi]).any() else np.nan
        S2 = S.copy()
        for i in range(self.n):
            lo, hi = max(0, i - 2), min(self.n, i + 3)
            S2[i] = np.nanmean(S[lo:hi], axis=0)
        alan = []
        for i in range(self.n):
            q = S2[i]
            bad = (not ok[i]) or (not np.isfinite(q).all())
            if not bad:
                sap = np.nanmax(np.abs(A[i] - q))
                w = np.linalg.norm(q[1] - q[0]); h = np.linalg.norm(q[3] - q[0])
                if sap > max(3.0, 0.04 * w) or w < 20 or h / max(w, 1) < 1.5 or h / max(w, 1) > 2.8: bad = True
            alan.append(None if bad else q)
        print(ad, "ekran takibi:", sum(x is not None for x in alan), "/", self.n, "kare tuttu")
        return alan

    def idx(self, tr):
        if self.n == 1: return 0
        i = int((self.k0 + tr * self.hiz) * self.fps)
        top = self.n - 1 if self.kmax is None else min(self.n - 1, int(self.kmax * self.fps))
        return min(max(i, 0), top)

    def cevir(self, aff, tr):
        i = self.idx(tr)
        a = self.fr[i].astype(np.float32)
        q = self.Q[i] if self.ekran else None
        if self.ekran:
            al = yesil(a)
            # yeşil -> koyu ekran (takip tutmasa da yeşil görünmesin)
            kara = np.array([10, 10, 12], np.float32)
            a = a * (1 - al[..., None]) + kara * al[..., None]
            a[..., 1] = np.where(al > 0.02, np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]) + 4), a[..., 1])
            # ekran çevresinde (parmak, başparmak kenarı) yeşil sızıntısını bastır
            ys, xs = np.where(al > 0.3)
            if len(ys) > 200:
                y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
                py, px = int((y1 - y0) * 0.15) + 6, int((x1 - x0) * 0.25) + 6
                y0, y1, x0, x1 = max(0, y0 - py), min(self.H, y1 + py), max(0, x0 - px), min(self.W, x1 + px)
                blk = a[y0:y1, x0:x1]
                blk[..., 1] = np.minimum(blk[..., 1], np.maximum(blk[..., 0], blk[..., 2]) * 1.02 + 2)
            al = np.clip((al - 0.2) / 0.55, 0, 1)  # mat daha keskin: yarı yeşil parmak kenarı kayda karışmasın
        im =Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        UP = 2
        bgI = im.resize((self.W * UP, self.H * UP), Image.LANCZOS)
        o = np.asarray(bgI.transform((OW, OH), Image.AFFINE, tuple(aff * UP), Image.BICUBIC)).astype(np.float32)
        if q is None:
            return o
        M = np.array([[aff[0], aff[1]], [aff[3], aff[4]]]); tv = np.array([aff[2], aff[5]])
        Qo = (np.linalg.inv(M) @ (np.array(q) - tv).T).T
        st = self.s0 + tr
        ek = Image.open(self.kk[min(max(int(round(st * 30)), 0), len(self.kk) - 1)]).convert("RGB")
        sw, sh = self.sw, self.sh
        ImageDraw.Draw(ek).rounded_rectangle((sw * 0.36, sh * 0.012, sw * 0.64, sh * 0.042), radius=sh * 0.015, fill=(6, 6, 8))
        ek.putalpha(self.mk)
        REC = [(0, 0), (sw, 0), (sw, sh), (0, sh)]
        wr = np.asarray(ek.transform((OW, OH), Image.PERSPECTIVE, tuple(persp(Qo, REC)), Image.BICUBIC)).astype(np.float32)
        matI = Image.fromarray((np.clip(al * 1.15, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
        mat = np.asarray(matI.resize((self.W * UP, self.H * UP), Image.BILINEAR).transform((OW, OH), Image.AFFINE, tuple(aff * UP), Image.BILINEAR)).astype(np.float32) / 255
        am = (wr[..., 3] / 255) * (1.0 if self.tam else mat)  # tam_ekran: ekranın önünde gerçek parmak yok (LTX hayalet izlerini örter)
        yy = np.linspace(0, 1, OH, dtype=np.float32)[:, None]
        rgb = wr[..., :3] * 0.94 + 255 * 0.03 * (1 - yy[..., None]) ** 2
        return o * (1 - am[..., None]) + rgb * am[..., None]


def yum(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def gur(t, f, faz): return math.sin(2 * math.pi * f * t + faz) * 0.6 + math.sin(2 * math.pi * f * 2.3 * t + faz * 1.7) * 0.4


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cikti = args[0] if args else os.path.join(W0, "out", "video_sessiz.mp4")
    yalniz = set(sys.argv[sys.argv.index("--yalniz") + 1].split(",")) if "--yalniz" in sys.argv else None
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    kart = np.asarray(Image.open(KART).convert("RGB").resize((OW, OH))).astype(np.float32)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", cikti],
                          stdin=subprocess.PIPE)
    son_t = CEKIM[-1]["t1"]; n = int(round((son_t + SON) * FPS))
    yy = np.linspace(-1, 1, OH, dtype=np.float32)[:, None]; xx = np.linspace(-1, 1, OW, dtype=np.float32)[None, :]
    vin = (1 - 0.22 * np.clip((xx ** 2 * 0.8 + yy ** 2 * 0.6) - 0.25, 0, 1))[..., None]
    rng = np.random.default_rng(3); kaynak = {}; onceki = None
    for fi in range(n):
        t = fi / FPS
        if t >= son_t:
            k = min((t - son_t) / 0.35, 1.0)
            o = onceki * (1 - k) + kart * k if onceki is not None else kart
            ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes()); continue
        c = next(c for c in CEKIM if c["t0"] <= t < c["t1"])
        if yalniz and c["ad"] not in yalniz: continue
        if c["ad"] not in kaynak: kaynak = {c["ad"]: Kaynak(c)}
        S = kaynak[c["ad"]]
        tr = t - c["t0"]; e = yum(tr / (c["t1"] - c["t0"]))
        z0, z1 = c.get("z", [1.0, 1.06]); z = (z0 + (z1 - z0) * e) * (1 + 0.003 * gur(t, 0.11, 0.9))
        bw = min(S.W, S.H * OW / OH); bh = bw * OH / OW
        ox, oy = c.get("odak", [0.5, 0.5]); cx, cy = S.W * ox, S.H * oy
        sc = S.W / 1024; sal = c.get("sallanti", 1.0)
        cx += sal * 2.0 * sc * gur(t, 0.31, 0.4); cy += sal * 2.4 * sc * gur(t, 0.27, 2.1)
        rot = math.radians(sal * 0.15 * gur(t, 0.17, 1.3))
        vw, vh = bw / z, bh / z
        cx = min(max(cx, vw / 2 + 2), S.W - vw / 2 - 2); cy = min(max(cy, vh / 2 + 2), S.H - vh / 2 - 2)
        s = vw / OW; co, si = math.cos(rot), math.sin(rot)
        aff = np.array([s * co, -s * si, cx - s * (co * OW / 2 - si * OH / 2), s * si, s * co, cy - s * (si * OW / 2 + co * OH / 2)])
        o = S.cevir(aff, tr)
        o = (o - 128) * 1.03 + 128; o = o * vin
        o += rng.normal(0, 3.0, (OH, OW, 1)).astype(np.float32)
        for kim, a, b, im in ALTIM:
            if a <= t < b:
                al = min((t - a) / 0.10, 1.0, (b - t) / 0.06 + 0.0001)
                h, w = im.shape[:2]; x = (OW - w) // 2; y = 1512 - h
                A = im[..., 3:4] / 255 * al
                o[y:y + h, x:x + w] = o[y:y + h, x:x + w] * (1 - A) + im[..., :3] * A
        onceki = o
        ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
        if fi % 150 == 0: print("kare", fi, "/", n, flush=True)
    ff.stdin.close(); ff.wait(); print("BITTI", cikti)


if __name__ == "__main__":
    main()
