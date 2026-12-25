#!/bin/sh
# Put one "Study Hubs" shortcut on the Desktop (macOS: a small app; Linux: a .desktop launcher). Run once per laptop.
HERE=$(cd "$(dirname "$0")" && pwd)
DESK=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")
if [ "$(uname)" = Darwin ]; then
  APP="$DESK/Study Hubs.app"
  rm -rf "$APP"
  osacompile -o "$APP" -e "do shell script quoted form of \"$HERE/start.sh\" & \" >/dev/null 2>&1\""
  T=$(mktemp -d)/icon.iconset; mkdir -p "$T"
  for s in 16 32 128 256 512; do
    sips -z $s $s "$HERE/icon.png" --out "$T/icon_${s}x$s.png" >/dev/null
    sips -z $((s * 2)) $((s * 2)) "$HERE/icon.png" --out "$T/icon_${s}x$s@2x.png" >/dev/null
  done
  iconutil -c icns "$T" -o "$APP/Contents/Resources/applet.icns" && rm -f "$APP/Contents/Resources/Assets.car"
  /usr/libexec/PlistBuddy -c "Delete :CFBundleIconName" "$APP/Contents/Info.plist" 2>/dev/null
  codesign --force -s - "$APP" 2>/dev/null; touch "$APP"
  echo "Created $APP"
else
  F="$DESK/study-hubs.desktop"
  cat > "$F" <<EOT
[Desktop Entry]
Type=Application
Name=Study Hubs
Comment=All subjects, exams corrected by Claude
Exec=sh "$HERE/start.sh"
Icon=$HERE/icon.png
Terminal=false
EOT
  chmod +x "$F"
  command -v gio >/dev/null 2>&1 && gio set "$F" metadata::trusted true 2>/dev/null
  mkdir -p "$HOME/.local/share/applications"; cp "$F" "$HOME/.local/share/applications/"
  echo "Created $F"
fi
