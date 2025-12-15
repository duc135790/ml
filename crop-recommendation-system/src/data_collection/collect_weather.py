"""
Script thu thập dữ liệu thời tiết hiện tại từ OpenWeatherMap API
- Sử dụng tọa độ của 63 tỉnh thành Việt Nam (từ provinces.py).
- Lưu dữ liệu thô vào data/raw/
"""
import requests
import pandas as pd
import os
from dotenv import load_dotenv
from datetime import datetime
import time

# IMPORT FIX: Import trực tiếp file provinces.py từ cùng thư mục
from provinces import PROVINCES_63 as PROVINCES

load_dotenv()
API_KEY = os.getenv('OPENWEATHER_API_KEY')

def get_weather_data(province, lat, lon, region):
    """Lấy dữ liệu thời tiết hiện tại cho một tọa độ cụ thể"""
    
    if not API_KEY:
        print("Vui lòng thiết lập OPENWEATHER_API_KEY trong file .env!")
        return None
        
    url = "https://api.openweathermap.org/data/2.5/weather"
    
    params = {
        'lat': lat,
        'lon': lon,
        'appid': API_KEY,
        'units': 'metric',  # Đơn vị Celsius
        'lang': 'vi'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status() # Lỗi nếu status code là 4xx hoặc 5xx
        data = response.json()
        
        # Trích xuất dữ liệu cần thiết
        extracted_data = {
            'province': province,
            'region': region,
            'latitude': lat,
            'longitude': lon,
            'temperature': data['main']['temp'],
            'humidity': data['main']['humidity'],
            'pressure': data['main']['pressure'],
            'wind_speed': data['wind']['speed'],
            'weather_main': data['weather'][0]['main'],
            'weather_description': data['weather'][0]['description'],
            'collected_at': datetime.now().isoformat()
        }
        
        return extracted_data
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Lỗi khi lấy dữ liệu {province}: {e}")
        return None

def collect_all_weather_data():
    """Thu thập dữ liệu thời tiết cho tất cả các tỉnh"""
    
    print("🌦️ BẮT ĐẦU THU THẬP DỮ LIỆU THỜI TIẾT VIỆT NAM")
    print("=" * 60)
    
    weather_data = []
    total = len(PROVINCES)
    
    for idx, (province, (lat, lon, region)) in enumerate(PROVINCES.items(), 1):
        print(f"📍 [{idx}/{total}] Đang lấy dữ liệu {province}...", end="")
        
        data = get_weather_data(province, lat, lon, region)
        
        if data:
            weather_data.append(data)
            print(f" ✅ {data['temperature']}°C, {data['humidity']}%")
        else:
            print("❌ Thất bại")

        time.sleep(1) # Delay 1 giây giữa các request để tránh rate limit

    return weather_data

def save_weather_data(data):
    """Lưu dữ liệu thời tiết"""
    
    df = pd.DataFrame(data)
    
    os.makedirs('data/raw', exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filepath = f'data/raw/vietnam_weather_raw_{timestamp}.csv'
    
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("✅ ĐÃ THU THẬP & LƯU DỮ LIỆU THỜI TIẾT THÀNH CÔNG!")
    print(f"📂 File: {filepath}")
    print(f"📊 Số tỉnh: {len(df)}")
    
    return filepath

if __name__ == "__main__":
    weather_data = collect_all_weather_data()
    
    if weather_data:
        save_weather_data(weather_data)
    else:
        print("❌ Không có dữ liệu để lưu!")