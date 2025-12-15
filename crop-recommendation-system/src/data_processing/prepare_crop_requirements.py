"""
Chuẩn bị dữ liệu yêu cầu sinh trưởng của cây trồng
Dữ liệu từ FAO ECOCROP và kiến thức chuyên gia
"""

import pandas as pd
import os


def create_crop_requirements():
    """Tạo bảng yêu cầu sinh trưởng của các cây trồng phổ biến VN"""
    
    crops_data = [
        # Cây lương thực
        {
            'crop_name': 'Lúa nước',
            'crop_type': 'Lương thực',
            'temp_min': 20, 'temp_optimal': 25, 'temp_max': 35,
            'rainfall_min': 1200, 'rainfall_optimal': 1800, 'rainfall_max': 2500,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Phù sa, đất bùn',
            'humidity_min': 70, 'humidity_max': 90,
            'suitable_regions': 'ĐBSCL, Đồng bằng sông Hồng, Duyên hải miền Trung'
        },
        {
            'crop_name': 'Ngô',
            'crop_type': 'Lương thực',
            'temp_min': 18, 'temp_optimal': 24, 'temp_max': 32,
            'rainfall_min': 600, 'rainfall_optimal': 900, 'rainfall_max': 1400,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Đất thịt pha cát, thoát nước tốt',
            'humidity_min': 60, 'humidity_max': 85,
            'suitable_regions': 'Tây Nguyên, Tây Bắc, Đông Bắc'
        },
        
        # Cây công nghiệp
        {
            'crop_name': 'Cà phê Robusta',
            'crop_type': 'Công nghiệp',
            'temp_min': 22, 'temp_optimal': 25, 'temp_max': 28,
            'rainfall_min': 1800, 'rainfall_optimal': 2200, 'rainfall_max': 3000,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.0,
            'soil_type': 'Đất đỏ bazan',
            'humidity_min': 70, 'humidity_max': 85,
            'suitable_regions': 'Tây Nguyên'
        },
        {
            'crop_name': 'Cà phê Arabica',
            'crop_type': 'Công nghiệp',
            'temp_min': 18, 'temp_optimal': 22, 'temp_max': 25,
            'rainfall_min': 1500, 'rainfall_optimal': 2000, 'rainfall_max': 2500,
            'ph_min': 5.5, 'ph_optimal': 6.0, 'ph_max': 6.5,
            'soil_type': 'Đất bazan, độ cao >800m',
            'humidity_min': 65, 'humidity_max': 80,
            'suitable_regions': 'Lâm Đồng, Tây Nguyên cao'
        },
        {
            'crop_name': 'Cao su',
            'crop_type': 'Công nghiệp',
            'temp_min': 24, 'temp_optimal': 27, 'temp_max': 32,
            'rainfall_min': 2000, 'rainfall_optimal': 2500, 'rainfall_max': 4000,
            'ph_min': 4.5, 'ph_optimal': 5.5, 'ph_max': 6.5,
            'soil_type': 'Đất đỏ, đất xám',
            'humidity_min': 75, 'humidity_max': 90,
            'suitable_regions': 'Tây Nguyên, Đông Nam Bộ'
        },
        {
            'crop_name': 'Chè',
            'crop_type': 'Công nghiệp',
            'temp_min': 18, 'temp_optimal': 22, 'temp_max': 28,
            'rainfall_min': 1500, 'rainfall_optimal': 2000, 'rainfall_max': 2500,
            'ph_min': 4.5, 'ph_optimal': 5.5, 'ph_max': 6.0,
            'soil_type': 'Đất feralit vàng đỏ, thoát nước tốt',
            'humidity_min': 70, 'humidity_max': 85,
            'suitable_regions': 'Tây Bắc, Lâm Đồng, Đông Bắc'
        },
        {
            'crop_name': 'Tiêu',
            'crop_type': 'Công nghiệp',
            'temp_min': 23, 'temp_optimal': 26, 'temp_max': 30,
            'rainfall_min': 2000, 'rainfall_optimal': 2500, 'rainfall_max': 3500,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.0,
            'soil_type': 'Đất đỏ bazan, thoát nước tốt',
            'humidity_min': 75, 'humidity_max': 85,
            'suitable_regions': 'Tây Nguyên, Đông Nam Bộ'
        },
        
        # Cây ăn quả
        {
            'crop_name': 'Xoài',
            'crop_type': 'Ăn quả',
            'temp_min': 24, 'temp_optimal': 28, 'temp_max': 35,
            'rainfall_min': 600, 'rainfall_optimal': 1200, 'rainfall_max': 2000,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Đất pha cát, thoát nước tốt',
            'humidity_min': 60, 'humidity_max': 80,
            'suitable_regions': 'ĐBSCL, Nam Trung Bộ, Đông Nam Bộ'
        },
        {
            'crop_name': 'Chuối',
            'crop_type': 'Ăn quả',
            'temp_min': 22, 'temp_optimal': 28, 'temp_max': 35,
            'rainfall_min': 1200, 'rainfall_optimal': 2000, 'rainfall_max': 3000,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5, # Đã sửa lỗi cú pháp ph: ph'ph_min'
            'soil_type': 'Đất phù sa, giàu dinh dưỡng',
            'humidity_min': 70, 'humidity_max': 90,
            'suitable_regions': 'ĐBSCL, Tây Nguyên, Nam Trung Bộ'
        },
        {
            'crop_name': 'Cam quýt',
            'crop_type': 'Ăn quả',
            'temp_min': 20, 'temp_optimal': 25, 'temp_max': 32,
            'rainfall_min': 1200, 'rainfall_optimal': 1600, 'rainfall_max': 2200,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.0,
            'soil_type': 'Đất thịt nhẹ, thoát nước tốt',
            'humidity_min': 65, 'humidity_max': 85,
            'suitable_regions': 'Bắc Trung Bộ, Tây Bắc, Đông Bắc'
        },
        {
            'crop_name': 'Nhãn',
            'crop_type': 'Ăn quả',
            'temp_min': 20, 'temp_optimal': 26, 'temp_max': 32,
            'rainfall_min': 1200, 'rainfall_optimal': 1600, 'rainfall_max': 2000,
            'ph_min': 5.5, 'ph_optimal': 6.0, 'ph_max': 7.0,
            'soil_type': 'Đất thịt pha cát',
            'humidity_min': 70, 'humidity_max': 85,
            'suitable_regions': 'Đồng bằng sông Hồng, ĐBSCL'
        },
        {
            'crop_name': 'Bưởi',
            'crop_type': 'Ăn quả',
            'temp_min': 22, 'temp_optimal': 27, 'temp_max': 33,
            'rainfall_min': 1200, 'rainfall_optimal': 1800, 'rainfall_max': 2500,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Đất phù sa, giàu mùn',
            'humidity_min': 70, 'humidity_max': 85,
            'suitable_regions': 'ĐBSCL, Nam Trung Bộ'
        },
        
        # Rau màu
        {
            'crop_name': 'Rau ăn lá',
            'crop_type': 'Rau màu',
            'temp_min': 15, 'temp_optimal': 22, 'temp_max': 28,
            'rainfall_min': 600, 'rainfall_optimal': 1000, 'rainfall_max': 1500,
            'ph_min': 6.0, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Đất mùn, tơi xốp',
            'humidity_min': 65, 'humidity_max': 85,
            'suitable_regions': 'Lâm Đồng, Đồng bằng sông Hồng, vùng cao'
        },
        {
            'crop_name': 'Khoai tây',
            'crop_type': 'Rau màu',
            'temp_min': 15, 'temp_optimal': 20, 'temp_max': 25,
            'rainfall_min': 500, 'rainfall_optimal': 800, 'rainfall_max': 1200,
            'ph_min': 5.0, 'ph_optimal': 6.0, 'ph_max': 6.5,
            'soil_type': 'Đất thịt pha cát, thoát nước tốt',
            'humidity_min': 60, 'humidity_max': 80,
            'suitable_regions': 'Lâm Đồng, Tây Bắc, Đông Bắc'
        },
        {
            'crop_name': 'Cà chua',
            'crop_type': 'Rau màu',
            'temp_min': 18, 'temp_optimal': 24, 'temp_max': 30,
            'rainfall_min': 600, 'rainfall_optimal': 900, 'rainfall_max': 1300,
            'ph_min': 6.0, 'ph_optimal': 6.5, 'ph_max': 7.0,
            'soil_type': 'Đất thịt pha cát, giàu mùn',
            'humidity_min': 60, 'humidity_max': 80,
            'suitable_regions': 'Lâm Đồng, Tây Nguyên, vùng cao'
        },
        
        # Cây khác
        {
            'crop_name': 'Mía',
            'crop_type': 'Công nghiệp',
            'temp_min': 20, 'temp_optimal': 28, 'temp_max': 35,
            'rainfall_min': 1200, 'rainfall_optimal': 1800, 'rainfall_max': 2500,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.5,
            'soil_type': 'Đất phù sa, đất đỏ',
            'humidity_min': 70, 'humidity_max': 85,
            'suitable_regions': 'ĐBSCL, Nam Trung Bộ, Đông Nam Bộ'
        },
        {
            'crop_name': 'Điều',
            'crop_type': 'Công nghiệp',
            'temp_min': 24, 'temp_optimal': 28, 'temp_max': 35,
            'rainfall_min': 1000, 'rainfall_optimal': 1500, 'rainfall_max': 2000,
            'ph_min': 5.0, 'ph_optimal': 6.0, 'ph_max': 7.0,
            'soil_type': 'Đất cát pha, đất nghèo',
            'humidity_min': 65, 'humidity_max': 80,
            'suitable_regions': 'Đông Nam Bộ, Nam Trung Bộ'
        },
        {
            'crop_name': 'Sầu riêng',
            'crop_type': 'Ăn quả',
            'temp_min': 24, 'temp_optimal': 28, 'temp_max': 32,
            'rainfall_min': 1800, 'rainfall_optimal': 2500, 'rainfall_max': 3500,
            'ph_min': 5.5, 'ph_optimal': 6.5, 'ph_max': 7.0,
            'soil_type': 'Đất thịt pha, giàu dinh dưỡng',
            'humidity_min': 75, 'humidity_max': 90,
            'suitable_regions': 'ĐBSCL, Tây Nguyên, Đông Nam Bộ'
        }
    ]
    
    return pd.DataFrame(crops_data)


def save_crop_data():
    """Lưu dữ liệu cây trồng"""
    
    df = create_crop_requirements()
    
    os.makedirs('data/raw', exist_ok=True)
    
    filepath = 'data/raw/crop_requirements.csv'
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    print("🌾 TẠO DỮ LIỆU YÊU CẦU CÂY TRỒNG")
    print("=" * 60)
    print(f"✅ Đã tạo dữ liệu {len(df)} loại cây trồng")
    print(f"📂 File: {filepath}")
    
    print("\n📊 PHÂN LOẠI CÂY TRỒNG:")
    print(df['crop_type'].value_counts())
    
    return filepath


if __name__ == "__main__":
    save_crop_data()