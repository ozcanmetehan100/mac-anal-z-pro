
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


def son_10_mac_ozet(
    takim_adi: str,
    g: int,
    b: int,
    m: int,
    atilan: int,
    yenilen: int,
    ust25_adet: int,
    kg_adet: int,
) -> dict:
    mac_sayisi = g + b + m
    if mac_sayisi <= 0:
        mac_sayisi = 10

    form_puani = g * 3 + b
    maks_puan = mac_sayisi * 3
    form_yuzde = (form_puani / maks_puan) * 100.0 if maks_puan > 0 else 0.0

    ort_atilan = atilan / mac_sayisi
    ort_yenilen = yenilen / mac_sayisi
    ust25_oran = (ust25_adet / mac_sayisi) * 100.0
    kg_oran = (kg_adet / mac_sayisi) * 100.0

    return {
        "takim": takim_adi,
        "mac_sayisi": mac_sayisi,
        "g": g,
        "b": b,
        "m": m,
        "form_puani": form_puani,
        "maks_puan": maks_puan,
        "form_yuzde": form_yuzde,
        "ort_atilan": ort_atilan,
        "ort_yenilen": ort_yenilen,
        "ust25_oran": ust25_oran,
        "kg_oran": kg_oran,
    }


class IddaaAnalizPaneli(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=12, spacing=8, **kwargs)

        baslik = Label(
            text="POISSON + SON 10 MAÇ ANALİZİ",
            font_size="18sp",
            bold=True,
            size_hint_y=None,
            height=36,
            color=(0.20, 0.85, 0.55, 1),
        )
        self.add_widget(baslik)

        giris_alani = ScrollView(size_hint_y=None, height=250)
        giris_kutu = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        giris_kutu.bind(minimum_height=giris_kutu.setter("height"))

        # Maç ve kupon girdileri
        mac_grid = GridLayout(cols=2, spacing=6, size_hint_y=None, height=112)
        self.ev_adi = TextInput(
            text="Ev Sahibi",
            hint_text="Ev Sahibi",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.dep_adi = TextInput(
            text="Deplasman",
            hint_text="Deplasman",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.ev_xg = TextInput(
            text="1.65",
            hint_text="Ev xG",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.dep_xg = TextInput(
            text="1.15",
            hint_text="Dep xG",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.secilen_oran = TextInput(
            text="1.85",
            hint_text="Kupon Oranı",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.bahis_tutar = TextInput(
            text="100",
            hint_text="Bahis (TL)",
            input_filter="float",
            multiline=False,
            background_color=(0.15, 0.18, 0.23, 1),
            foreground_color=(1, 1, 1, 1),
        )
        for w in [
            self.ev_adi,
            self.dep_adi,
            self.ev_xg,
            self.dep_xg,
            self.secilen_oran,
            self.bahis_tutar,
        ]:
            mac_grid.add_widget(w)
        giris_kutu.add_widget(mac_grid)

        # Son 10 maç girdileri (Ev ve Deplasman)
        s10_baslik = Label(
            text="Son 10 Maç Verileri (G, B, M, Atılan, Yenilen, 2.5 Üst, KG Var)",
            font_size="12sp",
            bold=True,
            halign="left",
            size_hint_y=None,
            height=22,
            color=(0.65, 0.85, 1, 1),
        )
        giris_kutu.add_widget(s10_baslik)

        s10_grid = GridLayout(cols=7, spacing=4, size_hint_y=None, height=74)
        s10_grid.add_widget(Label(text="G", font_size="12sp"))
        s10_grid.add_widget(Label(text="B", font_size="12sp"))
        s10_grid.add_widget(Label(text="M", font_size="12sp"))
        s10_grid.add_widget(Label(text="Atıl", font_size="12sp"))
        s10_grid.add_widget(Label(text="Yen", font_size="12sp"))
        s10_grid.add_widget(Label(text="2.5Ü", font_size="12sp"))
        s10_grid.add_widget(Label(text="KG", font_size="12sp"))

        self.ev_g = TextInput(text="5", input_filter="int", multiline=False)
        self.ev_b = TextInput(text="3", input_filter="int", multiline=False)
        self.ev_m = TextInput(text="2", input_filter="int", multiline=False)
        self.ev_at = TextInput(text="16", input_filter="int", multiline=False)
        self.ev_ye = TextInput(text="10", input_filter="int", multiline=False)
        self.ev_u25 = TextInput(text="6", input_filter="int", multiline=False)
        self.ev_kg = TextInput(text="6", input_filter="int", multiline=False)

        self.dep_g = TextInput(text="4", input_filter="int", multiline=False)
        self.dep_b = TextInput(text="2", input_filter="int", multiline=False)
        self.dep_m = TextInput(text="4", input_filter="int", multiline=False)
        self.dep_at = TextInput(text="12", input_filter="int", multiline=False)
        self.dep_ye = TextInput(text="13", input_filter="int", multiline=False)
        self.dep_u25 = TextInput(text="5", input_filter="int", multiline=False)
        self.dep_kg = TextInput(text="5", input_filter="int", multiline=False)

        for w in [
            self.ev_g,
            self.ev_b,
            self.ev_m,
            self.ev_at,
            self.ev_ye,
            self.ev_u25,
            self.ev_kg,
            self.dep_g,
            self.dep_b,
            self.dep_m,
            self.dep_at,
            self.dep_ye,
            self.dep_u25,
            self.dep_kg,
        ]:
            s10_grid.add_widget(w)

        giris_kutu.add_widget(s10_grid)
        giris_alani.add_widget(giris_kutu)
        self.add_widget(giris_alani)

        hesapla_btn = Button(
            text="ANALİZİ VE SON 10 MAÇI HESAPLA",
            font_size="14sp",
            bold=True,
            size_hint_y=None,
            height=44,
            background_normal="",
            background_color=(0.13, 0.65, 0.38, 1),
        )
        hesapla_btn.bind(on_press=self.hesapla)
        self.add_widget(hesapla_btn)

        scroll = ScrollView()
        self.sonuc_label = Label(
            text="xG, kupon ve son 10 maç verilerini girip ANALİZİ VE SON 10 MAÇI HESAPLA butonuna bas.",
            font_size="13.5sp",
            halign="left",
            valign="top",
            text_size=(Window.width - 24, None),
            size_hint_y=None,
            color=(0.92, 0.94, 0.97, 1),
        )
        self.sonuc_label.bind(texture_size=self.sonuc_label.setter("size"))
        self.sonuc_label.bind(
            width=lambda instance, value: instance.setter("text_size")(instance, (value, None))
        )
        scroll.add_widget(self.sonuc_label)
        self.add_widget(scroll)

    def _float_oku(self, text_input: TextInput, varsayilan: float = 0.0) -> float:
        ham = text_input.text.strip().replace(",", ".")
        if not ham:
            return varsayilan
        val = float(ham)
        if val < 0:
            raise ValueError
        return val

    def _int_oku(self, text_input: TextInput, varsayilan: int = 0) -> int:
        ham = text_input.text.strip()
        if not ham:
            return varsayilan
        val = int(ham)
        if val < 0:
            raise ValueError
        return val

    def hesapla(self, _instance):
        try:
            ev_val = self._float_oku(self.ev_xg, 0.0)
            dep_val = self._float_oku(self.dep_xg, 0.0)
            oran_val = self._float_oku(self.secilen_oran, 0.0)
            tutar_val = self._float_oku(self.bahis_tutar, 0.0)

            ev_s10 = son_10_mac_ozet(
                self.ev_adi.text.strip() or "Ev Sahibi",
                self._int_oku(self.ev_g),
                self._int_oku(self.ev_b),
                self._int_oku(self.ev_m),
                self._int_oku(self.ev_at),
                self._int_oku(self.ev_ye),
                self._int_oku(self.ev_u25),
                self._int_oku(self.ev_kg),
            )
            dep_s10 = son_10_mac_ozet(
                self.dep_adi.text.strip() or "Deplasman",
                self._int_oku(self.dep_g),
                self._int_oku(self.dep_b),
                self._int_oku(self.dep_m),
                self._int_oku(self.dep_at),
                self._int_oku(self.dep_ye),
                self._int_oku(self.dep_u25),
                self._int_oku(self.dep_kg),
            )
        except ValueError:
            self.sonuc_label.text = "Hata: Tüm sayısal alanlara negatif olmayan geçerli değerler gir."
            return

        analiz = tam_mac_analizi(ev_val, dep_val)
        ms = analiz["ms"]
        iy = analiz["iy"]

        ev_t = ev_s10["takim"]
        dep_t = dep_s10["takim"]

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
                f"  • Bahis Tutarı: {tutar_val:.2f} TL | Getiri: {tahmini_getiri:.2f} TL | Net: +{net_kar:.2f} TL\n"
            )
        else:
            kupon_blogu = "KUPON HESABI: Oran ve tutar girildiğinde kazanç hesaplanır.\n"

        s10_blogu = (
            f"SON {ev_s10['mac_sayisi']} MAÇ ANALİZİ ({ev_t})\n"
            f"  • Form: {ev_s10['g']}G-{ev_s10['b']}B-{ev_s10['m']}M ({ev_s10['form_puani']}/{ev_s10['maks_puan']} puan, %{ev_s10['form_yuzde']:.0f})\n"
            f"  • Gol Ort: Atılan {ev_s10['ort_atilan']:.2f} | Yenilen {ev_s10['ort_yenilen']:.2f}\n"
            f"  • 2.5 Üst: %{ev_s10['ust25_oran']:.0f} | KG Var: %{ev_s10['kg_oran']:.0f}\n\n"
            f"SON {dep_s10['mac_sayisi']} MAÇ ANALİZİ ({dep_t})\n"
            f"  • Form: {dep_s10['g']}G-{dep_s10['b']}B-{dep_s10['m']}M ({dep_s10['form_puani']}/{dep_s10['maks_puan']} puan, %{dep_s10['form_yuzde']:.0f})\n"
            f"  • Gol Ort: Atılan {dep_s10['ort_atilan']:.2f} | Yenilen {dep_s10['ort_yenilen']:.2f}\n"
            f"  • 2.5 Üst: %{dep_s10['ust25_oran']:.0f} | KG Var: %{dep_s10['kg_oran']:.0f}\n"
        )

        self.sonuc_label.text = (
            f"{ev_t} vs {dep_t}  (MS xG: {ev_val:.2f} - {dep_val:.2f})\n"
            f"--------------------------------------------\n"
            f"{kupon_blogu}\n"
            f"{s10_blogu}\n"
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
