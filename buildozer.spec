[app]

# (str) Title of your application
title = OBD2 AI

# (str) Package name
package.name = obd2ai

# (str) Package domain (needed for android/ios packaging)
package.domain = org.obd2ai

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,ttf,codepoints,json

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests,scripts,docs,graphify-out,test_venv,models,.git,.github,.pytest_cache,.ruff_cache,.buildozer,bin,src

# (str) Application versioning
version = 0.1.0

# (list) Application requirements
# Pin charset_normalizer==3.4.0 (pure-python py3-none-any) to avoid cp314 Android wheel mismatch in p4a
requirements = python3,kivy,obd,pyserial,pint,sqlite3,openssl,certifi,charset_normalizer==3.4.0

# (str) Supported orientation (one of landscape, sensorLandscape, portrait, all)
orientation = portrait,landscape

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET,BLUETOOTH,BLUETOOTH_ADMIN,BLUETOOTH_CONNECT,BLUETOOTH_SCAN,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,RECORD_AUDIO

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 24

# (bool) If True, then automatically accept SDK license agreements.
android.accept_sdk_license = True

# (list) The Android archs to build for
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 0
