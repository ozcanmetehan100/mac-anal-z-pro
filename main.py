import flet as ft
from pages.bulten import bulten_view
from pages.analiz import analiz_view

def main(page: ft.Page):
    page.title = "Maç Analiz Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 15

    icerik = ft.Container(expand=True)

    def mac_secildi(ev_ad, dep_ad):
        nav_bar.selected_index = 1
        icerik.content = analiz_view(page, ev_ad, dep_ad)
        page.update()

    def sekme_degisti(e):
        if e.control.selected_index == 0:
            icerik.content = bulten_view(page, mac_secildi)
        else:
            icerik.content = analiz_view(page)
        page.update()

    nav_bar = ft.NavigationBar(
        selected_index=0,
        on_change=sekme_degisti,
        destinations=[
            ft.NavigationDestination(icon=ft.icons.LIST_ALT, label="İddaa Bülteni"),
            ft.NavigationDestination(icon=ft.icons.ANALYTICS, label="Son 10 Maç Analiz"),
        ]
    )

    page.navigation_bar = nav_bar
    icerik.content = bulten_view(page, mac_secildi)
    page.add(icerik)

ft.app(target=main)
