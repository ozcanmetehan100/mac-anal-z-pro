
import math
import threading
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

Window.clearcolor = (0.035, 0.055, 0.10, 1)

LEAGUES = {
    "Türkiye Süper Lig": "tur.1",
    "İngiltere Premier Lig": "eng.1",
    "İngiltere Championship": "eng.2",
    "Almanya Bundesliga": "ger.1",
    "Almanya 2. Bundesliga": "ger.2",
    "İspanya La Liga": "esp.1",
    "İspanya La Liga 2": "esp.2",
    "İtalya Serie A": "ita.1",
    "İtalya Serie B": "ita.2",
    "Fransa Ligue 1": "fra.1",
    "Fransa Ligue 2": "fra.2",
    "Hollanda Eredivisie": "ned.1",
    "Portekiz Liga": "por.1",
    "ABD MLS": "usa.1",
    "Brezilya Serie A": "bra.1",
    "Arjantin Liga": "arg.1",
    "UEFA Şampiyonlar Ligi": "uefa.champions",
    "UEFA Avrupa Ligi": "uefa.europa",
}

def poisson(lam, goals):
    return math.exp(-lam) * lam ** goals / math.factorial(goals)

def analyze(home, away, hg, ag):
    matrix = []
    for h in range(9):
        row = []
        for a in range(9):
            row.append(poisson(hg, h) * poisson(ag, a))
        matrix.append(row)

    p1 = px = p2 = 0
    over25 = over35 = btts = 0
    bands = {"0-1": 0, "2-3": 0, "4-5": 0, "6+": 0}
    scores = []

    for h in range(9):
        for a in range(9):
            p = matrix[h][a]
            total = h + a

            if h > a:
                p1 += p
            elif h == a:
                px += p
            else:
                p2 += p

            if total >= 3:
                over25 += p
            if total >= 4:
                over35 += p
            if h > 0 and a > 0:
                btts += p

            if total <= 1:
                bands["0-1"] += p
            elif total <= 3:
                bands["2-3"] += p
            elif total <= 5:
                bands["4-5"] += p
            else:
                bands["6+"] += p

            scores.append((p, h, a))

    scores.sort(reverse=True)

    def line(name, p):
        return f"{name}: %{p*100:.1f}  |  Adil oran: {1/p:.2f}" if p > 0 else name

    result = [
        f"⚽ {home} - {away}",
        "",
        "━━ MAÇ SONUCU ━━",
        line("1", p1),
        line("X", px),
        line("2", p2),
        "",
        "━━ GOL TAHMİNLERİ ━━",
        line("2.5 ÜST", over25),
        line("3.5 ÜST", over35),
        line("KG VAR", btts),
        line("KG YOK", 1-btts),
        "",
        "━━ GOL ARALIĞI ━━",
    ]

    for name, p in bands.items():
        result.append(line(name, p))

    result += ["", "━━ EN OLASI SKORLAR ━━"]
    for p, h, a in scores[:6]:
        result.append(f"{h}-{a}  (%{p*100:.1f})")

    result += [
        "",
        "Not: Bunlar istatistiksel model tahminleridir.",
        "Kesin sonuç veya kazanç garantisi değildir."
    ]
    return "\n".join(result)


class MacAnalizApp(App):
    def build(self):
        self.title = "Mac Analiz Pro"

        root = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=9
        )

        title = Label(
            text="[b]⚽ MAC ANALİZ PRO[/b]",
            markup=True,
            font_size="25sp",
            size_hint_y=None,
            height=55,
            color=(0.1, 0.9, 0.65, 1)
        )
        root.add_widget(title)

        self.league = Spinner(
            text="Türkiye Süper Lig",
            values=list(LEAGUES.keys()),
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.league)

        self.home = TextInput(
            hint_text="Ev sahibi takım",
            multiline=False,
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.home)

        self.away = TextInput(
            hint_text="Deplasman takımı",
            multiline=False,
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.away)

        self.hg = TextInput(
            hint_text="Ev sahibinin maç başı attığı gol (örn. 1.6)",
            multiline=False,
            input_filter="float",
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.hg)

        self.ag = TextInput(
            hint_text="Deplasmanın maç başı attığı gol (örn. 1.2)",
            multiline=False,
            input_filter="float",
            size_hint_y=None,
            height=48
        )
        root.add_widget(self.ag)

        analyze_btn = Button(
            text="📊 MAÇI ANALİZ ET",
            size_hint_y=None,
            height=52,
            background_color=(0.05, 0.55, 0.38, 1)
        )
        analyze_btn.bind(on_press=self.run_analysis)
        root.add_widget(analyze_btn)

        load_btn = Button(
            text="🌐 LİGDEN MAÇLARI GETİR",
            size_hint_y=None,
            height=48,
            background_color=(0.12, 0.28, 0.55, 1)
        )
        load_btn.bind(on_press=self.load_matches)
        root.add_widget(load_btn)

        self.output = Label(
            text="Takımları ve gol ortalamalarını girerek analizi başlat.",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(1, 1, 1, 1),
            font_size="15sp"
        )
        self.output.bind(
            texture_size=lambda obj, size:
            setattr(obj, "height", size[1] + 20)
        )
        self.output.text_size = (Window.width - 45, None)

        scroll = ScrollView()
        scroll.add_widget(self.output)
        root.add_widget(scroll)

        return root

    def run_analysis(self, instance):
        try:
            home = self.home.text.strip()
            away = self.away.text.strip()
            hg = float(self.hg.text)
            ag = float(self.ag.text)

            if not home or not away:
                raise ValueError()

            if hg < 0 or ag < 0 or hg > 8 or ag > 8:
                raise ValueError()

            self.output.text = analyze(home, away, hg, ag)

        except ValueError:
            self.output.text = (
                "Lütfen iki takımın adını ve geçerli gol "
                "ortalamalarını gir. Örnek: 1.6 ve 1.2"
            )

    def load_matches(self, instance):
        self.output.text = "Lig maçları aranıyor..."

        def worker():
            try:
                from datetime import datetime
                today = datetime.now().strftime("%Y%m%d")
                code = LEAGUES[self.league.text]

                url = (
                    "https://site.api.espn.com/apis/site/v2/"
                    f"sports/soccer/{code}/scoreboard"
                    f"?dates={today}&limit=100"
                )

                response = requests.get(
                    url,
                    timeout=15,
                    headers={"User-Agent": "Mozilla/5.0"}
                )
                response.raise_for_status()
                data = response.json()

                events = data.get("events", [])
                lines = ["🌐 LİG MAÇLARI", ""]

                if not events:
                    lines.append(
                        "Bugün için maç bulunamadı veya bu lig "
                        "veri sağlayıcısında desteklenmiyor."
                    )

                for event in events:
                    name = event.get("name", "Maç")
                    lines.append("⚽ " + name)

                Clock.schedule_once(
                    lambda dt: setattr(
                        self.output, "text", "\n".join(lines)
                    )
                )

            except Exception as e:
                Clock.schedule_once(
                    lambda dt: setattr(
                        self.output,
                        "text",
                        "Maç verisi alınamadı.\n"
                        "İnternet bağlantını kontrol et.\n"
                        "Hata: " + str(e)
                    )
                )

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    MacAnalizApp().run()
