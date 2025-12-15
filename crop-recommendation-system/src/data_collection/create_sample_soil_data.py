"""
Script TẠO DỮ LIỆU THỔ NHƯỠNG MẪU (Sample Soil Data) cho 63 tỉnh/thành phố của Việt Nam.

Dữ liệu được ước tính dựa trên đặc điểm thổ nhưỡng đặc trưng của từng vùng miền 
(tham khảo từ các nghiên cứu thực tế về đất nông nghiệp tại Việt Nam).
Mục đích: Cung cấp dữ liệu thay thế khi API SoilGrids gặp sự cố.
"""
import pandas as pd
import random
import os
from datetime import datetime

# Tọa độ trung tâm các tỉnh Việt Nam (dùng để gán giá trị theo địa lý)
PROVINCE_COORDS = {
    'Hà Nội': (21.03, 105.85), 'Hải Phòng': (20.84, 106.69),
    'Hải Dương': (20.94, 106.31), 'Hưng Yên': (20.65, 106.05),
    'Hà Nam': (20.58, 105.92), 'Nam Định': (20.44, 106.16),
    'Thái Bình': (20.45, 106.34), 'Ninh Bình': (20.25, 105.97),
    'Quảng Ninh': (20.95, 107.40), 'Lạng Sơn': (21.84, 106.77),
    'Cao Bằng': (22.67, 106.32), 'Bắc Kạn': (22.40, 105.84),
    'Thái Nguyên': (21.59, 105.84), 'Bắc Giang': (21.27, 106.21),
    'Bắc Ninh': (21.19, 106.08), 'Lào Cai': (22.48, 103.97),
    'Điện Biên': (21.39, 103.02), 'Lai Châu': (22.25, 103.17),
    'Sơn La': (21.33, 104.00), 'Yên Bái': (21.70, 104.50),
    'Hoà Bình': (20.82, 105.33), 'Phú Thọ': (21.35, 105.28),
    'Vĩnh Phúc': (21.30, 105.60), 'Tuyên Quang': (21.80, 105.20),
    'Hà Giang': (22.82, 105.00), 'Thanh Hóa': (19.80, 105.78),
    'Nghệ An': (18.67, 105.67), 'Hà Tĩnh': (18.35, 105.65),
    'Quảng Bình': (17.50, 106.33), 'Quảng Trị': (16.83, 107.00),
    'Thừa Thiên Huế': (16.47, 107.58), 'Đà Nẵng': (16.05, 108.20),
    'Quảng Nam': (15.55, 108.00), 'Quảng Ngãi': (15.12, 108.73),
    'Bình Định': (14.00, 108.93), 'Phú Yên': (13.33, 109.15),
    'Khánh Hòa': (12.25, 109.18), 'Ninh Thuận': (11.57, 108.85),
    'Bình Thuận': (10.93, 108.02), 'Kon Tum': (14.33, 107.83),
    'Gia Lai': (13.78, 108.25), 'Đắk Lắk': (12.67, 108.25),
    'Đắk Nông': (12.10, 107.80), 'Lâm Đồng': (11.50, 108.00),
    'Bình Phước': (11.70, 106.88), 'Tây Ninh': (11.33, 106.25),
    'Bình Dương': (11.00, 106.75), 'Đồng Nai': (10.93, 107.00),
    'Bà Rịa - Vũng Tàu': (10.37, 107.17), 'TP. Hồ Chí Minh': (10.82, 106.63),
    'Long An': (10.60, 106.25), 'Tiền Giang': (10.40, 106.33),
    'Bến Tre': (10.23, 106.38), 'Trà Vinh': (9.93, 106.33),
    'Vĩnh Long': (10.25, 105.97), 'Đồng Tháp': (10.47, 105.65),
    'An Giang': (10.38, 105.15), 'Kiên Giang': (10.00, 105.00),
    'Cần Thơ': (10.03, 105.78), 'Hậu Giang': (9.78, 105.50),
    'Sóc Trăng': (9.60, 105.98), 'Bạc Liêu': (9.30, 105.67),
    'Cà Mau': (9.17, 105.15)
}

# Đặc điểm đất theo vùng (từ tài liệu khoa học)
# Đơn vị: pH (độ), OC (g/kg), N (g/kg), Clay/Sand (%), CEC (cmol(+)/kg)
REGION_CHARACTERISTICS = {
    'Đồng bằng sông Hồng': {
        'pH': (6.0, 7.2), 'OC': (1.5, 2.5), 'N': (0.10, 0.20),
        'Clay': (25, 40), 'Sand': (30, 50), 'CEC': (15, 25)
    },
    'Đông Bắc': {
        'pH': (5.5, 6.5), 'OC': (2.0, 3.5), 'N': (0.15, 0.25),
        'Clay': (30, 45), 'Sand': (25, 40), 'CEC': (18, 28)
    },
    'Tây Bắc': {
        'pH': (5.0, 6.0), 'OC': (2.5, 4.0), 'N': (0.18, 0.30),
        'Clay': (35, 50), 'Sand': (20, 35), 'CEC': (20, 30)
    },
    'Trung Bộ': {
        'pH': (5.5, 7.0), 'OC': (1.5, 3.0), 'N': (0.10, 0.22),
        'Clay': (25, 42), 'Sand': (28, 50), 'CEC': (14, 26)
    },
    'Tây Nguyên': {
        # Đất đỏ Bazan giàu dinh dưỡng
        'pH': (5.0, 6.5), 'OC': (2.0, 4.5), 'N': (0.15, 0.28),
        'Clay': (38, 60), 'Sand': (15, 30), 'CEC': (22, 35)
    },
    'Đông Nam Bộ': {
        'pH': (5.5, 6.8), 'OC': (1.5, 3.0), 'N': (0.12, 0.20),
        'Clay': (28, 45), 'Sand': (30, 48), 'CEC': (16, 26)
    },
    'ĐBSCL': {
        # Đất phù sa, thường có pH cao hơn
        'pH': (6.5, 7.8), 'OC': (1.5, 3.2), 'N': (0.10, 0.22),
        'Clay': (18, 35), 'Sand': (38, 58), 'CEC': (14, 26)
    }
}

# Phân loại tỉnh theo vùng
PROVINCE_REGION = {
    # Đồng bằng sông Hồng
    **{p: 'Đồng bằng sông Hồng' for p in [
        'Hà Nội', 'Hải Phòng', 'Hải Dương', 'Hưng Yên', 'Hà Nam',
        'Nam Định', 'Thái Bình', 'Ninh Bình', 'Bắc Ninh', 'Vĩnh Phúc'
    ]},
    # Đông Bắc
    **{p: 'Đông Bắc' for p in [
        'Quảng Ninh', 'Lạng Sơn', 'Cao Bằng', 'Bắc Kạn',
        'Thái Nguyên', 'Bắc Giang'
    ]},
    # Tây Bắc
    **{p: 'Tây Bắc' for p in [
        'Lào Cai', 'Điện Biên', 'Lai Châu', 'Sơn La',
        'Yên Bái', 'Hoà Bình', 'Phú Thọ', 'Tuyên Quang', 'Hà Giang'
    ]},
    # Trung Bộ (Bắc Trung Bộ + Duyên hải Nam Trung Bộ)
    **{p: 'Trung Bộ' for p in [
        'Thanh Hóa', 'Nghệ An', 'Hà Tĩnh', 'Quảng Bình', 'Quảng Trị',
        'Thừa Thiên Huế', 'Đà Nẵng', 'Quảng Nam', 'Quảng Ngãi',
        'Bình Định', 'Phú Yên', 'Khánh Hòa', 'Ninh Thuận', 'Bình Thuận'
    ]},
    # Tây Nguyên
    **{p: 'Tây Nguyên' for p in [
        'Kon Tum', 'Gia Lai', 'Đắk Lắk', 'Đắk Nông', 'Lâm Đồng'
    ]},
    # Đông Nam Bộ
    **{p: 'Đông Nam Bộ' for p in [
        'Bình Phước', 'Tây Ninh', 'Bình Dương', 'Đồng Nai',
        'Bà Rịa - Vũng Tàu', 'TP. Hồ Chí Minh'
    ]},
    # Đồng bằng sông Cửu Long (ĐBSCL)
    **{p: 'ĐBSCL' for p in [
        'Long An', 'Tiền Giang', 'Bến Tre', 'Trà Vinh', 'Vĩnh Long',
        'Đồng Tháp', 'An Giang', 'Kiên Giang', 'Cần Thơ',
        'Hậu Giang', 'Sóc Trăng', 'Bạc Liêu', 'Cà Mau'
    ]}
}


def generate_value(min_val, max_val):
    """
    Tạo giá trị random với phân phối gần chuẩn (Gaussian distribution)
    trong phạm vi min-max để tạo tính ngẫu nhiên nhưng hợp lý.
    """
    mean = (min_val + max_val) / 2
    # Độ lệch chuẩn (std) được đặt bằng 1/6 phạm vi để đảm bảo 99.7% giá trị
    # nằm trong khoảng min-max (theo quy tắc 3-sigma).
    std = (max_val - min_val) / 6 
    value = random.gauss(mean, std)
    
    # Đảm bảo giá trị nằm trong giới hạn
    return round(max(min_val, min(max_val, value)), 2)


def create_sample_data():
    """Tạo dữ liệu thổ nhưỡng mẫu cho tất cả các tỉnh."""
    print("🌍 TẠO DỮ LIỆU THỔ NHƯỠNG MẪU (Sample Soil Data)")
    print("============================================================")
    print("⚠️ Dữ liệu được ước lượng dựa trên đặc điểm vùng miền Việt Nam")
    print("   Đây là dữ liệu TẠM THỜI để tiếp tục dự án.")
    print("============================================================")
    
    soil_data = []
    total_provinces = len(PROVINCE_COORDS)
    
    for i, (province, (lat, lon)) in enumerate(PROVINCE_COORDS.items()):
        # Lấy vùng miền, nếu tỉnh không có trong danh sách sẽ mặc định là Trung Bộ
        region = PROVINCE_REGION.get(province, 'Trung Bộ')
        char = REGION_CHARACTERISTICS[region]
        
        # Tên các cột tương ứng với data thực tế
        row = {
            'province': province,
            'latitude': lat,
            'longitude': lon,
            'region': region,
            'pH': generate_value(*char['pH']),  # Độ pH (độ)
            'organic_carbon': generate_value(*char['OC']), # Carbon hữu cơ (g/kg)
            'nitrogen': generate_value(*char['N']),  # Nitơ tổng số (g/kg)
            'clay': generate_value(*char['Clay']),  # Phần trăm sét (%)
            'sand': generate_value(*char['Sand']),  # Phần trăm cát (%)
            'CEC': generate_value(*char['CEC']) # Khả năng trao đổi Cation (cmol(+)/kg)
        }
        
        # Tính Silt (Bùn)
        silt = 100 - row['clay'] - row['sand']
        row['silt'] = round(max(0, silt), 2) # Đảm bảo Silt không âm
        
        # Kiểm tra tính hợp lệ của Clay + Sand + Silt (đôi khi bị lệch do random)
        if row['clay'] + row['sand'] + row['silt'] > 100.01 or row['clay'] + row['sand'] + row['silt'] < 99.99:
             # Nếu tổng không bằng 100, điều chỉnh lại Sand cho hợp lý
             row['sand'] = round(100 - row['clay'] - row['silt'], 2)
             
        soil_data.append(row)
        
        print(f"   ✅ [{i+1}/{total_provinces}] {province} ({region}): pH={row['pH']:.2f}, OC={row['organic_carbon']:.2f}g/kg, Clay={row['clay']:.1f}%")

    # Lưu file
    df = pd.DataFrame(soil_data)
    os.makedirs('data/raw', exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    # Tên file mới để dễ phân biệt với file API
    filepath = f'data/raw/vietnam_soil_sample_{timestamp}.csv' 
    
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("✅ HOÀN THÀNH TẠO DỮ LIỆU THỔ NHƯỠNG MẪU!")
    print(f"📂 File đã lưu: {filepath}")
    print(f"📊 Số tỉnh: {len(df)}")
    print("\n📈 THỐNG KÊ (Tổng):")
    print(f"   • pH TB: {df['pH'].mean():.2f}")
    print(f"   • Carbon TB: {df['organic_carbon'].mean():.2f} g/kg")
    print(f"   • Clay TB: {df['clay'].mean():.1f}%")
    print("============================================================")
    
    return filepath


if __name__ == "__main__":
    create_sample_data()