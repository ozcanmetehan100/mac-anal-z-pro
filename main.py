import math
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window

Window.clearcolor = (0.08, 0.10, 0.13, 1)


def poisson_pmf(k: int, lam: float) -> float:
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return (math.exp(-lam) * (lam ** k)) / math.factorial(k)


def oran_hesapla(olasilik: float) -> str:
    if olasilik <= 0.005:
        return "-"
    return f"{1.0 / olasilik:.2f}"


def bolum_analizi(ev_xg: float, dep_xg: float, max_gol: int = 8) -> dict:
    ev_probs = [poisson_pmf(i, ev_xg) for i in range(max_gol + 1)]
    dep_probs = [poisson_pmf(j, dep_xg) for j in range(max_gol + 1)]

    ms1 = msx = ms2 = 0.0
    ust_15 = ust_25 = ust_35 = kg_var = 0.0
    skorlar = []

    for i in range(max_gol + 1):
        for j in range(max_gol + 1):
            p = ev_probs[i] * dep_probs[j]
            skorlar.append((p, f"{i}-{j}"))

            if i > j:
                ms1 += p
            elif i == j:
                msx += p
            else:
                ms2 += p

            toplam_gol = i + j
            if toplam_gol > 1:
                ust_15 += p
            if toplam_gol > 2:
                ust_25 += p
            if toplam_gol > 3:
                ust_35 += p
            if i >= 1 and j >= 1:
                kg_var += p

    skorlar.sort(key=lambda item: item[0], reverse=True)

    return {
        "ms1": ms1,
        "msx": msx,
        "ms2": ms2,
        "cs_1x": ms1 + msx,
        "cs_x2": msx + ms2,
        "cs_12": ms1 + ms2,
        "ust_15": ust_15,
        "alt_15": max(0.0, 1.0 - ust_15),
        "ust_25": ust_25,
        "alt_25": max(0.0, 1.0 - ust_25),
        "ust_35": ust_35,
        "alt_35": max(0.0, 1.0 - ust_35),
        "kg_var": kg_var,
        "kg_yok": max(0.0, 1.0 - kg_var),
        "top_skorlar": skorlar[:3],
    }


def tam_mac_analizi(ev_xg: float, dep_xg: float) -> dict:
    ms = bolum_analizi(ev_xg, dep_xg)
    iy = bolum_analizi(ev_xg * 0.45, dep_xg * 0.45, max_gol=5)

    iy_ms = {
        "1/1": iy["ms1"] * ms["ms1"],
        "X/1": iy["msx"] * ms["ms1"],
        "2/1": iy["ms2"] * ms["ms1"],
        "X/X": iy["msx"] * ms["msx"],
        "1/X": iy["ms1"] * ms["msx"],
        "2/X": iy["ms2"] * ms["msx"],
        "2/2": iy["ms2"] * ms["ms2"],
        "X/2": iy["msx"] * ms["ms2"],
        "1/2": iy["ms1"] * ms["ms2"],
    }
    top_iy_ms = sorted(iy_ms.items(), key=lambda x: x[1], reverse=True)[:3]

    return {"ms": ms, "iy": iy, "top_iy_ms": top_iy_ms}


class IddaaAnalizPaneli(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=14, spacing=10, **kwargs)

        baslik = Label(
            text="POISSON İDDAA ANALİZ MOTORU",
            font_size="19sp",
            bold=True,
            size_hint_y=None,
            height=40,
            color=(0.20, 0.85, 0.55, 1),
        )
        self.add_widget(baslik)

        giris_grid = GridLayout(cols=2, spacing=8, size_hint_y=None, height=205)

        self.ev_adi = TextInput(
            text="Ev Sahibi",
            hint_text="Ev Sahibi Takım",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.dep_adi = TextInput(
            text="Deplasman",
            hint_text="Deplasman Takım",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.ev_xg = TextInput(
            text="1.65",
            hint_text="Ev Beklenen Gol (xG)",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.dep_xg = TextInput(
            text="1.15",
            hint_text="Dep. Beklenen Gol (xG)",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.secilen_oran = TextInput(
            text="1.85",
            hint_text="Kupon Oranı (örn: 1.85)",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.bahis_tutar = TextInput(
            text="100",
            hint_text="Bahis Tutarı (TL)",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )

        for widget in [
            self.ev_adi,
            self.dep_adi,
            self.ev_xg,
            self.dep_xg,
            self.secilen_oran,
            self.bahis_tutar,
        ]:
            giris_grid.add_widget(widget)

        self.add_widget(giris_grid)

        hesapla_btn = Button(
            text="ANALİZİ VE KUPONU HESAPLA",
            font_size="15sp",
            bold=True,
            size_hint_y=None,
            height=48,
            background_normal="",
            background_color=(0.13, 0.65, 0.38, 1),
        )
        hesapla_btn.bind(on_press=self.hesapla)
        self.add_widget(hesapla_btn)

        scroll = ScrollView()
        self.sonuc_label = Label(
            text="Takımlar, xG ve kupon bilgilerini girip ANALİZİ VE KUPONU HESAPLA butonuna bas.",
            font_size="14sp",
            halign="left",
            valign="top",
            text_size=(Window.width - 28, None),
            size_hint_y=None,
            color=(0.92, 0.94, 0.97, 1),
        )
        self.sonuc_label.bind(texture_size=self.sonuc_label.setter("size"))
        self.sonuc_label.bind(
            width=lambda instance, value: instance.setter("text_size")(instance, (value, None))
        )
        scroll.add_widget(self.sonuc_label)
        self.add_widget(scroll)

    def _sayi_oku(self, text_input: TextInput, varsayilan: float) -> float:
        ham = text_input.text.strip().replace(",", ".")
        if not ham:
            return varsayilan
        val = float(ham)
        if val < 0:
            raise ValueError
        return val

    def hesapla(self, _instance):
        try:
            ev_val = self._sayi_oku(self.ev_xg, 0.0)
            dep_val = self._sayi_oku(self.dep_xg, 0.0)
            oran_val = self._sayi_oku(self.secilen_oran, 0.0)
            tutar_val = self._sayi_oku(self.bahis_tutar, 0.0)
        except ValueError:
            self.sonuc_label.text = (
                "Hata: Negatif olmayan geçerli sayılar gir (örnek: xG 1.65, oran 1.85, tutar 100)."
            )
            return

        analiz = tam_mac_analizi(ev_val, dep_val)
        ms = analiz["ms"]
        iy = analiz["iy"]

        ev_t = self.ev_adi.text.strip() or "Ev Sahibi"
        dep_t = self.dep_adi.text.strip() or "Deplasman"

        skor_satirlari = "\n".join(
            [f"  • {skor}: %{p * 100:.1f}" for p, skor in ms["top_skorlar"]]
        )
        iy_ms_satirlari = "\n".join(
            [
                f"  • {kod}: %{p * 100:.1f}  |  Adil Oran: {oran_hesapla(p)}"
                for kod, p in analiz["top_iy_ms"]
            ]
        )

        if oran_val > 0 and tutar_val > 0:
            tahmini_getiri = oran_val * tutar_val
            net_kar = tahmini_getiri - tutar_val
            zimni_olasilik = (1.0 / oran_val) * 100.0
            kupon_blogu = (
                f"KUPON HESABI\n"
                f"  • Seçilen Oran: {oran_val:.2f} (Zımni Olasılık: %{zimni_olasilik:.1f})\n"
                f"  • Bahis Tutarı: {tutar_val:.2f} TL\n"
                f"  • Tahmini Getiri: {tahmini_getiri:.2f} TL\n"
                f"  • Net Kazanç: +{net_kar:.2f} TL\n"
            )
        else:
            kupon_blogu = "KUPON HESABI: Oran ve tutar girildiğinde kazanç hesaplanır.\n"

        self.sonuc_label.text = (
            f"{ev_t} vs {dep_t}  (MS xG: {ev_val:.2f} - {dep_val:.2f})\n"
            f"--------------------------------------------\n"
            f"{kupon_blogu}\n"
            f"MAÇ SONUCU (MS)\n"
            f"  • 1 ({ev_t}): %{ms['ms1']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['ms1'])}\n"
            f"  • X (Berabere): %{ms['msx']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['msx'])}\n"
            f"  • 2 ({dep_t}): %{ms['ms2']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['ms2'])}\n\n"
            f"ÇİFTE ŞANS\n"
            f"  • 1-X: %{ms['cs_1x']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['cs_1x'])}\n"
            f"  • X-2: %{ms['cs_x2']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['cs_x2'])}\n"
            f"  • 1-2: %{ms['cs_12']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['cs_12'])}\n\n"
            f"GOL ÜST / ALT\n"
            f"  • 1.5 Üst: %{ms['ust_15']*100:.1f} ({oran_hesapla(ms['ust_15'])})  |  1.5 Alt: %{ms['alt_15']*100:.1f} ({oran_hesapla(ms['alt_15'])})\n"
            f"  • 2.5 Üst: %{ms['ust_25']*100:.1f} ({oran_hesapla(ms['ust_25'])})  |  2.5 Alt: %{ms['alt_25']*100:.1f} ({oran_hesapla(ms['alt_25'])})\n"
            f"  • 3.5 Üst: %{ms['ust_35']*100:.1f} ({oran_hesapla(ms['ust_35'])})  |  3.5 Alt: %{ms['alt_35']*100:.1f} ({oran_hesapla(ms['alt_35'])})\n\n"
            f"KARŞILIKLI GOL (KG)\n"
            f"  • KG Var: %{ms['kg_var']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['kg_var'])}\n"
            f"  • KG Yok: %{ms['kg_yok']*100:.1f}  |  Adil Oran: {oran_hesapla(ms['kg_yok'])}\n\n"
            f"İLK YARI (İY) & EN OLASI İY/MS\n"
            f"  • İY 1.5 Üst: %{iy['ust_15']*100:.1f}  |  İY KG Var: %{iy['kg_var']*100:.1f}\n"
            f"{iy_ms_satirlari}\n\n"
            f"EN OLASI MS SKORLAR\n"
            f"{skor_satirlari}"
        )


class IddaaProgramiApp(App):
    def build(self):
        self.title = "İddaa Analiz"
        return IddaaAnalizPaneli()


if __name__ == "__main__":
    IddaaProgramiApp().run()
