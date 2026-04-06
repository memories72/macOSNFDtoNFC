#!/usr/bin/env bash
set -euo pipefail

LABEL="com.heemin.korean-filename-normalizer"
PLIST_SRC="$(cd "$(dirname "$0")" && pwd)/com.heemin.korean-filename-normalizer.plist"
SCRIPT_SRC="$(cd "$(dirname "$0")" && pwd)/normalizer.py"
INSTALL_DIR="$HOME/.local/korean-filename-normalizer"
PLIST_DEST="$HOME/Library/LaunchAgents/$LABEL.plist"

echo "=== 한글 파일명 자동 변환기 설치 ==="

# 1. watchdog 설치 확인
PYTHON=$(command -v python3)
if ! "$PYTHON" -c "import watchdog" 2>/dev/null; then
    echo "watchdog 설치 중..."
    "$PYTHON" -m pip install --user watchdog
fi

# 2. 스크립트 설치
mkdir -p "$INSTALL_DIR"
cp "$SCRIPT_SRC" "$INSTALL_DIR/normalizer.py"
chmod +x "$INSTALL_DIR/normalizer.py"
echo "스크립트 설치: $INSTALL_DIR/normalizer.py"

# 3. plist 생성 (실제 경로 삽입)
sed \
    -e "s|PYTHON_PATH|$PYTHON|g" \
    -e "s|SCRIPT_PATH|$INSTALL_DIR/normalizer.py|g" \
    "$PLIST_SRC" > "$PLIST_DEST"
echo "Launch Agent 설치: $PLIST_DEST"

# 4. 기존 agent 언로드 후 재로드
if launchctl list | grep -q "$LABEL"; then
    launchctl unload "$PLIST_DEST" 2>/dev/null || true
fi
launchctl load "$PLIST_DEST"

echo ""
echo "설치 완료! 로그인 시 자동 시작됩니다."
echo "로그 위치: $HOME/Library/Logs/korean-filename-normalizer.log"
echo ""
echo "상태 확인: launchctl list | grep korean"
echo "로그 보기: tail -f ~/Library/Logs/korean-filename-normalizer.log"
echo "제거:      bash uninstall.sh"
