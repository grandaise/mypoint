#!/usr/bin/env python3
"""패널나우 공개 목록(진행 중 퀵폴 + 로그인 없이 보이는 설문)을 받아
index.html 의 PANELNOW_FEED 블록을 다시 채운다.

사용법 (저장소 루트에서):
    python3 tools/build-panelnow.py                      # 받아서 index.html 갱신
    python3 tools/build-panelnow.py --dry-run             # 받기만 하고 요약만 출력
    python3 tools/build-panelnow.py --quickpolls-json f   # 브라우저에서 모은 퀵폴 목록으로 갱신

동작
  1. 퀵폴: 앱과 같은 서명 헤더(x-client-id / x-timestamp / x-nonce / x-authentication-signature)로
     아래 두 공개 API를 부른다.
       - https://api.panelnow.co.kr/client/v1/shared/today-quickpoll?locale=ko-KR
       - https://api.panelnow.co.kr/client/v1/shared/quickpolls?locale=ko-KR&page=1&page_size=20&status=LIVED
     API가 이 네트워크에서 막히면(403 등) 퀵폴 목록은 직전 상태를 그대로 두고 경고만 남긴다.
     그럴 때는 브라우저로 https://www.panelnow.co.kr/quickpoll 을 열어 확인하고,
     필요하면 --quickpolls-json 으로 [{"title","point","sta","end","votes"}...] 를 넘겨 갱신한다.
  2. 설문: https://www.panelnow.co.kr/survey HTML 안의 ng-state 번역표(survey_visitors_*)에서
     로그인 없이 보이는 대표·공통 설문(no/title/loi/reward)을 읽는다.
     분류는 접두어로 정한다. p=기본 조사, r=일반 조사, b=보너스 조사, a=제휴 조사.
  3. panelnow-state.json 과 비교해 새로 뜬 퀵폴·설문에 isNew 를 붙인다.
     (첫 수집 때는 오늘 시작한 퀵폴만 NEW 로 본다.)
"""
import datetime
import hashlib
import json
import os
import random
import re
import string
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
STATE = os.path.join(ROOT, "panelnow-state.json")
BEGIN = "// === PANELNOW_FEED:BEGIN"
END = "// === PANELNOW_FEED:END"
KST = datetime.timezone(datetime.timedelta(hours=9))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SURVEY_PAGE = "https://www.panelnow.co.kr/survey"
API_BASE = "https://api.panelnow.co.kr/client"
API_TODAY = "/v1/shared/today-quickpoll"
API_LIST = "/v1/shared/quickpolls"
# 앱 번들(main-*.js)에 실린 공개 클라이언트 값
CLIENT_ID = "goBeLRwORsD4qVdmRRaaMaXPekjcMtBM"
CLIENT_SECRET = "f5g3fcDKyRu=P9RS+4N4FbzL_ChWUcvn"

KIND = {"p": "기본 조사", "r": "일반 조사", "b": "보너스 조사", "a": "제휴 조사"}
KIND_ORDER = {"p": 0, "r": 1, "b": 2, "a": 3}


def get(url, headers=None, tries=3, timeout=30):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers or {"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return res.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError("%s (%s)" % (url, last))


def signed_get(path, params):
    """앱과 같은 방식으로 서명해 공개 API를 부른다."""
    qs = urllib.parse.urlencode(sorted(params.items()))
    ts = str(int(time.time()))
    nonce = "".join(random.choice(string.digits + string.ascii_lowercase) for _ in range(15))
    msg = "|".join(["get", "", qs, "", nonce, ts, CLIENT_SECRET])
    sig = hashlib.sha256(msg.encode("utf-8")).hexdigest()
    headers = {
        "User-Agent": UA,
        "Accept": "application/json",
        "Referer": "https://www.panelnow.co.kr/",
        "x-client-id": CLIENT_ID,
        "x-timestamp": ts,
        "x-nonce": nonce,
        "x-authentication-signature": sig,
    }
    body = get("%s%s?%s" % (API_BASE, path, qs), headers=headers, tries=1)
    data = json.loads(body)
    if (data.get("meta") or {}).get("code") not in (None, 200):
        raise RuntimeError("API code %r" % (data.get("meta") or {}).get("code"))
    return data.get("data") or data


def pick(d, *names, default=None):
    for n in names:
        if isinstance(d, dict) and d.get(n) not in (None, ""):
            return d[n]
    return default


def day(value):
    s = str(value or "")
    m = re.match(r"(\d{4})[-.](\d{2})[-.](\d{2})", s)
    return "%s.%s.%s" % m.groups() if m else ""


def collect_quickpolls():
    """API에서 진행 중 퀵폴을 모은다. 실패하면 RuntimeError."""
    rows = []
    for path, params in ((API_TODAY, {"locale": "ko-KR"}),
                         (API_LIST, {"locale": "ko-KR", "page": 1, "page_size": 20, "status": "LIVED"})):
        data = signed_get(path, params)
        items = data if isinstance(data, list) else (data.get("items") or data.get("quickpolls") or [])
        if isinstance(items, dict):
            items = items.get("items") or []
        rows.extend(items)
        time.sleep(1.0)
    out, seen = [], set()
    for it in rows:
        title = str(pick(it, "title", "subject", "quickpollTitle", "question", default="")).strip()
        if not title:
            continue
        sta = day(pick(it, "sta", "startDate", "startAt", "openDate", default=""))
        end = day(pick(it, "end", "endDate", "endAt", "closeDate", default=""))
        key = "%s|%s" % (title, sta)
        if key in seen:
            continue
        seen.add(key)
        out.append({
            "id": "qp_" + (sta.replace(".", "") or hashlib.sha1(key.encode()).hexdigest()[:8]),
            "title": title,
            "point": int(pick(it, "point", "reward", "pointAmount", "rewardPoint", default=0) or 0),
            "sta": sta,
            "end": end,
            "votes": int(pick(it, "votes", "voteCount", "participantCount", "totalVoteCount", default=0) or 0),
        })
    out.sort(key=lambda x: (not x["sta"], x["sta"]), reverse=True)
    return out


def collect_surveys():
    html = get(SURVEY_PAGE)
    m = re.search(r'<script id="ng-state" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        raise RuntimeError("survey 페이지에서 ng-state 를 찾지 못했습니다")
    tr = json.loads(m.group(1)).get("transfer-translate-ko-KR") or {}
    numbers = {}
    for k, v in tr.items():
        m2 = re.fullmatch(r"survey_visitors_no_(\d+)", k)
        if m2:
            numbers[int(m2.group(1))] = str(v).strip()
    out = []
    for idx in sorted(numbers):
        no = numbers[idx]
        if not no:
            continue
        prefix = no[0]
        title = tr.get("survey_visitors_title_%d" % idx) or tr.get("survey_title_api") or ""
        loi = tr.get("survey_visitors_loi_%d" % idx) or ""
        reward = tr.get("survey_visitors_reward_%d" % idx) or ("문항당 1P" if prefix == "p" else "")
        kind = KIND.get(prefix, "설문")
        item = {
            "id": "s_" + no,
            "no": no,
            "kind": kind,
            "title": str(title).strip(),
            "loi": str(loi).strip(),
            "reward": str(reward).strip(),
            "settle": "추후 적립" if prefix == "a" else "실시간 적립",
        }
        if prefix == "p":
            item["note"] = "기본 조사를 마쳐야 다른 설문·이벤트에 참여할 수 있어요"
        elif prefix == "a":
            item["note"] = "해외 조사라 도중에 끊길 수 있어요 · 포인트는 마감 후(최대 45일)"
        out.append(item)
    out.sort(key=lambda x: KIND_ORDER.get(x["no"][0], 9))
    return out


def main():
    dry = "--dry-run" in sys.argv
    manual = None
    if "--quickpolls-json" in sys.argv:
        manual = sys.argv[sys.argv.index("--quickpolls-json") + 1]
    today = datetime.datetime.now(KST).date()

    surveys, survey_err = [], None
    try:
        surveys = collect_surveys()
    except Exception as exc:  # noqa: BLE001
        survey_err = exc

    polls, poll_err = [], None
    if manual:
        raw = json.load(open(manual, encoding="utf-8"))
        for it in raw:
            sta = day(it.get("sta"))
            polls.append({
                "id": "qp_" + sta.replace(".", ""),
                "title": str(it.get("title", "")).strip(),
                "point": int(it.get("point") or 0),
                "sta": sta,
                "end": day(it.get("end")),
                "votes": int(it.get("votes") or 0),
            })
    else:
        try:
            polls = collect_quickpolls()
        except Exception as exc:  # noqa: BLE001
            poll_err = exc

    prev = {}
    if os.path.exists(STATE):
        try:
            prev = json.load(open(STATE, encoding="utf-8"))
        except ValueError:
            prev = {}
    first = not prev.get("quickpolls") and not prev.get("surveys")
    prev_polls, prev_surveys = set(prev.get("quickpolls") or []), set(prev.get("surveys") or [])

    if poll_err:
        # 이번에 못 받았으면 직전에 화면에 쓰던 퀵폴 목록을 그대로 쓴다
        polls = prev.get("quickpoll_items") or []
        print("퀵폴: API를 부르지 못했습니다 (%s) → 직전 목록 %d건 유지" % (poll_err, len(polls)))
    if survey_err:
        surveys = prev.get("survey_items") or []
        print("설문: 목록을 읽지 못했습니다 (%s) → 직전 목록 %d건 유지" % (survey_err, len(surveys)))

    for p in polls:
        if not p.get("id"):
            p["id"] = "qp_" + (p.get("sta", "").replace(".", "") or hashlib.sha1(
                p["title"].encode("utf-8")).hexdigest()[:8])
        p["isNew"] = (p["id"] not in prev_polls) if not first else (p.get("sta") == today.strftime("%Y.%m.%d"))
    for s in surveys:
        s["isNew"] = bool(s["id"] not in prev_surveys) if not first else False

    feed = {
        "updated_date": today.isoformat(),
        "source": "https://www.panelnow.co.kr/quickpoll",
        "note": "비로그인 상태에서는 대표·공통 설문만 보여요. 로그인하면 내게 온 맞춤 설문이 더 열립니다.",
        "quickpolls": [{k: p[k] for k in ("id", "title", "point", "sta", "end", "votes", "isNew")} for p in polls],
        "surveys": surveys,
    }
    state = {
        "updated": today.isoformat(),
        "first_collect": first,
        "quickpolls": [p["id"] for p in polls],
        "surveys": [s["id"] for s in surveys],
        "quickpoll_items": feed["quickpolls"],
        "survey_items": surveys,
        "new": {"quickpolls": [p["id"] for p in polls if p["isNew"]],
                "surveys": [s["id"] for s in surveys if s["isNew"]]},
        "counts": {"quickpolls": len(polls), "surveys": len(surveys),
                   "new": sum(1 for x in polls + surveys if x["isNew"])},
        "api": {"quickpoll_error": str(poll_err) if poll_err else None,
                "survey_error": str(survey_err) if survey_err else None},
    }

    print("퀵폴 %d건 · 설문 %d건 · NEW %d건 · 첫 수집=%s"
          % (len(polls), len(surveys), state["counts"]["new"], first))
    for p in polls:
        print("  [퀵폴]%s %s (%sP, %s~%s, 투표 %s)"
              % (" NEW" if p["isNew"] else "    ", p["title"], p["point"], p["sta"], p["end"], p["votes"]))
    for s in surveys:
        print("  [설문]%s #%s %s (%s, %s)" % (" NEW" if s["isNew"] else "    ", s["no"], s["title"], s["kind"], s["reward"]))
    if dry:
        return

    payload = json.dumps(feed, ensure_ascii=False, indent=2)
    block = (BEGIN + " — tools/build-panelnow.py 가 갱신한다. 손으로 고치지 말 것 ===\n"
             "    const PANELNOW_FEED = "
             + payload.replace("\n", "\n    ")
             + ";\n    " + END)
    html = open(INDEX, encoding="utf-8").read()
    start, stop = html.find(BEGIN), html.find(END)
    if start < 0 or stop < 0:
        raise SystemExit("index.html 에 PANELNOW_FEED 표시가 없습니다")
    html = html[:start] + block + html[stop + len(END):]
    open(INDEX, "w", encoding="utf-8").write(html)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("index.html 갱신 · panelnow-state.json 저장")


if __name__ == "__main__":
    main()
