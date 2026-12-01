import os
import requests
import pandas as pd
from datetime import datetime, timedelta


def fetch_bus_data(journey_date):
    """Sends the API request to AbhiBus and returns the JSON response safely."""
    url = "https://www.abhibus.com/buslist/v3/services"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Encoding": "gzip, deflate",
        "Accept": "application/json, text/plain, */*"
    }
    payload = {
        "source": "Phagwara",
        "sourceid": 1935,
        "destination": "Delhi",
        "destinationid": 344,
        "jdate": journey_date
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        print("Connection or API error:", error)
        return None


def parse_bus_data(data, scraped_date, journey_date):
    """Extracts clean bus records from raw JSON and returns a sorted DataFrame."""
    buses = data.get('services', [])
    operators = data.get('operators', {})
    bus_records = []

    for bus in buses:
        op_id = str(bus.get('operatorId'))
        name = operators.get(op_id, {}).get('travelerAgentName', 'Unknown Bus')

        dep_time = bus.get('timings', {}).get('startTime', 'N/A')
        price = bus.get('fares', {}).get('fare', 0)
        bus_type = bus.get('busTypeName', 'N/A')
        seats = bus.get('seatStats', {}).get('availableSeats', 0)

        bus_records.append({
            "Scraped Date": scraped_date,
            "Journey Date": journey_date,
            "Departure Time": dep_time,
            "Bus Operator": name,
            "Bus Type": bus_type,
            "Available Seats": seats,
            "Ticket Price": price
        })

    df = pd.DataFrame(bus_records)
    if not df.empty:
        df = df.sort_values(by="Ticket Price")
    return df


def save_to_csv(df, file_name="daily_bus_prices.csv"):
    """Appends the DataFrame to a CSV file without repeating column headers."""
    if df.empty:
        print("No bus records found to save.")
        return

    file_exists = os.path.exists(file_name)
    df.to_csv(file_name, mode="a", header=not file_exists, index=False)
    print(f"Appended {len(df)} sorted buses to {file_name}")


if __name__ == "__main__":
    today = datetime.now()
    tomorrow = today + timedelta(days=1)

    today_str = today.strftime("%Y-%m-%d")
    tomorrow_str = tomorrow.strftime("%Y-%m-%d")

    print(f"Extracting bus data for {tomorrow_str}...")
    raw_data = fetch_bus_data(tomorrow_str)

    if raw_data:
        clean_df = parse_bus_data(raw_data, today_str, tomorrow_str)
        save_to_csv(clean_df)