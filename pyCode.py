import requests
import time

# Telegram details
BOT_TOKEN = "7638932256:AAEPX2rjRhdkLY4-4C0k1UJtlvjQW2SGul4"
CHAT_ID = "-1002923677353"

def get_oi_underlyings(max_retries=3):
    HOME_URL = "https://www.nseindia.com/"
    PAGE_URL = "https://www.nseindia.com/market-data/oi-spurts"
    API_URL = "https://www.nseindia.com/api/live-analysis-oi-spurts-underlyings"

    session = requests.Session()

    base_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
    }
    
    session.headers.update(base_headers)

    for attempt in range(1, max_retries + 1):
        try:
            session.get(HOME_URL, timeout=10)
            session.get(PAGE_URL, timeout=10)

            session.headers.update({
                "Referer": PAGE_URL,
                "Origin": "https://www.nseindia.com",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Dest": "empty",
            })

            resp = session.get(API_URL, timeout=10)
            if resp.status_code == 200:
                return resp.json()

            print(f"Attempt {attempt} failed with {resp.status_code}")
            time.sleep(2)

        except Exception as e:
            print(f"Error on attempt {attempt}: {e}")
            time.sleep(2)

    raise Exception("Failed to fetch OI Underlyings after retries.")


def format_symbol_oi(data, top_n=20):
    rows_pos = []
    rows_neg = []

    for item in data.get("data", []):
        symbol = item.get("symbol", "?")
        change_pct = float(item.get("avgInOI", 0))

        if change_pct > 0:
            rows_pos.append((symbol, change_pct))
        elif change_pct < 0:
            rows_neg.append((symbol, change_pct))

    # sort and take top N
    rows_pos = sorted(rows_pos, key=lambda x: x[1], reverse=True)[: top_n]

    msg = ["📊 *OI Change % - Top 20 Underlyings*\n"]

    if rows_pos:
        
        for i, (sym, pct) in enumerate(rows_pos, 1):
            msg.append(f"{i}. {sym} : +{pct:.2f}%")



    return "\n".join(msg)


def send_to_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    resp = requests.post(url, json=payload)
    if resp.status_code == 200:
        print("✅ Sent to Telegram")
    else:
        print("❌ Failed to send:", resp.text)


if __name__ == "__main__":
    data = get_oi_underlyings()
    # print("✅ Got data keys:", data.keys())

    message = format_symbol_oi(data, top_n=20)
    send_to_telegram(message)
