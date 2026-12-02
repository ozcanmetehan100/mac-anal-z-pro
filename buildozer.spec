[app]

title = Mac Analiz Pro
package.name = macanalizpro
package.domain = org.macanaliz

source.dir = .
source.include_exts = py,png,jpg,kv,json

version = 1.0

requirements = python3,kivy,requests,urllib3,chardet,idna,certifi

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.accept_sdk_license = True

android.api = 33
android.build_tools_version = 33.0.2

android.minapi = 23
android.archs = arm64-v8a
android.ndk = 25b
android.ndk_api = 21
p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1
