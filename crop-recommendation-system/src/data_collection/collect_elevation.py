"""
Thu thập dữ liệu Độ cao (Elevation) cho các tỉnh Việt Nam.
Sử dụng API Open-Meteo, vốn cung cấp dữ liệu độ cao đáng tin cậy.
"""

import pandas as pd
import requests
import time
from datetime import datetime
import os
import random

# Import danh sách tỉnh từ cùng thư mục
try:
    from provinces import PROVINCES_63 as PROVINCES 
except ImportError:
    print("Lỗi: Không tìm thấy file provinces.py. Đảm bảo file nằm cùng thư mục.")
    PROVINCES = {}

# --- CẤU HÌNH API VÀ RETRY ---
ELEVATION_API_URL = "https://api.open-meteo.com/v1/elevation"
MAX_RETRIES = 3 
INITIAL_DELAY = 1

def get_elevation(lat, lon):
    """
    Lấy độ cao (mét) từ API Open-Meteo với cơ chế thử lại.
    """
    params = {
        'latitude': lat,
        'longitude': lon,
        'format': 'json'
    }
    
    for attempt in range(MAX_RETRIES):
        try:
            # Timeout thấp hơn vì API này thường nhanh hơn
            response = requests.get(ELEVATION_API_URL, params=params, timeout=10) 
            response.raise_for_status() 
            data = response.json()
            
            # Kiểm tra và trả về giá trị độ cao (mét)
            if 'elevation' in data and data['elevation']:
                # Elevation trả về là một list, lấy giá trị đầu tiên
                elevation_m = data['elevation'][0]
                return round(elevation_m, 2)
            else:
                print(f"      ⚠️ API không trả về độ cao hợp lệ.")
                return None
                
        except requests.exceptions.Timeout:
            if attempt < MAX_RETRIES - 1:
                delay = INITIAL_DELAY * (2 ** attempt) + random.uniform(0, 0.5)
                print(f"      🕒 Timeout! Đang thử lại (Lần {attempt + 2}/{MAX_RETRIES}, đợi {delay:.1f}s...)")
                time.sleep(delay)
                continue
            else:
                print(f"      ⚠️ Quá nhiều lần Timeout. Dừng.")
                return None
                
        except requests.exceptions.RequestException as e:
            error_message = str(e)
            if '429' in error_message and attempt < MAX_RETRIES - 1:
                delay = 5 * (2 ** attempt) + random.uniform(0, 1)
                print(f"      🚨 Lỗi 429 (Too Many Requests). Đang thử lại (Lần {attempt + 2}/{MAX_RETRIES}, đợi {delay:.1f}s...)")
                time.sleep(delay)
                continue
            
            print(f"      ⚠️ Không lấy được Độ cao (Lỗi API): {e}")
            return None
            
        except Exception as e:
            print(f"      ⚠️ Lỗi xử lý dữ liệu: {e}")
            return None

def collect_all_elevation_data():
    """Thu thập độ cao cho tất cả các tỉnh"""
    
    print("⛰️ BẮT ĐẦU THU THẬP DỮ LIỆU ĐỘ CAO (Open-Meteo API)")
    print("=" * 60)
    
    elevation_data = []
    total = len(PROVINCES)
    
    for idx, (province, (lat, lon, region)) in enumerate(PROVINCES.items(), 1):
        print(f"🌲 [{idx}/{total}] Đang phân tích độ cao {province} ({lat:.2f},{lon:.2f})...", end="")
        
        elevation = get_elevation(lat, lon)
        
        if elevation is not None:
            elevation_data.append({
                'province': province,
                'region': region,
                'latitude': lat,
                'longitude': lon,
                'elevation': elevation
            })
            print(f" ✅ Độ cao: {elevation:.2f} m")
        else:
            print(f" ❌ Thất bại lấy dữ liệu độ cao.")

        time.sleep(0.5)  # Delay nhẹ giữa các request

    return elevation_data

def save_elevation_data(data):
    """Lưu dữ liệu độ cao"""
    
    if not data:
        print("❌ Không có dữ liệu độ cao để lưu!")
        return None
        
    df = pd.DataFrame(data)
    
    os.makedirs('data/raw', exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filepath = f'data/raw/vietnam_elevation_{timestamp}.csv'
    
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print(f"✅ ĐÃ LƯU DỮ LIỆU ĐỘ CAO THÀNH CÔNG!")
    print(f"📂 File: {filepath}")
    print(f"📊 Số tỉnh: {len(df)}")
    
    return filepath

if __name__ == "__main__":
    soil_data = collect_all_elevation_data()
    
    if soil_data:
        save_elevation_data(soil_data)
    else:
        print("❌ Quá trình thu thập độ cao thất bại.")