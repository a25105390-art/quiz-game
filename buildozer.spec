[app]
title = لعبة أسئلة الذكاء
package.name = quizintelligence
package.domain = com.mycompany
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf
version = 1.0
requirements = python3,pygame,arabic-reshaper,python-bidi==0.4.2
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 31
android.minapi = 21
android.archs = arm64-v8a

icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1
