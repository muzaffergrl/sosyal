"""Reels 02 — arkadaşına gösteriyor. Durağan GPT kareleri / LTX klipleri + yeşil ekrana gerçek kayıt + altyazı + imza kartı.
Kullanım: py -X utf8 kurgu_arkadas.py [cikti.mp4] [--yalniz s1,s2]
Zaman çizelgesi diyalog sesinin kelime zamanlarına göre (whisper_zaman.py).
"""
import os, sys, math, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W0 = os.path.dirname(os.path.abspath(__file__))
KAYIT = r"C:\Users\muzaf\Documents\GitHub\sosyal\kaynak\tanitim_tr\dusty-blue-champagne"
SES = r"C:\Users\muzaf\AppData\Local\Temp\claude\434b15f177090100\e80e1c8d-c886-4dd0-a2bd-8f4f4d0bcc64\scratchpad\ses\diyalog_kore_leda.wav"
OW, OH, FPS = 1080, 1920, 30
SON = 1.5  # imza kartı

# --- çekimler: (ad, kaynak, t0, t1, ekran, kamera)
# ekran = (kayıt, kayıt_başlangıç_sn)  | kamera = (z0, z1, odak 0..1 ekran merkezine)
CEKIM = [
    ("s1", "kare/k1_omuz.png",     0.00,  4.78, ("t4_guest", -0.90), (1.00, 1.16, 0.55)),
    ("s2", "kare/k2_uzatma.png",   4.78,  8.28, ("t4_guest",  3.88), (1.10, 1.22, 0.75)),
    ("s3", "ltx/k3_fincan.mp4",    8.28, 10.58, None,                 (1.00, 1.06, 0.0)),
    ("s4", "kare/k4_yaziyor.png", 10.58, 15.78, ("t1_names",  0.45), (1.02, 1.20, 0.65)),
    ("s5", "ltx/k5_genis_b.mp4",  15.78, 17.92, None,                 (1.06, 1.10, 0.7)),
    ("s6", "kare/k6_yakin.png",   17.92, 22.62, ("t7_pages",  15.30), (1.00, 1.14, 0.6)),
    ("s7", "kare/k7_egiliyor.png",22.62, 24.66, ("t4_guest",  8.60), (1.04, 1.12, 0.5)),
    ("s8", "kare/k1_omuz.png",    24.66, 27.60, ("t4_guest", -0.40), (1.12, 1.30, 0.8)),
]
TOPLAM = 27.60 + SON

# --- altyazılar (konuşan, başla, bitir, metin)
ALT = [
    ("A", 0.00, 1.80, "Bak, düğün davetiyemiz geldi!"),
    ("Z", 1.90, 3.50, "Aa, zarf mı açılıyor?"),
    ("Z", 3.50, 4.78, "Çok tatlıymış!"),
    ("A", 4.80, 6.88, "Evet, misafir dokununca açılıyor,"),
    ("A", 6.88, 8.28, "sonra fotoğrafımız çıkıyor."),
    ("Z", 8.30, 10.58, "Bunu nasıl yaptın, tasarımcı mı tuttun?"),
    ("A", 10.60, 12.18, "Yok kızım, kendim yaptım!"),
    ("A", 12.18, 14.62, "Tasarımı seçtim, isimleri telefondan yazdım."),
    ("A", 14.62, 15.80, "On dakika sürmedi."),
    ("Z", 15.82, 17.92, "Peki kim geliyor, nasıl bileceksin?"),
    ("A", 17.96, 20.88, "LCV formu var, cevaplar direkt panelime düşüyor."),
    ("A", 20.88, 22.64, "WhatsApp'tan linki attım, o kadar."),
    ("Z", 22.66, 24.62, "Ben de istiyorum! Nereden yaptın?"),
    ("A", 24.66, 25.78, "BKE Studio."),
    ("A", 25.78, 27.60, "Kendi isimlerinle deneyebiliyorsun."),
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
    lh = 80
    bw = int(max(d0.textlength(s, font=FONT) for s in sat)) + 76
    bh = lh * len(sat) + 40
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=30, fill=kutu)
    for i, s in enumerate(sat):
        x = (bw - d.textlength(s, font=FONT)) / 2
        d.text((x, 14 + i * lh), s, font=FONT, fill=yazi)
    # yumuşak gölge
    g = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0))
    gm = Image.new("L", (bw + 60, bh + 60), 0)
    ImageDraw.Draw(gm).rounded_rectangle((30, 36, bw + 30, bh + 36), radius=30, fill=90)
    g.putalpha(gm.filter(ImageFilter.GaussianBlur(14)))
    g.alpha_composite(im, (30, 30))
    return np.asarray(g).astype(np.float32)


ALTIM = [(k, a, b, alt_gorsel(k, m)) for k, a, b, m in ALT]


def kayit_kareleri(ad):
    d = os.path.join(W0, "kayit_kare", ad)
    if not os.path.isdir(d):
        os.makedirs(d)
        subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(KAYIT, ad + ".mp4"), "-vf", "fps=30",
                        "-q:v", "2", os.path.join(d, "f%05d.jpg")], check=True)
    return sorted(glob.glob(os.path.join(d, "f*.jpg")))


def persp(dst, s):
    A = []
    for (x, y), (u, v) in zip(dst, s):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    return np.linalg.solve(np.array(A, float), np.array(s, float).reshape(8))


def ekran_olc(a):
    """yeşil ekranın 4 köşesi (kenar doğrusu oturtma), köşe yarıçapı oranı, yeşil matı"""
    al = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 35.0) / 55.0, 0, 1)
    m = al > 0.5
    # en büyük bağlı bölge yerine: satır/sütun yoğunluğu ile kaba kutu
    ys, xs = np.where(m)
    y0, y1 = np.percentile(ys, [0.5, 99.5]).astype(int); x0, x1 = np.percentile(xs, [0.5, 99.5]).astype(int)
    h, w = y1 - y0, x1 - x0
    L, R, T, B = [], [], [], []
    for y in range(y0 + h // 5, y1 - h // 5, 2):
        c = np.where(m[y, max(0, x0 - 20):x1 + 20])[0] + max(0, x0 - 20)
        if len(c) > w * 0.6: L.append((y, c.min())); R.append((y, c.max() + 1))
    for x in list(range(x0 + w // 5, x0 + w // 3, 2)) + list(range(x1 - w // 3, x1 - w // 5, 2)):
        c = np.where(m[max(0, y0 - 20):y1 + 20, x])[0] + max(0, y0 - 20)
        if len(c) > h * 0.6: T.append((x, c.min())); B.append((x, c.max() + 1))

    def fit(P):
        P = np.array(P, float)
        f = np.polyfit(P[:, 0], P[:, 1], 1)
        r = np.abs(np.polyval(f, P[:, 0]) - P[:, 1]); k = r < max(2.0, np.percentile(r, 70) * 1.5)
        return np.polyfit(P[k, 0], P[k, 1], 1)
    fl, fr, ft, fb = fit(L), fit(R), fit(T), fit(B)

    def kes(fx, fy):
        y = (fy[0] * fx[1] + fy[1]) / (1 - fy[0] * fx[0]); return [fx[0] * y + fx[1], y]
    Q = np.array([kes(fl, ft), kes(fr, ft), kes(fr, fb), kes(fl, fb)], float)
    return Q, al


class Durgun:
    def __init__(self, yol, ekran):
        src = Image.open(os.path.join(W0, yol)).convert("RGB")
        self.W, self.H = src.size
        a = np.asarray(src).astype(np.float32)
        self.ekran = ekran
        if ekran:
            self.Q, al = ekran_olc(a)
            # ekran içindeki yeşil olmayan şeyler (parmak) önde kalsın: içerik alfası = analitik maske * yeşil mat
            kara = np.array([9, 9, 11], np.float32)
            bg = a * (1 - al[..., None]) + kara * al[..., None]
            bg[..., 1] = np.where(al > 0.02, np.minimum(bg[..., 1], np.maximum(bg[..., 0], bg[..., 2]) + 4), bg[..., 1])
            # yeşil sızıntısını bastır (genel despill, ekran çevresi)
            a2 = bg
            self.matI = Image.fromarray((np.clip(al * 1.15, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
            src = Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8))
            self.cQ = self.Q.mean(0)
            print(yol, "köşeler", self.Q.round(1).tolist())
        else:
            self.cQ = np.array([self.W / 2, self.H / 2])
        self.UP = 2
        self.bgI = src.resize((self.W * self.UP, self.H * self.UP), Image.LANCZOS)
        if ekran:
            self.matU = self.matI.resize((self.W * self.UP, self.H * self.UP), Image.BILINEAR)
            kk = kayit_kareleri(ekran[0])
            self.kk, self.s0 = kk, ekran[1]
            sw, sh = Image.open(kk[0]).size
            self.sw, self.sh = sw, sh
            r = 0.115 * sw  # telefon köşe yarıçapı (kayıt px)
            mk = Image.new("L", (sw * 2, sh * 2), 0)
            ImageDraw.Draw(mk).rounded_rectangle((0, 0, sw * 2 - 1, sh * 2 - 1), radius=int(r * 2), fill=255)
            self.mk = mk.resize((sw, sh), Image.LANCZOS)

    def kare(self, i_rel, ts):
        return self.bgI

    def cevir(self, aff, ts_rel):
        bg = np.asarray(self.bgI.transform((OW, OH), Image.AFFINE, tuple(aff * self.UP), Image.BICUBIC)).astype(np.float32)
        if not self.ekran:
            return bg
        M = np.array([[aff[0], aff[1]], [aff[3], aff[4]]]); tv = np.array([aff[2], aff[5]])
        Qo = (np.linalg.inv(M) @ (self.Q - tv).T).T
        st = self.s0 + ts_rel
        idx = int(round(min(max(st, 0), 1e9) * 30))
        idx = min(idx, len(self.kk) - 1)
        ek = Image.open(self.kk[idx]).convert("RGB")
        # kamera pili
        sw, sh = self.sw, self.sh
        ImageDraw.Draw(ek).rounded_rectangle((sw * 0.36, sh * 0.012, sw * 0.64, sh * 0.042), radius=sh * 0.015, fill=(6, 6, 8))
        ek.putalpha(self.mk)
        REC = [(0, 0), (sw, 0), (sw, sh), (0, sh)]
        wr = np.asarray(ek.transform((OW, OH), Image.PERSPECTIVE, tuple(persp(Qo, REC)), Image.BICUBIC)).astype(np.float32)
        mat = np.asarray(self.matU.transform((OW, OH), Image.AFFINE, tuple(aff * self.UP), Image.BILINEAR)).astype(np.float32) / 255
        am = (wr[..., 3] / 255) * np.clip(mat * 1.0 + 0.0, 0, 1)
        # ekranın dışındaki yeşil artığı da siyahla (bg zaten koyu), ekran içi: kayıt
        yy = np.linspace(0, 1, OH, dtype=np.float32)[:, None]
        rgb = wr[..., :3] * 0.94 + 255 * 0.03 * (1 - yy[..., None]) ** 2
        return bg * (1 - am[..., None]) + rgb * am[..., None]


class Klip:
    def __init__(self, yol):
        p = os.path.join(W0, yol)
        pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
        self.W, self.H = int(pr[0]), int(pr[1])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, self.H, self.W, 3)
        fr = fr[:max(8, int(len(fr) * 0.92))]  # sondaki kararmayı at
        self.fps = 24.0
        if "k5_genis" in yol:  # LTX 2 sn'den sonra kamerayı yukarı kaldırıp yüzü gösteriyor: yalnız ilk 1,9 sn, yavaş
            fr = fr[:int(1.9 * 24)]; self.fps = 24.0 * 1.9 / 2.14
            self.cQ = np.array([self.W / 2, self.H * 0.60])
        else:
            self.cQ = np.array([self.W / 2, self.H / 2])
        self.fr = fr; self.ekran = None; self.UP = 1

    def cevir(self, aff, ts_rel):
        n = len(self.fr); i = int(ts_rel * self.fps); per = 2 * (n - 1)
        i = i % per; i = i if i < n else per - i
        im = Image.fromarray(self.fr[i])
        return np.asarray(im.transform((OW, OH), Image.AFFINE, tuple(aff), Image.BICUBIC)).astype(np.float32)


def yum(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def gur(t, f, faz): return math.sin(2 * math.pi * f * t + faz) * 0.6 + math.sin(2 * math.pi * f * 2.3 * t + faz * 1.7) * 0.4


def main():
    cikti = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.join(W0, "out", "video_sessiz.mp4")
    yalniz = None
    if "--yalniz" in sys.argv: yalniz = set(sys.argv[sys.argv.index("--yalniz") + 1].split(","))
    os.makedirs(os.path.dirname(cikti), exist_ok=True)
    kaynak = {}
    kart = np.asarray(Image.open(os.path.join(W0, "son", "kart.png")).convert("RGB").resize((OW, OH))).astype(np.float32)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", cikti],
                          stdin=subprocess.PIPE)
    n = int(round(TOPLAM * FPS))
    yy = np.linspace(-1, 1, OH, dtype=np.float32)[:, None]; xx = np.linspace(-1, 1, OW, dtype=np.float32)[None, :]
    vin = (1 - 0.22 * np.clip((xx ** 2 * 0.8 + yy ** 2 * 0.6) - 0.25, 0, 1))[..., None]
    rng = np.random.default_rng(3)
    onceki = None
    for fi in range(n):
        t = fi / FPS
        if t >= CEKIM[-1][3]:
            k = min((t - CEKIM[-1][3]) / 0.35, 1.0)
            o = onceki * (1 - k) + kart * k if onceki is not None else kart
            ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes()); continue
        c = next(c for c in CEKIM if c[2] <= t < c[3])
        ad, yol, t0, t1, ekran, (z0, z1, odak) = c
        if yalniz and ad not in yalniz:
            continue
        if yol not in kaynak or (ekran and kaynak[yol].ekran != ekran):
            kaynak[yol] = Klip(yol) if yol.endswith(".mp4") else Durgun(yol, ekran)
        S = kaynak[yol]
        tr = t - t0; e = yum(tr / (t1 - t0))
        z = (z0 + (z1 - z0) * e) * (1 + 0.004 * gur(t, 0.11, 0.9))
        bw = min(S.W, S.H * OW / OH); bh = bw * OH / OW
        ee = odak * (0.5 + 0.5 * e)
        cx = S.W / 2 * (1 - ee) + S.cQ[0] * ee; cy = S.H / 2 * (1 - ee) + S.cQ[1] * ee
        sc = S.W / 1024
        cx += 2.2 * sc * gur(t, 0.31, 0.4); cy += 2.6 * sc * gur(t, 0.27, 2.1); rot = math.radians(0.18 * gur(t, 0.17, 1.3))
        vw, vh = bw / z, bh / z
        cx = min(max(cx, vw / 2 + 4), S.W - vw / 2 - 4); cy = min(max(cy, vh / 2 + 4), S.H - vh / 2 - 4)
        s = vw / OW; co, si = math.cos(rot), math.sin(rot)
        aff = np.array([s * co, -s * si, cx - s * (co * OW / 2 - si * OH / 2), s * si, s * co, cy - s * (si * OW / 2 + co * OH / 2)])
        o = S.cevir(aff, tr)
        # renk: hafif sıcak, kontrast, vinyet, gren
        o = (o - 128) * 1.03 + 128
        o = o * vin
        o += rng.normal(0, 3.2, (OH, OW, 1)).astype(np.float32)
        # çekim girişinde kısa (2 kare) yumuşak geçiş yok: düz kesme, UGC hissi
        for kim, a, b, im in ALTIM:
            if a <= t < b:
                al = min((t - a) / 0.10, 1.0, (b - t) / 0.06 + 0.0001)
                h, w = im.shape[:2]; x = (OW - w) // 2; y = 1512 - h  # alt güvenli alan (1520) üstünde biter
                reg = o[y:y + h, x:x + w]
                A = im[..., 3:4] / 255 * al
                o[y:y + h, x:x + w] = reg * (1 - A) + im[..., :3] * A
        onceki = o
        ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
        if fi % 90 == 0: print("kare", fi, "/", n, flush=True)
    ff.stdin.close(); ff.wait()
    print("BITTI", cikti)


if __name__ == "__main__":
    main()
