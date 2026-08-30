import requests
import time
import json

def test_api(api_key):
    print("🧪 Testing FortyGuard API Connection...")
    
    headers = {
        'api-key': api_key,
        'Content-Type': 'application/json'
    }
    
    # A small bounding box in Los Angeles
    payload = {
        'polygon_aoi': {
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "properties": {},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [-118.25, 34.00],
                        [-118.20, 34.00],
                        [-118.20, 34.05],
                        [-118.25, 34.05],
                        [-118.25, 34.00]
                    ]]
                }
            }]
        },
        'date_time': {
            'start_date': '2025-03-01',
            'filter_type': 3  
        },
        'granularity': 100,  
        'analytic_type': 'tcm'  
    }
    
    try:
        # 1. Send Request
        print("📡 Sending test request to /v1/heatmap...")
        response = requests.post('https://api.fortyguard.com/v1/heatmap', headers=headers, json=payload)
        response_data = response.json()
        
        if response.status_code != 200:
            print(f"❌ API Rejected Request: {response_data}")
            return
            
        activity_id = response_data.get('data', {}).get('activity_id')
        print(f"✅ Connection successful! Activity ID: {activity_id}")
        
        # 2. Poll for Status
        while True:
            status_res = requests.get(f'https://api.fortyguard.com/v1/status/{activity_id}', headers=headers)
            status_data = status_res.json()
            status = status_data.get('data', {}).get('status', 'Unknown')
            
            print(f"⏳ Status: {status}...")
            if status.lower() == 'completed':
                break
            elif status.lower() in ['failed', 'error']:
                print("❌ FortyGuard processing failed on their server.")
                return
            time.sleep(5)
            
        # 3. Print the raw output
        print("\n🎉 --- RAW DATA FROM FORTYGUARD --- 🎉")
        map_data = status_data['data']['result']['map_data']
        features = map_data.get('features', [])
        
        print(f"Total data points returned: {len(features)}")
        print("Here are the first 2 raw data points exactly as FortyGuard sent them:\n")
        
        # Print a nicely formatted JSON of just the first two features
        print(json.dumps(features[:2], indent=4))
        
    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    # ---> PASTE YOUR ACTUAL API KEY HERE <---
    MY_KEY = 'a29675092c84f198bd95caad86b70de4'
    test_api(MY_KEY)