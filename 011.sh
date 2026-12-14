#!/usr/bin/env bash
# أمر 011 — يشغّل الأداة، أو يحدّثها بـ: 011 update
DIR="/opt/011-nyx"
REPO="https://github.com/Gh011/011-nyx"

update() {
  command -v git >/dev/null || { echo "[!] git مو موجود — ثبّته: sudo apt install git"; return 1; }
  echo "[*] أبحث عن تحديث ..."
  local latest current tmp rc
  latest="$(git ls-remote "$REPO" refs/heads/main 2>/dev/null | cut -f1)"
  [ -n "$latest" ] || { echo "[!] ما قدرت أوصل لـ GitHub — تأكد من النت وجرّب مرة ثانية"; return 1; }
  current="$(cat "$DIR/VERSION" 2>/dev/null)"
  if [ "$latest" = "$current" ]; then
    echo "[✓] عندك آخر نسخة (${current:0:7})"
    return 0
  fi
  tmp="$(mktemp -d)" || return 1
  echo "[*] أحمّل آخر نسخة ..."
  if git clone --quiet --depth 1 "$REPO" "$tmp/011-nyx"; then
    bash "$tmp/011-nyx/install.sh"
    rc=$?
  else
    rc=1
  fi
  rm -rf "$tmp"
  if [ "$rc" -eq 0 ]; then
    echo "[✓] تحدّثت الأداة إلى (${latest:0:7})"
  else
    echo "[!] ما اكتمل التحديث — جرّب مرة ثانية"
  fi
  return "$rc"
}

main() {
  case "${1:-}" in
    update) update ;;
    *) cd "$DIR" && exec python3 app.py "$@" ;;
  esac
}

# سطر واحد عشان التحديث يقدر يستبدل هذا الملف وهو شغّال
main "$@"; exit $?
