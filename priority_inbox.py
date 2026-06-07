import heapq
import requests
from datetime import datetime

API_URL = "http://4.224.186.213/evaluation-service/notifications"
TOP_N = 10

TYPE_WEIGHTS = {
    "Placement": 3,
    "Result": 2,
    "Event" : 1,
}

def parse_timestamp(ts):
    return datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")

def compute_score(notification, min_ts, max_ts):
    type_weight = TYPE_WEIGHTS.get(notification["Type"], 0)
    ts = parse_timestamp(notification["Timestamp"])
    ts_range = (max_ts - min_ts).total_seconds()
    recency_score = (ts - min_ts).total_seconds() / ts_range if ts_range > 0 else 1.0
    return type_weight * 0.7 + recency_score * 0.3

class PriorityInbox:
    def __init__(self, n=TOP_N):
        self.n = n
        self._heap = []
        self._counter = 0

    def add(self, notification, score):
        heapq.heappush(self._heap, (score, self._counter, notification))
        self._counter += 1
        if len(self._heap) > self.n:
            heapq.heappop(self._heap)
    
    def get_top(self):
        return [n for _, __, n in sorted(self._heap, reverse=True)]
    
def fetch_notifications(token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(API_URL, headers=headers)
    response.raise_for_status()
    return response.json().get("notifications", [])
    
def get_priority_inbox(token=None, top_n=TOP_N):
    notifications = fetch_notifications(token)
    if not notifications:
        print("No notifications received.")
        return []
        
    timestamps = [parse_timestamp(n["Timestamp"]) for n in notifications]
    min_ts, max_ts = min(timestamps), max(timestamps)

    inbox = PriorityInbox(n=top_n)
    for notif in notifications:
        score = compute_score(notif, min_ts, max_ts)
        inbox.add(notif, score)
        
    return inbox.get_top()
    
def display(top_notifications):
    print(f"\n{'='*60}")
    print(f" TOP {len(top_notifications)} PRIORITY NOTIFICATIONS")
    print(f"{'='*60}")
    for i, n in enumerate(top_notifications, 1):
        icon = {"Placement": "[PLACEMENT]", "Result": "[RESULT]", "Event": "[EVENT]"}.get(n["Type"], "[NOTIF]")
        print(f"\n #{i:02d} {icon}")
        print(f"    Message : {n['Message']}")
        print(f"    Timestamp   : {n['Timestamp']}")
        print(f"    ID  : {n['ID']}")
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    import os
    TOKEN = os.environ.get("NOTIFICATION_API_TOKEN", None)
    if not TOKEN or TOKEN == "":
        payload = {
            "email": "ssarkar5@gitam.in",
            "name": "Sushmita Sarkar",
            "rollNo": "2023007277",
            "accessCode": "wgKtgZ",
            "clientID": "3a8f4425-ee49-4ccc-8617-933b7fbd57cb",
            "clientSecret": "kGrZQJQvkthyeZZM"
        }
        r = requests.post("http://4.224.186.213/evaluation-service/auth", json=payload)
        data = r.json()
        TOKEN = (data.get("token") or data.get("accessToken") or data.get("access_token") or data.get("Token"))
        print(f"Got token: {TOKEN[:30]}...")
    top = get_priority_inbox(token=TOKEN, top_n=TOP_N)
    display(top)