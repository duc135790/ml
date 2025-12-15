"""
Kết hợp tất cả nguồn dữ liệu (Thời tiết, Thổ nhưỡng, ĐỘ CAO) thành một dataset tổng hợp 
và tạo dataset huấn luyện cho Machine Learning.
"""

import pandas as pd
import os
import glob
from datetime import datetime


def load_latest_file(pattern):
    """Tải file mới nhất theo pattern"""
    files = glob.glob(pattern)
    if not files:
        return None
    latest_file = max(files, key=os.path.getctime)
    return pd.read_csv(latest_file, encoding='utf-8-sig')


def merge_all_data():
    """Kết hợp dữ liệu thời tiết, đất, độ cao và cây trồng"""
    
    print("🔄 BẮT ĐẦU KẾT HỢP DỮ LIỆU (Bao gồm Độ Cao)")
    print("=" * 60)
    
    # 1. Load dữ liệu thời tiết
    print("📥 Đang tải dữ liệu thời tiết...")
    df_weather = load_latest_file('data/raw/vietnam_weather_*.csv')
    if df_weather is None:
        print("❌ Không tìm thấy file thời tiết! Hãy chạy collect_weather.py.")
        return None, None, None
    print(f"    ✅ Đã tải {len(df_weather)} tỉnh")
    
    # 2. Load dữ liệu đất
    print("📥 Đang tải dữ liệu thổ nhưỡng...")
    df_soil = load_latest_file('data/raw/vietnam_soil_*.csv')
    if df_soil is None:
        print("❌ Không tìm thấy file thổ nhưỡng! Hãy chạy collect_soil.py.")
        return None, None, None
    print(f"    ✅ Đã tải {len(df_soil)} tỉnh")
    
    # 3. Load dữ liệu độ cao (NEW)
    print("📥 Đang tải dữ liệu độ cao...")
    df_elevation = load_latest_file('data/raw/vietnam_elevation_*.csv')
    if df_elevation is None:
        print("❌ Không tìm thấy file độ cao! Hãy chạy collect_elevation.py.")
        # Không dừng lại, vẫn tiếp tục merge các dữ liệu khác
    else:
        print(f"    ✅ Đã tải {len(df_elevation)} tỉnh")

    # 4. Load dữ liệu cây trồng
    print("📥 Đang tải dữ liệu cây trồng...")
    try:
        df_crops = pd.read_csv('data/raw/crop_requirements.csv', encoding='utf-8-sig')
        print(f"    ✅ Đã tải {len(df_crops)} loại cây trồng")
    except FileNotFoundError:
        print("❌ Không tìm thấy file crop_requirements.csv! Hãy chạy prepare_crop_requirements.py.")
        return None, None, None
    
    # 5. Merge thời tiết, đất và độ cao
    print("\n🔗 Đang kết hợp dữ liệu...")
    
    # Merge Weather and Soil
    # SỬA LỖI KEYERROR: Đã đổi tên cột đất sang viết thường (organic_carbon, nitrogen,...)
    soil_cols_to_merge = ['province', 'pH', 'organic_carbon', 'nitrogen', 'clay', 'sand', 'CEC'] 
    df_merged = df_weather.merge(
        df_soil[soil_cols_to_merge], 
        on='province',
        how='left'
    )
    
    # Merge Elevation (NEW)
    if df_elevation is not None:
        df_merged = df_merged.merge(
            df_elevation[['province', 'elevation']], 
            on='province',
            how='left'
        )
    
    # 6. Tạo cột đặc trưng bổ sung
    # SỬA LỖI KEYERROR: Bỏ qua việc tính 'temp_range' vì cột 'temp_max' và 'temp_min' không tồn tại
    
    # Dùng df_merged.columns để in ra các cột (chỉ để debug, không cần thiết trong sản phẩm)
    # print(f"DEBUG: Cột sau merge: {df_merged.columns.tolist()}") 
    
    # **Loại bỏ:** df_merged['temp_range'] = df_merged['temp_max'] - df_merged['temp_min']
    
    df_merged['is_high_humidity'] = (df_merged['humidity'] > 80).astype(int)
    df_merged['is_acidic_soil'] = ((df_merged['pH'] < 6.0) & df_merged['pH'].notna()).astype(int)
    
    # 7. Lưu dữ liệu đã merge
    os.makedirs('data/processed', exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'data/processed/vietnam_agriculture_data_{timestamp}.csv'
    
    df_merged.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"✅ Đã kết hợp thành công!")
    print(f"📂 File: {output_file}")
    print(f"📊 Kích thước: {df_merged.shape}")
    print(f"📋 Các cột: {', '.join(df_merged.columns[:10])}...")
    
    # 8. Thống kê missing values
    print("\n🔍 KIỂM TRA DỮ LIỆU THIẾU:")
    missing = df_merged.isnull().sum()
    missing_data = missing[missing > 0]
    
    if not missing_data.empty:
        print("--- Cột có dữ liệu thiếu ---")
        print(missing_data)
        print("⚠️ Có dữ liệu thiếu, có thể do lỗi API SoilGrids hoặc Elevation.")
    else:
        print("    ✅ Không có dữ liệu thiếu!")
    
    return df_merged, df_crops, output_file


def create_recommendation_dataset(df_merged, df_crops):
    """
    Tạo dataset training cho model ML
    Mỗi dòng = 1 tỉnh + 1 cây trồng + nhãn (có phù hợp không)
    """
    
    print("\n🧠 TẠO DATASET CHO MACHINE LEARNING")
    print("=" * 60)
    
    training_data = []
    
    # Chỉ xem xét các hàng trong df_merged mà không có giá trị pH, temp, elevation bị thiếu
    df_clean = df_merged.dropna(subset=['temperature', 'humidity', 'pH', 'elevation'])
    
    print(f"    (Sử dụng {len(df_clean)}/{len(df_merged)} tỉnh có dữ liệu đầy đủ cho các thuộc tính chính)")
    
    for _, province_row in df_clean.iterrows():
        for _, crop_row in df_crops.iterrows():
            
            # --- KIỂM TRA ĐIỀU KIỆN PHÙ HỢP (IS_SUITABLE) ---
            # Đây là logic phân loại nhị phân. Bổ sung kiểm tra Elevation
            is_suitable = (
                (province_row['temperature'] >= crop_row['temp_min']) &
                (province_row['temperature'] <= crop_row['temp_max']) &
                (province_row['humidity'] >= crop_row['humidity_min']) &
                (province_row['humidity'] <= crop_row['humidity_max']) &
                (province_row['pH'] >= crop_row['ph_min']) &
                (province_row['pH'] <= crop_row['ph_max']) &
                # KIỂM TRA ĐỘ CAO (Giả định cây trồng có khoảng độ cao phù hợp)
                (province_row['elevation'] >= crop_row.get('elevation_min', -9999)) & 
                (province_row['elevation'] <= crop_row.get('elevation_max', 9999))
            )
            
            # --- TÍNH ĐIỂM PHÙ HỢP (SUITABILITY_SCORE) ---
            temp_score = 100 - abs(province_row['temperature'] - crop_row['temp_optimal']) * 10
            ph_score = 100 - abs(province_row['pH'] - crop_row['ph_optimal']) * 20
            
            suitability_score = (temp_score + ph_score) / 2
            suitability_score = max(0, min(100, suitability_score))
            
            # --- TẠO MẪU DỮ LIỆU ---
            training_data.append({
                'province': province_row['province'],
                'region': province_row['region'],
                'crop_name': crop_row['crop_name'],
                'crop_type': crop_row['crop_type'],
                
                # Features từ môi trường
                'temperature': province_row['temperature'],
                'humidity': province_row['humidity'],
                'pressure': province_row['pressure'],
                'wind_speed': province_row['wind_speed'],
                'elevation': province_row['elevation'], 
                
                # Features từ đất
                'pH': province_row['pH'],
                'organic_carbon': province_row['organic_carbon'], # Đã sửa
                'nitrogen': province_row['nitrogen'],             # Đã sửa
                'clay': province_row['clay'],                     # Đã sửa
                'sand': province_row['sand'],                     # Đã sửa
                
                # Labels
                'is_suitable': int(is_suitable),
                'suitability_score': round(suitability_score, 2)
            })
    
    df_training = pd.DataFrame(training_data)
    
    # Lưu file
    output_file = f'data/final/crop_recommendation_dataset_{datetime.now().strftime("%Y%m%d")}.csv'
    os.makedirs('data/final', exist_ok=True)
    df_training.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"✅ Đã tạo dataset training!")
    print(f"📂 File: {output_file}")
    print(f"📊 Số mẫu: {len(df_training):,} (= {len(df_clean)} tỉnh × {len(df_crops)} cây trồng)")
    print(f"    • Phù hợp: {df_training['is_suitable'].sum():,} mẫu ({df_training['is_suitable'].mean()*100:.1f}%)")
    print(f"    • Không phù hợp: {(~df_training['is_suitable'].astype(bool)).sum():,} mẫu")
    
    return df_training, output_file


if __name__ == "__main__":
    # Merge dữ liệu cơ bản
    df_merged, df_crops, _ = merge_all_data()
    
    # Tạo dataset training
    if df_merged is not None and df_crops is not None:
        df_training, training_file = create_recommendation_dataset(df_merged, df_crops)
        
        print("\n" + "=" * 60)
        print("🎉 HOÀN THÀNH XỬ LÝ DỮ LIỆU!")
        print("=" * 60)