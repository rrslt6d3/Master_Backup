import time
import subprocess
import os
from datetime import datetime

assets = ["BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD"]
log_file = "Sunbot_Trade_Log.txt"

def write_diary(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    radiant_message = f"[{timestamp}] {message}\n"
    print(message) 
    with open(log_file, "a") as file:
        file.write(radiant_message)

write_diary("--- ☀️ SUNBOT3 AUTONOMOUS ENGINE: 5-MINUTE WATCH ACTIVE ☀️ ---")

while True:
    for ticker in assets:
        write_diary(f"\n[DHARMIC SCAN] Beginning task for {ticker}...")
        
        os.system("sudo fuser -k 5000/tcp > /dev/null 2>&1")
        time.sleep(2) 

        try:
            result = subprocess.run(["python3", "server.py", ticker], capture_output=True, text=True, check=True)
            if result.stdout:
                write_diary(result.stdout.strip())
            write_diary(f"[SUCCESS] {ticker} task finished gracefully.")
        except subprocess.CalledProcessError as e:
            if e.stdout:
                write_diary(e.stdout.strip())
            write_diary(f"[NOTE] {ticker} is taking a restful pause.")
        except Exception:
            write_diary(f"[NOTE] {ticker} experienced a quiet moment.")
        
        time.sleep(10)

    # ☀️ THE BIG CHANGE: The bot rests for exactly 5 minutes (300 seconds)
    write_diary("\n[WISDOM] All assets analyzed. The bot will rest for 5 minutes.")
    time.sleep(300)
