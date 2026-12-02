
import os
import webbrowser

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.webview import WebView

class IddaaPro(App):

    def build(self):
        layout = BoxLayout(orientation="vertical")

        try:
            from kivy_garden.webview import WebView
            browser = WebView(
                url="file://" + os.path.abspath("index.html")
            )
            layout.add_widget(browser)
        except Exception:
            layout.add_widget(Label(
                text="IDDAA PRO\nWebView yüklenemedi.",
                font_size=22
            ))

        return layout

if __name__ == "__main__":
    IddaaPro().run()
