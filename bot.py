"""
증권/보험 뉴스 텔레그램 알림 봇
- 구글 뉴스 RSS에서 키워드로 새 기사를 감시하다가, 새 기사가 뜨면 텔레그램으로 전송합니다.
- 이미 보낸 기사는 seen_links.json 에 기록해서 중복 전송하지 않습니다.
"""

import os
import time
import json
import requests
import feedparser

# ── 설정 (환경변수로 관리, 아래 README 참고) ─────────────────────────
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# 감시할 키워드 (필요하면 자유롭게 추가/수정하세요)
KEYWORDS = [
    "증권",
    "주식시장",
    "코스피",
    "보험",
    "손해보험",
    "생명보험",
]

CHECK_INTERVAL_SECONDS = 300  # 5분마다 확인
SEEN_FILE = "seen_links.json"
MAX_SEEN = 2000  # 너무 커지지 않도록 오래된 기록은 정리

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen(seen):
    # 최근 것만 유지
    trimmed = list(seen)[-MAX_SEEN:]
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(trimmed, f, ensure_ascii=False)


def fetch_news_for_keyword(keyword):
    url = f"https://news.google.com/rss/search?q={keyword}&hl=ko&gl=KR&ceid=KR:ko"
    feed = feedparser.parse(url)
    return feed.entries


def send_telegram_message(text):
    resp = requests.post(
        f"{TELEGRAM_API}/sendMessage",
        data={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": False,
        },
        timeout=15,
    )
    if not resp.ok:
        print("전송 실패:", resp.text)


def main():
    print("뉴스 봇 시작...")
    seen = load_seen()

    # 최초 실행 시에는 과거 기사를 한꺼번에 보내지 않고, '읽음' 처리만 함
    first_run = len(seen) == 0
    if first_run:
        print("최초 실행: 기존 기사는 전송하지 않고 기준점만 저장합니다.")

    while True:
        new_count = 0
        for keyword in KEYWORDS:
            try:
                entries = fetch_news_for_keyword(keyword)
            except Exception as e:
                print(f"[{keyword}] 조회 실패:", e)
                continue

            for entry in entries:
                link = entry.get("link")
                if not link or link in seen:
                    continue

                seen.add(link)

                if not first_run:
                    title = entry.get("title", "제목 없음")
                    source = entry.get("source", {}).get("title", "")
                    message = f"📰 <b>[{keyword}]</b> {title}\n{source}\n{link}"
                    send_telegram_message(message)
                    new_count += 1
                    time.sleep(1)  # 텔레그램 API 과호출 방지

        save_seen(seen)
        first_run = False

        if new_count:
            print(f"새 기사 {new_count}건 전송 완료")

        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
