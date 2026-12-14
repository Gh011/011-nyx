#!/usr/bin/env bash
# مثبّت 011 - NYX — يركّب الأداة ويسوّي أمر عام اسمه "011"
set -e

NAME="011-nyx"
DIR="/opt/$NAME"
SRC="$(cd "$(dirname "$0")" && pwd)"

echo "[*] تركيب 011 - NYX ..."

# 1) نسخ ملفات الأداة إلى /opt
sudo mkdir -p "$DIR"
sudo cp -r "$SRC"/*.py "$DIR"/
sudo cp -r "$SRC"/tools_impl "$DIR"/
[ -f "$SRC/requirements.txt" ] && sudo cp "$SRC/requirements.txt" "$DIR"/
[ -f "$SRC/README.md" ] && sudo cp "$SRC/README.md" "$DIR"/

# رقم النسخة (يستخدمه أمر: 011 update)
if VER="$(git -C "$SRC" rev-parse HEAD 2>/dev/null)"; then
  echo "$VER" | sudo tee "$DIR/VERSION" >/dev/null
else
  sudo rm -f "$DIR/VERSION"
fi

# صلاحيات مفتوحة للقراءة والتنفيذ للجميع (عشان أي مستخدم يشغّلها)
sudo chmod -R a+rX "$DIR"

# 2) تركيب متطلبات بايثون (تشكيل العربي)
echo "[*] تركيب المتطلبات ..."
PIP="$(command -v pip3 || command -v pip)"
if [ -n "$PIP" ]; then
  "$PIP" install --break-system-packages -r "$DIR/requirements.txt" \
    || "$PIP" install -r "$DIR/requirements.txt" \
    || echo "[!] ثبّت المتطلبات يدويًا: $PIP install --break-system-packages -r $DIR/requirements.txt"
else
  echo "[!] pip مو موجود — ثبّت: sudo apt install python3-pip"
fi

# 3) إنشاء الأمر العام "011"
echo "[*] إنشاء أمر 011 ..."
sudo install -m 755 "$SRC/011.sh" /usr/local/bin/011

echo ""
echo "[✓] تم التركيب! شغّل الأداة من أي مكان بكتابة:"
echo "      011"
echo "    وللتحديث:"
echo "      011 update"
echo ""
