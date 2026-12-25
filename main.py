import tkinter as tk
from PIL import Image, ImageTk
from src.core.islemler import yukle, parlaklik, histogram
from src.core.islemler import yukle, parlaklik, histogram, boya

asil = yukle("kucuk.jpg")


def goster(deger):
    global foto
    d = parlaklik(asil, int(deger))
    foto = ImageTk.PhotoImage(Image.fromarray(d))
    resim.config(image=foto)

    sayilar = histogram(d)
    grafik.delete("all")
    for x, n in enumerate(sayilar):
        grafik.create_line(x, 100, x, 100 - 95 * n / sayilar.max())
def tikla(olay):
    global asil
    h, w = asil.shape[0], asil.shape[1]
    if 0 <= olay.x < w and 0 <= olay.y < h:
        asil = boya(asil, olay.x, olay.y)
        goster(olcek.get())

pencere = tk.Tk()
resim = tk.Label(pencere, borderwidth=0, padx=0, pady=0)
resim.pack()
resim.bind("<Button-1>", tikla)
olcek = tk.Scale(pencere, from_=-100, to=100, orient="horizontal",
                 length=256, command=goster)
olcek.pack()
grafik = tk.Canvas(pencere, width=256, height=100, bg="white")
grafik.pack()
goster(0)
pencere.mainloop()