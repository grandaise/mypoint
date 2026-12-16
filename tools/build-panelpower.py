#!/usr/bin/env python3
"""엠브레인 패널파워 공개 목록을 받아 index.html의 PANELPOWER_FEED 블록을 다시 채운다.

사용법 (저장소 루트에서):
    python3 tools/build-panelpower.py            # 받아서 index.html 갱신
    python3 tools/build-panelpower.py --dry-run  # 받기만 하고 화면에 요약만 출력

동작
  1. 좌담회: https://panel.co.kr/api/main/survey-offline/slices (srvNo, srvNm, minResPayVal, resPayTpCd)
     - resPayTpCd "D" = "100,000원~"(최소 금액, 이상) / "E" = "400,000원"(정액)
  2. 조사참여: https://panel.co.kr/api/main/survey-online/public-list (surveyId, srvNm, srvPay, srvPaySta, payTpCd, srvStaDt, srvEndDt)
     - payTpCd "1" 이고 srvPaySta != srvPay 이면 "500원~700원", 아니면 "1,600원"
  3. panelpower-state.json 과 비교해 이번에 새로 올라온 번호에 isNew 를 붙인다.
     - 상태 파일이 없으면(첫 수집) 조사참여는 srvStaDt 가 오늘/어제인 것을 NEW 로 본다. 좌담회 API에는 날짜가 없어 첫 수집은 모두 false.
  4. 테스트·0원 항목은 목록에서 뺀다(App 화면에도 쓰이지 않는 내부 조사).
  5. API 하나가 막히면(오늘 조사참여 API가 500을 돌려주는 날 등) 그 목록은
     index.html에 이미 쓰여 있는 직전 내용을 그대로 두고 경고만 남긴다.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
STATE = os.path.join(ROOT, "panelpower-state.json")
BEGIN = "// === PANELPOWER_FEED:BEGIN"
END = "// === PANELPOWER_FEED:END"
KST = datetime.timezone(datetime.timedelta(hours=9))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
OFFLINE_API = "https://panel.co.kr/api/main/survey-offline/slices?page={page}&size=100"
ONLINE_API = ("https://panel.co.kr/api/main/survey-online/public-list"
              "?page={page}&size=100&webAppGb=web")


def fetch_json(url, tries=3):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as res:
                body = json.loads(res.read().decode("utf-8"))
            if body.get("code") != 200:
                raise RuntimeError("API code %r: %s" % (body.get("code"), body.get("message")))
            return body["data"]
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 * (attempt + 1))
    raise SystemExit("요청 실패 %s (%s)" % (url, last))


def collect(tpl, limit_pages=40):
    items, page = [], 1
    total = None
    while page <= limit_pages:
        data = fetch_json(tpl.format(page=page))
        batch = data.get("items") or []
        total = int(data.get("totalCount") or 0)
        items.extend(batch)
        if not batch or (total and len(items) >= total):
            break
        page += 1
        time.sleep(1.0)
    seen, out = set(), []
    for it in items:
        key = it.get("srvNo") or it.get("surveyId")
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out, total


def noisy_online(it):
    """참여할 수 없는 항목: 금액이 없거나 내부 테스트용."""
    name = str(it.get("srvNm") or "").strip()
    if not name:
        return "이름 없음"
    try:
        pay = int(it.get("srvPay") or 0)
    except (TypeError, ValueError):
        pay = 0
    if pay <= 0:
        return "0원"
    if re.search(r"테스트|test", name, re.I):
        return "테스트"
    return None


def day(value):
    return str(value or "")[:10]


def iso(value):
    return day(value).replace(".", "-")


def read_feed(path):
    """index.html 에 쓰여 있는 지금의 PANELPOWER_FEED 를 읽는다(API가 막혔을 때 그대로 이어 쓰기 위해)."""
    try:
        html = open(path, encoding="utf-8").read()
    except OSError:
        return {}
    key = "const PANELPOWER_FEED = "
    start = html.find(key)
    stop = html.find(END, start + 1) if start >= 0 else -1
    if start < 0 or stop < 0:
        return {}
    seg = html[start + len(key):stop].strip()
    seg = seg.rstrip().rstrip(";").rstrip()
    try:
        return json.loads(seg)
    except ValueError:
        return {}


def main():
    dry = "--dry-run" in sys.argv
    today = datetime.datetime.now(KST).date()
    offline_raw, offline_total, offline_err = [], 0, None
    try:
        offline_raw, offline_total = collect(OFFLINE_API)
    except (Exception, SystemExit) as exc:  # noqa: BLE001
        offline_err = exc
    online_raw, online_total, online_err = [], 0, None
    try:
        online_raw, online_total = collect(ONLINE_API)
    except (Exception, SystemExit) as exc:  # noqa: BLE001
        online_err = exc
    if offline_err and online_err:
        raise SystemExit("좌담회·조사참여 API를 모두 부르지 못했습니다 (%s / %s)" % (offline_err, online_err))
    prev_feed = read_feed(INDEX)

    prev = {}
    if os.path.exists(STATE):
        try:
            prev = json.load(open(STATE, encoding="utf-8"))
        except ValueError:
            prev = {}
    first = not prev.get("offline") and not prev.get("online")
    prev_off, prev_on = set(prev.get("offline") or []), set(prev.get("online") or [])

    offline, new_off = [], []
    for it in offline_raw:
        srv_no = str(it.get("srvNo") or "").strip()
        if not srv_no:
            continue
        is_new = (srv_no not in prev_off) if not first else False
        offline.append({
            "id": srv_no,
            "title": str(it.get("srvNm") or "").strip(),
            "pay": int(it.get("minResPayVal") or 0),
            "range": str(it.get("resPayTpCd") or "").upper() == "D",
            "isNew": is_new,
        })
        if is_new:
            new_off.append(srv_no)
    offline.sort(key=lambda x: (-x["pay"], x["title"]))
    if offline_err:
        # 못 받았으면 지금 화면에 쓰던 좌담회 목록을 그대로 쓴다
        offline = [dict(it, isNew=False) for it in (prev_feed.get("offline") or [])]
        offline_total = len(offline)
        print("좌담회: 목록을 받지 못했습니다 (%s) → 직전 목록 %d건 유지" % (offline_err, len(offline)))

    online, new_on, dropped = [], [], []
    expired = 0
    for it in online_raw:
        sid = str(it.get("surveyId") or "").strip()
        if not sid:
            continue
        why = noisy_online(it)
        sta, end = day(it.get("srvStaDt")), day(it.get("srvEndDt"))
        if why:
            dropped.append(sid)
            continue
        if end and end < today.isoformat():
            dropped.append(sid)          # 이미 끝난 조사
            continue
        if end and end > (today + datetime.timedelta(days=730)).isoformat():
            dropped.append(sid)          # 마감이 2년 넘게 남은 내부 테스트 조사
            continue
        pay_max = int(it.get("srvPay") or 0)
        pay_min = it.get("srvPaySta")
        pay_min = int(pay_min) if pay_min not in (None, "") else None
        if str(it.get("payTpCd") or "") != "1" or pay_min is None or pay_min == pay_max:
            pay_min = None
        if first:
            is_new = sta in {today.isoformat(), (today - datetime.timedelta(days=1)).isoformat()}
        else:
            is_new = sid not in prev_on
        online.append({
            "id": sid,
            "title": str(it.get("srvNm") or "").strip(),
            "payMax": pay_max,
            "payMin": pay_min,
            "sta": sta,
            "end": end,
            "isNew": is_new,
        })
        if is_new:
            new_on.append(sid)
    online.sort(key=lambda x: (not x["isNew"], x["end"], -x["payMax"]))
    if online_err:
        # 못 받았으면 지금 화면에 쓰던 조사참여 목록을 그대로 쓴다(기간이 지난 건은 뺀다).
        carried = []
        for it in (prev_feed.get("online") or []):
            if it.get("end") and iso(it["end"]) < today.isoformat():
                expired += 1
                continue
            carried.append(dict(it, isNew=False))
        online = carried
        online_total = len(online)
        print("조사참여: 목록을 받지 못했습니다 (%s) → 직전 목록 유지 %d건 (기간 지난 %d건 제외)"
              % (online_err, len(online), expired))

    feed = {
        "updated_date": today.isoformat(),
        "source": "https://panel.co.kr/",
        "offline": offline,
        "online": online,
        "dropped": len(dropped),
    }
    state = {
        "updated": today.isoformat(),
        "first_collect": first,
        "offline": [x["id"] for x in offline],
        "online": [x["id"] for x in online],
        "dropped": dropped,
        "new": {"offline": new_off, "online": new_on},
        "counts": {"offline": len(offline), "online": len(online),
                   "new": len(new_off) + len(new_on)},
        "raw_total": {"offline": offline_total, "online": online_total},
        "api": {"offline_error": str(offline_err) if offline_err else None,
                "online_error": str(online_err) if online_err else None},
    }

    print("좌담회 %d건 (API %s건) · 조사참여 %d건 (API %s건, 뺀 항목 %d) · NEW %d건 · 첫 수집=%s"
          % (len(offline), offline_total, len(online), online_total, len(dropped),
             len(new_off) + len(new_on), first))
    if dry:
        return

    payload = json.dumps(feed, ensure_ascii=False, indent=2)
    block = (BEGIN + " — tools/build-panelpower.py 가 갱신한다. 손으로 고치지 말 것 ===\n"
             "    const PANELPOWER_FEED = "
             + payload.replace("\n", "\n    ")
             + ";\n    " + END)
    html = open(INDEX, encoding="utf-8").read()
    start = html.find(BEGIN)
    stop = html.find(END)
    if start < 0 or stop < 0:
        raise SystemExit("index.html 에 PANELPOWER_FEED 표시가 없습니다")
    html = html[:start] + block + html[stop + len(END):]
    open(INDEX, "w", encoding="utf-8").write(html)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("index.html 갱신 · panelpower-state.json 저장")


if __name__ == "__main__":
    main()
