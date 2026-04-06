#!/usr/bin/env python3
"""
한글 파일명 자동 변환기 (NFD → NFC)
macOS에서 생성/유입되는 파일의 한글 이름을 Windows 호환 형식으로 자동 변환
"""

import os
import sys
import time
import logging
import unicodedata
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 로그 설정
LOG_FILE = Path.home() / "Library" / "Logs" / "korean-filename-normalizer.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)

# 감시할 기본 디렉토리
DEFAULT_WATCH_DIRS = [
    Path.home() / "Desktop",
    Path.home() / "Downloads",
    Path.home() / "Documents",
]

# 환경 변수로 추가 디렉토리 지정 가능
# KOREAN_WATCH_DIRS=/path1:/path2
extra = os.environ.get("KOREAN_WATCH_DIRS", "")
if extra:
    DEFAULT_WATCH_DIRS += [Path(p) for p in extra.split(":") if p]


def needs_nfc(name: str) -> bool:
    """파일명에 NFD 형식의 한글 자모가 포함되어 있으면 True"""
    for ch in name:
        if "\u1100" <= ch <= "\u11FF":  # Hangul Jamo (NFD 분해된 자모)
            return True
    return False


def normalize_path(path: str) -> bool:
    """
    경로의 파일명을 NFC로 정규화.
    실제로 rename이 필요한 경우에만 수행.
    반환값: 변환 수행 여부
    """
    p = Path(path)
    if not p.exists():
        return False

    original_name = p.name
    nfc_name = unicodedata.normalize("NFC", original_name)

    if original_name == nfc_name:
        return False  # 이미 NFC이거나 한글 없음

    new_path = p.parent / nfc_name
    try:
        p.rename(new_path)
        log.info("변환: %s → %s", original_name, nfc_name)
        return True
    except OSError as e:
        log.warning("변환 실패 (%s): %s", original_name, e)
        return False


class KoreanNormalizerHandler(FileSystemEventHandler):
    def _handle(self, path: str):
        if needs_nfc(os.path.basename(path)):
            normalize_path(path)

    def on_created(self, event):
        self._handle(event.src_path)

    def on_moved(self, event):
        self._handle(event.dest_path)


def scan_existing(watch_dirs):
    """시작 시 기존 파일 중 NFD인 것을 일괄 변환"""
    count = 0
    for d in watch_dirs:
        if not d.exists():
            continue
        for root, dirs, files in os.walk(d):
            for name in files + dirs:
                full = os.path.join(root, name)
                if needs_nfc(name):
                    if normalize_path(full):
                        count += 1
    if count:
        log.info("기존 파일 %d개 변환 완료", count)


def main():
    watch_dirs = [d for d in DEFAULT_WATCH_DIRS if d.exists()]

    if not watch_dirs:
        log.error("감시할 디렉토리가 없습니다.")
        sys.exit(1)

    log.info("한글 파일명 자동 변환기 시작")
    log.info("감시 디렉토리: %s", ", ".join(str(d) for d in watch_dirs))

    # 기존 파일 스캔
    scan_existing(watch_dirs)

    # 실시간 감시 시작
    handler = KoreanNormalizerHandler()
    observer = Observer()
    for d in watch_dirs:
        observer.schedule(handler, str(d), recursive=True)

    observer.start()
    log.info("실시간 감시 중...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("종료 요청")
    finally:
        observer.stop()
        observer.join()
        log.info("종료")


if __name__ == "__main__":
    main()
