import requests
import pandas as pd  # NEW: Import the data engineering library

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
    "jdate": "2026-11-14"
}

print("Extracting bus data...")
response = requests.post(url, headers=headers, json=payload)

if response.status_code == 200:
    data = response.json()
    buses = data.get('services', [])
    
    # 1. Create an empty list to hold our cleaned data
    bus_records = []
    
    for bus in buses:
        name = bus.get('serviceName', 'Unknown Bus')
        fares_dict = bus.get('fares', {})
        price = fares_dict.get('fare', 'N/A')
        
        # 2. Append each bus as a dictionary (a row in our future spreadsheet)
        bus_records.append({
            "Bus Operator": name,
            "Ticket Price": price
        })
        
    print(f"Collected {len(bus_records)} records.")
    
    # 3. Hand the list to Pandas to create a DataFrame (a virtual spreadsheet)
    df = pd.DataFrame(bus_records)
    
    # 4. Save the virtual spreadsheet to a physical CSV file
    df.to_csv("daily_bus_prices.csv", index=False)
    print("Success! Data saved to daily_bus_prices.csv")
    
else:
    print("Blocked or Error. Status Code:", response.status_code)

