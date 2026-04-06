#!/usr/bin/env bash
set -euo pipefail

LABEL="com.heemin.korean-filename-normalizer"
PLIST_DEST="$HOME/Library/LaunchAgents/$LABEL.plist"
INSTALL_DIR="$HOME/.local/korean-filename-normalizer"

echo "=== 한글 파일명 자동 변환기 제거 ==="

if launchctl list | grep -q "$LABEL"; then
    launchctl unload "$PLIST_DEST" 2>/dev/null || true
    echo "Launch Agent 중지 완료"
fi

[ -f "$PLIST_DEST" ] && rm "$PLIST_DEST" && echo "plist 삭제: $PLIST_DEST"
[ -d "$INSTALL_DIR" ] && rm -rf "$INSTALL_DIR" && echo "스크립트 삭제: $INSTALL_DIR"

echo "제거 완료"
