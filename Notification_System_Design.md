# Stage 1 - Priority Inbox: Notification System Design

## Priblem Statement
Studentws were losing track of important notifications due to high volume. The goal is to surface the **top N most important unread notifications**, ranked by type weight combined with recency.

---

## Priority Scoring

### Tytpe Weights
Type        Weight
Placement   3
Result      2
Event       1

### Recency Normalisation
Timestamps are normalised to [0, 1] across the current batch:
recency_score = (ts-min_ts)/(max_ts-min_ts)

### Combines Score
score = type_weight x 0.7 + recency_score X 0.3
70% weight on type ensures a Placement always outranks a recent Event.

---

## Data Stuctures: Min-Heap of Size N

### Why Min-Heap?
New notification keep streaming in. We need to efficiently maintain the top-N at all times.

A **min-heap of fixed size N** works like this:
1. Push every notification with its score
2. If 'heap.size > N', pop the **minimum** (lowest priority item)
3. Heap always holds exactltthe top-N items

**Time complexity: O(log N) per inser** - stays fast no matter how many total notifications exist.

## Running the Code
'''bash
pip install requests
export NOTIFICATION_API_TOKEN = "your_token_here"
python priority_inbox.py
'''

Change 'TOP_N = 10' at the top of 'priority_inbox.py' to 15, 20, etc

## Files
File                                Description
'priority_inbox.py                  Main implementation
'Notification_System_Design.md      This design document