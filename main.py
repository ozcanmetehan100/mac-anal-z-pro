import math
import requests
import flet as ft

API_KEY = "dfbfbd4074e54dc2973b261759c15e1a"

def poisson(k, lamb):
    return (lamb ** k * math.exp(-lamb)) / math.factorial(k)

def veri_cek(ev_ad, dep_ad):
    url = "https://api-sports.io"
    headers = {'x-apisports-key': API_KEY}

    def get_id(ad):
        r = requests.get(f"{url}/teams", headers=headers, params={'search': ad}, timeout=10).json()
        return r['response'][0]['team']['id'] if r.get('response') else None

    ev_id, dep_id = get_id(ev_ad), get_id(dep_ad)
    if not ev_id or not dep_id:
        return None

    def get_stats(tid):
        r = requests.get(f"{url}/fixtures", headers=headers, params={'team': tid, 'last': 10}, timeout=10).json()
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
                at_ms += ms_d; ye_ms += ms_e; at_iy += iy_d; ye_iy += iy_d
            sayac += 1
        return (at_ms/sayac, ye_ms/sayac, at_iy/sayac, ye_iy/sayac) if sayac else (1.2, 1.2, 0.5, 0.5)

    return get_stats(ev_id), get_stats(dep_id)

def main(page: ft.Page):
    page.title = "Maç Analiz Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.scroll = "auto"

    ev_input = ft.TextField(label="Ev Sahibi Takım (Örn: Galatasaray)")
    dep_input = ft.TextField(label="Deplasman Takımı (Örn: Fenerbahce)")
    sonuc_text = ft.Text("Takım isimlerini girip butona basın...", size=16)

    def hesapla(e):
        ev, dep = ev_input.value.strip(), dep_input.value.strip()
        if not ev or not dep:
            sonuc_text.value = "Lütfen iki takımı da yazın."
            page.update()
            return

        sonuc_text.value = "Veriler çekiliyor..."
        page.update()

        try:
            veri = veri_cek(ev, dep)
            if not veri:
                sonuc_text.value = "Takım bulunamadı veya API limiti doldu."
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

            sonuc_text.value = (
                f"📊 {ev.upper()} vs {dep.upper()}\n\n"
                f"• 3.5 Üst: %{ust_35*100:.1f}  |  3.5 Alt: %{(1-ust_35)*100:.1f}\n"
                f"• KG Var: %{kg_var*100:.1f}   |  KG Yok: %{(1-kg_var)*100:.1f}\n"
                f"• İY Sonucu: {iy_t[0]} (%{iy_t[1]*100:.1f})\n"
                f"• İY / MS: {iy_t[0].split()[1]}/{ms_t[0].split()[1]}\n"
                f"• Toplam Gol Aralığı: {gol_a[0]} (%{gol_a[1]*100:.1f})\n"
                f"• Beklenen Gol (xG): {b_ev:.2f} - {b_dep:.2f}"
            )
        except Exception as err:
            sonuc_text.value = f"Hata: {err}"
        page.update()

    page.add(
        ft.Text("TÜM LİGLER SON 10 MAÇ ANALİZİ", size=20, weight="bold", color="green"),
        ev_input,
        dep_input,
        ft.ElevatedButton("ANALİZ ET", on_click=hesapla, width=300, height=50),
        sonuc_text
    )

ft.app(target=main)
