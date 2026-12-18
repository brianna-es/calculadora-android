[app]
title = Calculadora
package.name = calculadora
package.domain = org.calculadora
source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,json,kv,atlas
version = 0.1
requirements = python3,kivy==2.3.0
presplash.filename = %(source.dir)s/calcu.png
icon.filename = %(source.dir)s/calcu.png
orientation = portrait
fullscreen = 0
android.api = 33
android.build_tools_version = 33.0.2
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.skip_update = False
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.debug_artifact = apk
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
