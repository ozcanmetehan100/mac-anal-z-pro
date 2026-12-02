
[app]

title = Mac Analiz Pro
package.name = macanalizpro
package.domain = org.macanaliz

source.dir = .
source.include_exts = py,png,jpg,kv,json

version = 1.0

requirements = python3,kivy,requests

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

android.build_tools_version = 35.0.0
android.minapi = 23
android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 1
