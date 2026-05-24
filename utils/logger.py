import datetime, os
def log(agent, message):
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    print(f"[{ts}] [{agent}] {message}")
