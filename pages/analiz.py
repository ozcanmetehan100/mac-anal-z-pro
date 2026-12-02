import math
import requests
import flet as ft

API_KEY = "dfbfbd4074e54dc2973b261759c15e1a"
BASE_URL = "https://v3.football.api-sports.io"

def poisson(k, lamb):
    return (lamb ** k * math.exp(-lamb)) / math.factorial(k)

def veri_cek(ev_ad, dep_ad):
    headers = {'x-apisports-key': API_KEY}

    def get_id(ad):
        r = requests.get(f"{BASE_URL}/teams", headers=headers, params={'search': ad}, timeout=10).json()
        return r['response'][0]['team']['id'] if r.get('response') else None

    ev_id, dep_id = get_id(ev_ad), get_id(dep_ad)
    if not ev_id or not dep_id:
        return None

    def get_stats(tid):
        r = requests.get(f"{BASE_URL}/fixtures", headers=headers, params={'team': tid, 'last': 10}, timeout=10).json()
        maclar = r.get('response', [])
        at_ms = ye_ms = at_iy = ye_iy = sayac = 0
        for m in maclar:
            if m['fixture']['status']['short'] != 'FT':
                continue
            ev_mi = (m['teams']['home']['id'] == tid)
            ms_e, ms_d = m['goals']['home'] or 0, m['goals']['away'] or 0
            iy_e, iy_d = m['score']['halftime']['home'] or 0, m['score']['halftime']['away'] or 0
            if ev_mi:
                at_ms += ms_e; ye_ms += ms_d; at_iy += iy_e; ye_iy += iy_d
            else:
                at_ms += ms_d; ye_ms += ms_e; at_iy += iy_d; ye_iy += iy_e
            sayac += 1
        return (at_ms/sayac, ye_ms/sayac, at_iy/sayac, ye_iy/sayac) if sayac else (1.2, 1.2, 0.5, 0.5)

    return get_stats(ev_id), get_stats(dep_id)

def analiz_view(page: ft.Page, secili_ev="", secili_dep=""):
    ev_input = ft.TextField(label="Ev Sahibi Takım", value=secili_ev, border_color="green")
    dep_input = ft.TextField(label="Deplasman Takımı", value=secili_dep, border_color="green")
    sonuc_kart = ft.Container(padding=15, bgcolor="#1E1E1E", border_radius=10, visible=False)
    yukleniyor = ft.ProgressRing(visible=False)

    def hesapla(e=None):
        ev, dep = ev_input.value.strip(), dep_input.value.strip()
        if not ev or not dep:
            return

        yukleniyor.visible = True
        sonuc_kart.visible = False
        page.update()

        try:
            veri = veri_cek(ev, dep)
            if not veri:
                sonuc_kart.content = ft.Text("❌ Takım bulunamadı veya günlük API limiti doldu.", color="red")
                sonuc_kart.visible = True
                yukleniyor.visible = False
                page.update()
                return

            (ev_at, ev_ye, ev_iy_at, ev_iy_ye), (dep_at, dep_ye, dep_iy_at, dep_iy_ye) = veri
            b_ev, b_dep = (ev_at + dep_ye) / 2, (dep_at + ev_ye) / 2
            b_ev_iy, b_dep_iy = (ev_iy_at + dep_iy_ye) / 2, (dep_iy_at + ev_iy_ye) / 2

            ust_35 = kg_var = g01 = g23 = g45 = g6 = ms1 = ms0 = ms2 = 0
            for i in range(7):
                for j in range(7):
                    p = poisson(i, b_ev) * poisson(j, b_dep)
                    t = i + j
                    if t > 3.5: ust_35 += p
                    if i > 0 and j > 0: kg_var += p
                    if t <= 1: g01 += p
                    elif t <= 3: g23 += p
                    elif t <= 5: g45 += p
                    else: g6 += p
                    if i > j: ms1 += p
                    elif i == j: ms0 += p
                    else: ms2 += p

            iy1 = iy0 = iy2 = 0
            for i in range(5):
                for j in range(5):
                    p_iy = poisson(i, b_ev_iy) * poisson(j, b_dep_iy)
                    if i > j: iy1 += p_iy
                    elif i == j: iy0 += p_iy
                    else: iy2 += p_iy

            iy_t = max([("İY 1", iy1), ("İY 0", iy0), ("İY 2", iy2)], key=lambda x: x[1])
            ms_t = max([("MS 1", ms1), ("MS 0", ms0), ("MS 2", ms2)], key=lambda x: x[1])
            gol_a = max([("0-1 Gol", g01), ("2-3 Gol", g23), ("4-5 Gol", g45), ("6+ Gol", g6)], key=lambda x: x[1])

            sonuc_kart.content = ft.Column([
                ft.Text(f"📊 {ev.upper()} vs {dep.upper()}", size=18, weight="bold", color="green"),
                ft.Divider(),
                ft.Text(f"⚽ 3.5 Üst: %{ust_35*100:.1f}   |   3.5 Alt: %{(1-ust_35)*100:.1f}", size=15),
                ft.Text(f"🥅 KG Var: %{kg_var*100:.1f}    |   KG Yok: %{(1-kg_var)*100:.1f}", size=15),
                ft.Text(f"⏱️ İYS (İlk Yarı): {iy_t[0]} (%{iy_t[1]*100:.1f})", size=15),
                ft.Text(f"🔄 İY / MS Tahmini: {iy_t[0].split()[1]}/{ms_t[0].split()[1]}", size=15, weight="bold", color="amber"),
                ft.Text(f"🎯 Toplam Gol Aralığı: {gol_a[0]} (%{gol_a[1]*100:.1f})", size=15),
                ft.Text(f"📈 Beklenen Gol (xG): {b_ev:.2f} - {b_dep:.2f}", size=13, color="grey"),
            ], spacing=8)
            sonuc_kart.visible = True
        except Exception as err:
            sonuc_kart.content = ft.Text(f"Hata: {err}", color="red")
            sonuc_kart.visible = True

        yukleniyor.visible = False
        page.update()

    # Eğer bültenden maça tıklanarak gelindiyse otomatik analiz başlat
    if secili_ev and secili_dep:
        hesapla()

    return ft.Column([
        ft.Text("SON 10 MAÇ POİSSON ANALİZİ", size=18, weight="bold", color="green"),
        ev_input,
        dep_input,
        ft.ElevatedButton("ANALİZ ET", on_click=hesapla, bgcolor="green", color="white", width=400, height=45),
        yukleniyor,
        sonuc_kart
    ], scroll="auto", expand=True)
