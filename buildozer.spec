
[app]

title = Bymaax JMX
package.name = bymaaxjmx
package.domain = com.bymaax

source.dir = .
source.include_exts = py,json,png,jpg,kv

version = 1.0.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = INTERNET

android.api = 35
android.ndk = 27c
android.minapi = 24
android.archs = arm64-v8a

p4a.branch = develop
android.accept_sdk_license = True
android.skip_update = True

[buildozer]

log_level = 2
warn_on_root = 1


