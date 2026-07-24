# 증권/보험 뉴스 텔레그램 알림 봇 — 설정 가이드

폰의 텔레그램 앱은 알림을 "받는" 용도이고, 이 코드는 클라우드에서 24시간 돌면서
새 뉴스를 감시하다가 텔레그램으로 메시지를 보내주는 역할을 합니다.

---

## 1단계. 텔레그램 봇 만들기 (BotFather)

1. 텔레그램 앱에서 **@BotFather** 검색 후 대화 시작
2. `/newbot` 입력
3. 봇 이름 입력 (예: 내증권보험뉴스봇)
4. 봇 아이디 입력 — 반드시 `bot`으로 끝나야 함 (예: `my_finance_news_bot`)
5. 완료되면 **토큰**이 나옵니다. 예: `123456789:AAExxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   → 이게 `TELEGRAM_BOT_TOKEN` 입니다. 잘 저장해두세요.

## 2단계. 내 채팅 ID(chat_id) 알아내기

1. 방금 만든 봇을 텔레그램에서 검색해서 **대화 시작(Start)** 누르고 아무 메시지나 하나 보내기 (예: "안녕")
2. 브라우저에서 아래 주소 접속 (BOT_TOKEN 자리에 본인 토큰 입력)
   ```
   https://api.telegram.org/bot<BOT_TOKEN>/getUpdates
   ```
3. 결과(JSON)에서 `"chat":{"id":123456789, ...}` 부분의 숫자가 내 `chat_id` 입니다.

## 3단계. Railway에 배포하기 (무료 클라우드, 24시간 실행)

1. https://railway.app 접속 → GitHub 계정으로 로그인
2. 이 폴더(`news_bot`)를 GitHub 저장소로 올리기
   - GitHub 웹사이트에서 새 저장소 생성 후, 이 폴더의 파일들(bot.py, requirements.txt, Procfile)을 업로드
3. Railway 대시보드에서 **New Project → Deploy from GitHub repo** 선택 → 방금 만든 저장소 선택
4. 배포 후 **Variables(환경변수)** 탭에서 아래 2개 추가:
   - `TELEGRAM_BOT_TOKEN` = 1단계에서 받은 토큰
   - `TELEGRAM_CHAT_ID` = 2단계에서 받은 chat_id
5. **Settings → Start Command**를 `python bot.py`로 지정 (Procfile을 인식하면 자동 설정됨)
6. 재배포하면 끝! 이제 새 증권/보험 뉴스가 뜰 때마다 텔레그램으로 알림이 옵니다.

> 무료 요금제는 매달 일정 사용량(보통 $5 상당 크레딧)까지 무료입니다. 이 봇은 가볍기 때문에 충분히 커버됩니다.

## 4단계. 감시 키워드 바꾸고 싶다면

`bot.py` 안의 `KEYWORDS` 리스트를 수정하면 됩니다.
```python
KEYWORDS = [
    "증권", "주식시장", "코스피",
    "보험", "손해보험", "생명보험",
]
```
원하는 종목명("삼성전자"), 특정 보험사 이름 등도 자유롭게 추가할 수 있습니다.

## 5단계. 확인 주기 바꾸기

`CHECK_INTERVAL_SECONDS = 300` (초 단위, 기본 5분)를 원하는 값으로 수정하면 됩니다.
너무 짧게(예: 30초) 하면 API 호출이 많아지니 1~5분 사이를 권장합니다.

---

## 로컬 컴퓨터에서 먼저 테스트해보고 싶다면

```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="여기에 토큰"
export TELEGRAM_CHAT_ID="여기에 chat_id"
python bot.py
```

정상 작동하면 그대로 Railway에 올리면 됩니다.
