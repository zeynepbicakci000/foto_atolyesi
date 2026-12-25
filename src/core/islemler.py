import numpy as np
from PIL import Image
from PIL import Image, ImageFilter
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from collections import deque

def yukle(yol):
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d, yol):
    Image.fromarray(d.astype(np.uint8)).save(yol)
    

def gri(d):
    """Ağırlıklı ortalama: göz yeşili en çok, maviyi en az görür."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)  


def parlaklik(d, miktar):
    """Her piksele miktar ekle; sonucu 0-255 arasında tut."""
    sonuc = d.astype(np.int16) + miktar   
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d):
    """Her değeri 255'ten çıkar."""
    return (255 - d).astype(np.uint8)


def esik(d, t=128):
    """Gri yap; t ve üstü beyaz, altı siyah."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d):
    """Her yeni renk, üç eski rengin ağırlıklı toplamı."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def dondur(d):
    """90 derece saat yönünde döndür."""
    return np.rot90(d, k=-1).copy()


def aynala(d):
    """Sağ-sol ters çevir."""
    return np.fliplr(d).copy()


def bulanik(d, yaricap=3):
    """Her piksel komşularının ortalamasına yaklaşır."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d):
    """Komşu pikseller arasındaki ani değişimleri bul."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d):
    """Komşu farklarını artır: ayrıntılar netleşir."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)


def damga(d, metin="© Foto Filtre"):
    """Sağ alt köşeye yarı saydam yazı bas."""
    im = Image.fromarray(d).convert("RGBA")
    h, w = d.shape[0], d.shape[1]
    punto = max(14, w // 16)          # yazı boyu resme göre
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()

    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))   # tamamen şeffaf
    ciz = ImageDraw.Draw(katman)
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust     # yazının genişliği, yüksekliği
    pay = punto // 3
    x, y = w - tw - 2 * pay - 6, h - th - 2 * pay - 6
    ciz.rectangle([x - pay, y - pay, x + tw + pay, y + th + pay],
                  fill=(0, 0, 0, 110))
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def kaydir(g, cekirdek):
    """3x3 çekirdeği kayan pencereyle gezdir (döngüsüz, hızlı)."""
    dolgulu = np.pad(g.astype(float), 1, mode="edge")
    pencereler = np.lib.stride_tricks.sliding_window_view(dolgulu, (3, 3))
    return (pencereler * cekirdek).sum(axis=(2, 3))


def sobel(d):
    g = gri(d)[:, :, 0]
    sx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    sy = sx.T
    k = np.hypot(kaydir(g, sx), kaydir(g, sy))
    k = np.clip(k, 0, 255).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def histogram(d):
    """0-255 arasındaki her parlaklıktan kaç piksel var?"""
    g = gri(d)[:, :, 0]
    sayilar, _ = np.histogram(g, bins=256, range=(0, 256))
    return sayilar


def boya(d, x, y, renk=(255, 0, 80), tolerans=30):
    h, w = d.shape[0], d.shape[1]
    sonuc = d.copy()
    hedef = d[y, x].astype(int)            # tıklanan renk
    ziyaret = np.zeros((h, w), dtype=bool)
    ziyaret[y, x] = True
    kuyruk = deque([(x, y)])
    while kuyruk:
        cx, cy = kuyruk.popleft()          # sıradaki piksel
        sonuc[cy, cx] = renk
        for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
            if 0 <= nx < w and 0 <= ny < h and not ziyaret[ny, nx]:
                if np.abs(d[ny, nx].astype(int) - hedef).max() <= tolerans:
                    ziyaret[ny, nx] = True
                    kuyruk.append((nx, ny))
    return sonuc