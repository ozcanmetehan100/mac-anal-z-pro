import math
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.06, 0.09, 0.16, 1)

TAKIMLAR = {
    "Galatasaray": "3-1, 2-1, 2-0, 3-2, 1-1",
    "Fenerbahce": "2-0, 3-1, 1-1, 4-0, 2-1",
    "Besiktas": "2-1, 1-1, 0-1, 2-0, 3-1",
    "Trabzonspor": "1-1, 2-1, 0-2, 1-0, 2-2",
    "Basaksehir": "2-0, 1-1, 1-2, 2-1, 0-0",
    "Samsunspor": "2-1, 1-0, 0-1, 2-0, 1-1",
    "Goztepe": "2-0, 1-1, 2-1, 0-2, 3-0",
    "Eyupspor": "1-1, 2-0, 0-1, 1-2, 2-1",
    "Kasimpasa": "2-2, 1-2, 3-1, 0-1, 2-1",
    "Liverpool": "3-1, 2-1, 2-0, 1-1, 3-0",
    "Arsenal": "2-0, 3-1, 1-1, 2-1, 4-0",
    "Man City": "3-0, 2-1, 1-1, 4-1, 2-0",
    "Chelsea": "2-1, 1-1, 3-2, 0-1, 2-0",
    "Real Madrid": "2-0, 3-1, 1-1, 2-1, 3-0",
    "Barcelona": "4-0, 3-1, 2-1, 1-0, 3-2",
    "Atletico Madrid": "1-0, 2-1, 1-1, 2-0, 0-1",
    "Inter": "3-0, 2-1, 1-1, 3-1, 2-0",
    "Napoli": "2-0, 1-0, 3-1, 0-1, 2-1",
    "Juventus": "2-0, 1-1, 0-0, 2-1, 1-0",
    "AC Milan": "2-1, 3-0, 1-2, 2-0, 1-1",
    "Bayern Munih": "4-0, 3-1, 2-0, 3-2, 1-1",
    "Leverkusen": "2-1, 3-1, 2-2, 2-0, 3-0",
    "Dortmund": "3-1, 1-2, 2-0, 4-2, 1-3",
    "PSG": "3-0, 3-1, 2-1, 4-1, 1-1",
    "Diger (Manuel)": "1-1, 1-0, 2-1, 0-1, 1-1",
}


class MacAnalizApp(App):

    def build(self):
        ana = BoxLayout(orientation="vertical", padding=15, spacing=10)
        ana.add_widget(
            Label(
                text="MAC IHTIMAL ANALIZI",
                font_size="20sp",
                bold=True,
                size_hint_y=None,
                height=40,
                color=(0.22, 0.74, 0.97, 1),
            )
        )

        isimler = list(TAKIMLAR.keys())
        satir1 = BoxLayout(spacing=10, size_hint_y=None, height=45)
        self.ev_sec = Spinner(text="Galatasaray", values=isimler)
        self.dep_sec = Spinner(text="Fenerbahce", values=isimler)
        self.ev_sec.bind(text=self.ev_degisti)
        self.dep_sec.bind(text=self.dep_degisti)
        satir1.add_widget(self.ev_sec)
        satir1.add_widget(self.dep_sec)
        ana.add_widget(satir1)

        ana.add_widget(
            Label(
                text="Ev Son Maclar (Atilan-Yenen):",
                size_hint_y=None,
                height=22,
                font_size="13sp",
            )
        )
        self.ev_skor = TextInput(
            text=TAKIMLAR["Galatasaray"], multiline=False, size_hint_y=None, height=40
        )
        ana.add_widget(self.ev_skor)

        ana.add_widget(
            Label(
                text="Dep Son Maclar (Atilan-Yenen):",
                size_hint_y=None,
                height=22,
                font_size="13sp",
            )
        )
        self.dep_skor = TextInput(
            text=TAKIMLAR["Fenerbahce"], multiline=False, size_hint_y=None, height=40
        )
        ana.add_widget(self.dep_skor)

        satir2 = BoxLayout(spacing=10, size_hint_y=None, height=45)
        self.ev_eksik = Spinner(
            text="Ev: Tam Kadro", values=["Ev: Tam Kadro", "Ev: %10 Eksik", "Ev: %20 Eksik"]
        )
        self.dep_eksik = Spinner(
            text="Dep: Tam Kadro",
            values=["Dep: Tam Kadro", "Dep: %10 Eksik", "Dep: %20 Eksik"],
        )
        satir2.add_widget(self.ev_eksik)
        satir2.add_widget(self.dep_eksik)
        ana.add_widget(satir2)

        btn = Button(
            text="IHTIMALLERI HESAPLA",
            size_hint_y=None,
            height=50,
            background_color=(0.06, 0.72, 0.5, 1),
            bold=True,
        )
        btn.bind(on_press=self.hesapla)
        ana.add_widget(btn)

        self.sonuc = Label(
            text="Sonuclar burada gorunecek",
            font_size="16sp",
            bold=True,
            halign="center",
        )
        ana.add_widget(self.sonuc)
        return ana

    def ev_degisti(self, spinner, text):
        self.ev_skor.text = TAKIMLAR.get(text, "")

    def dep_degisti(self, spinner, text):
        self.dep_skor.text = TAKIMLAR.get(text, "")

    def ort_bul(self, metin):
        parcalar = [s.strip() for s in metin.split(",") if "-" in s]
        atilan, yenen, sayac = 0.0, 0.0, 0
        for p in parcalar:
            try:
                a, y = map(float, p.split("-"))
                atilan += a
                yenen += y
                sayac += 1
            except:
                pass
        return (atilan / sayac, yenen / sayac) if sayac > 0 else (1.2, 1.2)

    def pois(self, k, lam):
        return (math.pow(lam, k) * math.exp(-lam)) / math.factorial(k)

    def hesapla(self, instance):
        ea, ey = self.ort_bul(self.ev_skor.text)
        da, dy = self.ort_bul(self.dep_skor.text)
        ec = 0.9 if "%10" in self.ev_eksik.text else (0.8 if "%20" in self.ev_eksik.text else 1.0)
        dc = 0.9 if "%10" in self.dep_eksik.text else (0.8 if "%20" in self.dep_eksik.text else 1.0)

        eg = ((ea + dy) / 2.0) * 1.1 * ec
        dg = ((da + ey) / 2.0) * dc

        p1 = px = p2 = u25 = kg = 0.0
        for i in range(7):
            for j in range(7):
                o = self.pois(i, eg) * self.pois(j, dg)
                if i > j:
                    p1 += o
                elif i == j:
                    px += o
                else:
                    p2 += o
                if i + j > 2.5:
                    u25 += o
                if i > 0 and j > 0:
                    kg += o

        tot = p1 + px + p2
        self.sonuc.text = (
            f"MS 1: %{round(p1/tot*100)}   |   MS X: %{round(px/tot*100)}   |   MS 2: %{round(p2/tot*100)}\n\n"
            f"2.5 UST: %{round(u25*100)}   |   2.5 ALT: %{round((1-u25)*100)}   |   KG VAR: %{round(kg*100)}"
        )


if __name__ == "__main__":
    MacAnalizApp().run()
