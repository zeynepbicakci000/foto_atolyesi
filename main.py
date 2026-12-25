import tkinter as tk
from PIL import Image, ImageTk
from src.core.islemler import yukle, parlaklik, histogram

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


pencere = tk.Tk()
resim = tk.Label(pencere)
resim.pack()
tk.Scale(pencere, from_=-100, to=100, orient="horizontal",
         length=256, command=goster).pack()
grafik = tk.Canvas(pencere, width=256, height=100, bg="white")
grafik.pack()
goster(0)
pencere.mainloop()