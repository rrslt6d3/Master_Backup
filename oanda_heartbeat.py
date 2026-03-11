import time
import subprocess
import os
from datetime import datetime

log_file = "Oanda_Trade_Log.txt"

def write_diary(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    radiant_message = f"[{timestamp}] {message}\n"
    print(message) 
    with open(log_file, "a") as file:
        file.write(radiant_message)

write_diary("--- 🌍 OANDA GLOBAL ENGINE: 5-MINUTE WATCH ACTIVE 🌍 ---")

while True:
    write_diary("\n[GLOBAL SCAN] Checking Gold, S&P 500, and Euro...")
    
    try:
        # We call your beautiful oanda_server.py file!
        result = subprocess.run(["python3", "oanda_server.py"], capture_output=True, text=True, check=True)
        if result.stdout:
            write_diary(result.stdout.strip())
        write_diary("[SUCCESS] Global task finished gracefully.")
    except Exception as e:
        write_diary(f"[NOTE] Global Mall is taking a restful pause. {e}")
    
    write_diary("\n[WISDOM] The Global Bot will rest for 5 minutes.")
    time.sleep(300)
