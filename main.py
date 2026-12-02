import math
import requests
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

Window.clearcolor = (0.1, 0.12, 0.15, 1)

# Sizin API Anahtarınız
API_KEY = "dfbfbd4074e54dc2973b261759c15e1a"

class MacAnalizApp(App):
    def build(self):
        self.title = "Maç Analiz Pro"
        ana_duzen = BoxLayout(orientation='vertical', padding=20, spacing=15)

        baslik = Label(
            text="TÜM LİGLER SON 10 MAÇ ANALİZİ",
            font_size='20sp',
            bold=True,
            size_hint=(1, 0.1),
            color=(0.2, 0.8, 0.4, 1)
        )
        ana_duzen.add_widget(baslik)

        self.ev_input = TextInput(
            hint_text="Ev Sahibi Takım (Örn: Galatasaray)",
            multiline=False,
            size_hint=(1, 0.08),
            padding=[10, 10]
        )
        ana_duzen.add_widget(self.ev_input)

        self.dep_input = TextInput(
            hint_text="Deplasman Takımı (Örn: Fenerbahce)",
            multiline=False,
            size_hint=(1, 0.08),
            padding=[10, 10]
        )
        ana_duzen.add_widget(self.dep_input)

        analiz_buton = Button(
            text="ANALİZ ET VE TAHMİN ÜRET",
            size_hint=(1, 0.1),
            background_color=(0.15, 0.6, 0.3, 1),
            bold=True
        )
        analiz_buton.bind(on_press=self.analizi_baslat)
        ana_duzen.add_widget(analiz_buton)

        scroll = ScrollView(size_hint=(1, 0.64))
        self.sonuc_label = Label(
            text="Takım isimlerini girip butona basın...",
            font_size='15sp',
            size_hint_y=None,
            halign="left",
            valign="top"
        )
        self.sonuc_label.bind(texture_size=self.sonuc_label.setter('size'))
        scroll.add_widget(self.sonuc_label)
        ana_duzen.add_widget(scroll)

        return ana_duzen

    def poisson(self, k, lamb):
        return (lamb ** k * math.exp(-lamb)) / math.factorial(k)

    def veri_cek_api_football(self, ev_ad, dep_ad):
        url = "https://api-sports.io"
        headers = {'x-apisports-key': API_KEY}

        def get_id(ad):
            r = requests.get(f"{url}/teams", headers=headers, params={'search': ad}, timeout=10).json()
            if r.get('response'):
                return r['response'][0]['team']['id']
            return None

        ev_id = get_id(ev_ad)
        dep_id = get_id(dep_ad)
        if not ev_id or not dep_id:
            return None

        def get_stats(tid):
            r = requests.get(f"{url}/fixtures", headers=headers, params={'team': tid, 'last': 10}, timeout=10).json()
            maclar = r.get('response', [])
            at_ms, ye_ms, at_iy, ye_iy, sayac = 0, 0, 0, 0, 0
            for m in maclar:
                if m['fixture']['status']['short'] != 'FT':
                    continue
                ev_mi = (m['teams']['home']['id'] == tid)
                ms_e = m['goals']['home'] or 0
                ms_d = m['goals']['away'] or 0
                iy_e = m['score']['halftime']['home'] or 0
                iy_d = m['score']['halftime']['away'] or 0
                if ev_mi:
                    at_ms += ms_e; ye_ms += ms_d
                    at_iy += iy_e; ye_iy += iy_d
                else:
                    at_ms += ms_d; ye_ms += ms_e
                    at_iy += iy_d; ye_iy += iy_e
                sayac += 1
            if sayac == 0:
                return 1.2, 1.2, 0.5, 0.5
            return at_ms/sayac, ye_ms/sayac, at_iy/sayac, ye_iy/sayac

        return get_stats(ev_id), get_stats(dep_id)

    def veri_cek_football_data(self, ev_ad, dep_ad):
        url = "https://football-data.org"
        headers = {'X-Auth-Token': API_KEY}
        r = requests.get(f"{url}/matches", headers=headers, params={'status': 'FINISHED', 'limit': 100}, timeout=10).json()
        if 'matches' not in r:
            return None

        def get_stats(ad):
            ad_kucuk = ad.lower()
            at_ms, ye_ms, at_iy, ye_iy, sayac = 0, 0, 0, 0, 0
            for m in r['matches']:
                h_name = m['homeTeam']['name'].lower()
                a_name = m['awayTeam']['name'].lower()
                if ad_kucuk in h_name or ad_kucuk in a_name:
                    ev_mi = (ad_kucuk in h_name)
                    ms_e = m['score']['fullTime']['home'] or 0
                    ms_d = m['score']['fullTime']['away'] or 0
                    iy_e = m['score']['halfTime']['home'] or 0
                    iy_d = m['score']['halfTime']['away'] or 0
                    if ev_mi:
                        at_ms += ms_e; ye_ms += ms_d
                        at_iy += iy_e; ye_iy += iy_d
                    else:
                        at_ms += ms_d; ye_ms += ms_e
                        at_iy += iy_d; ye_iy += iy_e
                    sayac += 1
                    if sayac == 10:
                        break
            if sayac == 0:
                return 1.2, 1.2, 0.5, 0.5
            return at_ms/sayac, ye_ms/sayac, at_iy/sayac, ye_iy/sayac

        return get_stats(ev_ad), get_stats(dep_ad)

    def analizi_baslat(self, instance):
        ev_ad = self.ev_input.text.strip()
        dep_ad = self.dep_input.text.strip()

        if not ev_ad or not dep_ad:
            self.sonuc_label.text = "Lütfen her iki takımın adını da girin."
            return

        self.sonuc_label.text = "Veriler çekiliyor ve hesaplanıyor..."

        try:
            sonuc = self.veri_cek_api_football(ev_ad, dep_ad)
            if not sonuc:
                sonuc = self.veri_cek_football_data(ev_ad, dep_ad)

            if not sonuc:
                self.sonuc_label.text = "Takımlar bulunamadı veya API kotası/servisi yanıt vermedi."
                return

            (ev_at_ms, ev_ye_ms, ev_at_iy, ev_ye_iy), (dep_at_ms, dep_ye_ms, dep_at_iy, dep_ye_iy) = sonuc

            beklenen_ev_ms = (ev_at_ms + dep_ye_ms) / 2
            beklenen_dep_ms = (dep_at_ms + ev_ye_ms) / 2
            beklenen_ev_iy = (ev_at_iy + dep_ye_iy) / 2
            beklenen_dep_iy = (dep_at_iy + ev_ye_iy) / 2

            ust_35, kg_var = 0, 0
            gol_0_1, gol_2_3, gol_4_5, gol_6_arti = 0, 0, 0, 0
            ms1, ms0, ms2 = 0, 0, 0

            for i in range(7):
                for j in range(7):
                    olasilik = self.poisson(i, beklenen_ev_ms) * self.poisson(j, beklenen_dep_ms)
                    toplam = i + j
                    if toplam > 3.5: ust_35 += olasilik
                    if i > 0 and j > 0: kg_var += olasilik
                    if toplam <= 1: gol_0_1 += olasilik
                    elif toplam <= 3: gol_2_3 += olasilik
                    elif toplam <= 5: gol_4_5 += olasilik
                    else: gol_6_arti += olasilik

                    if i > j: ms1 += olasilik
                    elif i == j: ms0 += olasilik
                    else: ms2 += olasilik

            iy1, iy0, iy2 = 0, 0, 0
            for i in range(5):
                for j in range(5):
                    olasilik_iy = self.poisson(i, beklenen_ev_iy) * self.poisson(j, beklenen_dep_iy)
                    if i > j: iy1 += olasilik_iy
                    elif i == j: iy0 += olasilik_iy
                    else: iy2 += olasilik_iy

            iy_tahmin = max([("İY 1", iy1), ("İY 0", iy0), ("İY 2", iy2)], key=lambda x: x[1])
            ms_tahmin = max([("MS 1", ms1), ("MS 0", ms0), ("MS 2", ms2)], key=lambda x: x[1])
            gol_araligi = max([
                ("0-1 Gol", gol_0_1),
                ("2-3 Gol", gol_2_3),
                ("4-5 Gol", gol_4_5),
                ("6+ Gol", gol_6_arti)
            ], key=lambda x: x[1])

            cikti = (
                f"--- {ev_ad.upper()} vs {dep_ad.upper()} ---\n"
                f"(Son 10 Maç Ortalamalarına Göre)\n\n"
                f"• 3.5 Üst: %{ust_35*100:.1f}  |  3.5 Alt: %{(1-ust_35)*100:.1f}\n"
                f"• KG Var: %{kg_var*100:.1f}   |  KG Yok: %{(1-kg_var)*100:.1f}\n"
                f"• İY Sonucu Tahmini: {iy_tahmin[0]} (%{iy_tahmin[1]*100:.1f})\n"
                f"• İY / MS Kombinasyonu: {iy_tahmin[0].split()[1]}/{ms_tahmin[0].split()[1]}\n"
                f"• Toplam Gol Aralığı: {gol_araligi[0]} (%{gol_araligi[1]*100:.1f})\n\n"
                f"Beklenen Gol (xG): Ev {beklenen_ev_ms:.2f} - Dep {beklenen_dep_ms:.2f}"
            )
            self.sonuc_label.text = cikti

        except Exception as e:
            self.sonuc_label.text = f"Bağlantı veya veri hatası: {str(e)}"

if __name__ == '__main__':
    MacAnalizApp().run()
