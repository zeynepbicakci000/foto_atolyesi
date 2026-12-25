import numpy as np
from PIL import Image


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