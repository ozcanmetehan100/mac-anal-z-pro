import datetime
import requests
import flet as ft

API_KEY = "dfbfbd4074e54dc2973b261759c15e1a"
BASE_URL = "https://api-sports.io"

def bulten_view(page: ft.Page, mac_sec_callback):
    liste = ft.ListView(expand=True, spacing=10)
    durum = ft.Text("Günün bülteni yükleniyor...", color="amber")

    def bulten_yukle(e=None):
        liste.controls.clear()
        durum.value = "Tüm ligler taranıyor..."
        page.update()

        bugun = datetime.date.today().strftime("%Y-%m-%d")
        headers = {'x-apisports-key': API_KEY}
        try:
            r = requests.get(f"{BASE_URL}/fixtures", headers=headers, params={'date': bugun}, timeout=12).json()
            maclar = r.get('response', [])

            if not maclar:
                durum.value = "Bugün için maç bulunamadı veya API limiti doldu."
                page.update()
                return

            durum.value = f"📅 {bugun} Bülteni (Analiz için maça dokun)"
            for m in maclar[:50]:
                lig = f"{m['league']['country']} - {m['league']['name']}"
                ev = m['teams']['home']['name']
                dep = m['teams']['away']['name']
                saat = m['fixture']['date'][11:16]

                kart = ft.Container(
                    padding=12,
                    bgcolor="#1E1E1E",
                    border_radius=8,
                    on_click=lambda _, e_ad=ev, d_ad=dep: mac_sec_callback(e_ad, d_ad),
                    content=ft.Column([
                        ft.Text(f"🏆 {lig}  |  🕒 {saat}", size=11, color="green"),
                        ft.Text(f"{ev}  vs  {dep}", size=15, weight="bold"),
                        ft.Text("👉 3.5 A/Ü • İY/MS • İYS • TGA Analizi için dokun", size=11, color="grey")
                    ], spacing=4)
                )
                liste.controls.append(kart)
        except Exception as err:
            durum.value = f"Bağlantı hatası: {err}"
        page.update()

    bulten_yukle()

    return ft.Column([
        ft.Row([
            ft.Text("İDDAA PROGRAMI (TÜM LİGLER)", size=18, weight="bold", color="green"),
            ft.IconButton(icon=ft.icons.REFRESH, on_click=bulten_yukle)
        ], alignment="spaceBetween"),
        durum,
        liste
    ], expand=True)
