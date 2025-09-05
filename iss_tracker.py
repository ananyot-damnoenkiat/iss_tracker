import requests
import pandas as pd
import schedule
import time
import os

API_URL = "http://api.open-notify.org/iss-now.json"
OUTPUT_CSV_FILE = "iss_location_log.csv"

def fetch_and_append_iss_location():
    try:
        print("Fetching new data from API...")
        # --- EXTRACT ---
        response = requests.get(API_URL)
        response.raise_for_status() # Raise an error for bad responses
        data = response.json()

        if data['message'] == 'success':
            # --- TRANSFORM ---
            # Get data and convert structure
            record = {
                'timestamp' = pd.to_datetime(data['timestamp'], unit='s'),
                'latitude' = float(data['iss_position']['latitude']),
                'longitude' = float(data['iss_position']['longitude'])
            }
            df_new = pd.DataFrame([record])

            # --- LOAD ---
            # Check file existence
            if os.path.exists(OUTPUT_CSV_FILE):
                # If file exists, append without writing header
                df_new.to_csv(OUTPUT_CSV_FILE, mode='a', header=False, index=False)
                print(f"Appended new data to {OUTPUT_CSV_FILE}")
            else:
                # If file does not exist, write with header
                df_new.to_csv(OUTPUT_CSV_FILE, index=False)
                print(f"Created {OUTPUT_CSV_FILE} and saved initial data.")
        else:
            print("API call was not successful.")

    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")

# --- SCHEDULE ---
# Schedule the job every 10 minutes
schedule.every(10).minutes.do(fetch_and_append_iss_location)

print("ISS tracker strarted. Will fetch data every 10 minutes.")
# Run first fetch immediately
fetch_and_append_iss_location()

# Run the scheduler
while True:
    schedule.run_pending()
    time.sleep(1)

