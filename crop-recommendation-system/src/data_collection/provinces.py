"""
Script này tạo ra file CSV chứa thông tin tọa độ và vùng miền của các tỉnh/thành phố 
từ dữ liệu hardcode để sử dụng trong các bước thu thập dữ liệu (weather, soil)
và trực quan hóa (visualization).
"""

import pandas as pd
import os

# Danh sách 63 tỉnh thành Việt Nam và tọa độ (Lat, Lon) cùng Vùng địa lý
# Dữ liệu này được sử dụng chung bởi collect_weather.py và collect_soil.py
PROVINCES_63 = {
    # Miền Bắc
    "Hà Nội": (21.0285, 105.8542, "Đồng bằng sông Hồng"),
    "Hải Phòng": (20.8449, 106.6881, "Đồng bằng sông Hồng"),
    "Hải Dương": (20.9373, 106.3145, "Đồng bằng sông Hồng"),
    "Hưng Yên": (20.6464, 106.0511, "Đồng bằng sông Hồng"),
    "Hà Nam": (20.5835, 105.9230, "Đồng bằng sông Hồng"),
    "Nam Định": (20.4388, 106.1621, "Đồng bằng sông Hồng"),
    "Thái Bình": (20.4463, 106.3365, "Đồng bằng sông Hồng"),
    "Ninh Bình": (20.2506, 105.9745, "Đồng bằng sông Hồng"),
    "Quảng Ninh": (20.9500, 107.4000, "Đông Bắc Bộ"),
    "Lạng Sơn": (21.8417, 106.7725, "Đông Bắc Bộ"),
    "Cao Bằng": (22.6667, 106.3167, "Đông Bắc Bộ"),
    "Bắc Kạn": (22.4000, 105.8450, "Đông Bắc Bộ"),
    "Thái Nguyên": (21.5861, 105.8450, "Đông Bắc Bộ"),
    "Bắc Giang": (21.2721, 106.2081, "Đông Bắc Bộ"),
    "Bắc Ninh": (21.1897, 106.0772, "Đồng bằng sông Hồng"),
    "Lào Cai": (22.4833, 103.9667, "Tây Bắc Bộ"),
    "Điện Biên": (21.3917, 103.0239, "Tây Bắc Bộ"),
    "Lai Châu": (22.2500, 103.1667, "Tây Bắc Bộ"),
    "Sơn La": (21.3333, 104.0000, "Tây Bắc Bộ"),
    "Yên Bái": (21.7000, 104.5000, "Tây Bắc Bộ"),
    "Hoà Bình": (20.8167, 105.3333, "Tây Bắc Bộ"),
    "Phú Thọ": (21.3500, 105.2833, "Đông Bắc Bộ"),
    "Vĩnh Phúc": (21.3000, 105.6000, "Đồng bằng sông Hồng"),
    "Tuyên Quang": (21.8000, 105.2000, "Đông Bắc Bộ"),
    "Hà Giang": (22.8167, 105.0000, "Đông Bắc Bộ"),
    # Miền Trung
    "Thanh Hóa": (19.8000, 105.7833, "Bắc Trung Bộ"),
    "Nghệ An": (18.6667, 105.6667, "Bắc Trung Bộ"),
    "Hà Tĩnh": (18.3500, 105.6500, "Bắc Trung Bộ"),
    "Quảng Bình": (17.5000, 106.3333, "Bắc Trung Bộ"),
    "Quảng Trị": (16.8333, 107.0000, "Bắc Trung Bộ"),
    "Thừa Thiên Huế": (16.4689, 107.5750, "Bắc Trung Bộ"),
    "Đà Nẵng": (16.0544, 108.2022, "Nam Trung Bộ"),
    "Quảng Nam": (15.5500, 108.0000, "Nam Trung Bộ"),
    "Quảng Ngãi": (15.1167, 108.7333, "Nam Trung Bộ"),
    "Bình Định": (14.0000, 108.9333, "Nam Trung Bộ"),
    "Phú Yên": (13.3333, 109.1500, "Nam Trung Bộ"),
    "Khánh Hòa": (12.2500, 109.1833, "Nam Trung Bộ"),
    "Ninh Thuận": (11.5667, 108.8500, "Nam Trung Bộ"),
    "Bình Thuận": (10.9333, 108.0167, "Nam Trung Bộ"),
    "Kon Tum": (14.3333, 107.8333, "Tây Nguyên"),
    "Gia Lai": (13.7833, 108.2500, "Tây Nguyên"),
    "Đắk Lắk": (12.6667, 108.2500, "Tây Nguyên"),
    "Đắk Nông": (12.1000, 107.8000, "Tây Nguyên"),
    "Lâm Đồng": (11.5000, 108.0000, "Tây Nguyên"),
    # Miền Nam
    "Bình Phước": (11.7000, 106.8833, "Đông Nam Bộ"),
    "Tây Ninh": (11.3333, 106.2500, "Đông Nam Bộ"),
    "Bình Dương": (11.0000, 106.7500, "Đông Nam Bộ"),
    "Đồng Nai": (10.9333, 107.0000, "Đông Nam Bộ"),
    "Bà Rịa - Vũng Tàu": (10.3667, 107.1667, "Đông Nam Bộ"),
    "TP. Hồ Chí Minh": (10.8231, 106.6297, "Đông Nam Bộ"),
    "Long An": (10.6000, 106.2500, "Đồng bằng sông Cửu Long"),
    "Tiền Giang": (10.4000, 106.3333, "Đồng bằng sông Cửu Long"),
    "Bến Tre": (10.2333, 106.3833, "Đồng bằng sông Cửu Long"),
    "Trà Vinh": (9.9333, 106.3333, "Đồng bằng sông Cửu Long"),
    "Vĩnh Long": (10.2500, 105.9667, "Đồng bằng sông Cửu Long"),
    "Đồng Tháp": (10.4667, 105.6500, "Đồng bằng sông Cửu Long"),
    "An Giang": (10.3833, 105.1500, "Đồng bằng sông Cửu Long"),
    "Kiên Giang": (10.0000, 105.0000, "Đồng bằng sông Cửu Long"),
    "Cần Thơ": (10.0333, 105.7833, "Đồng bằng sông Cửu Long"),
    "Hậu Giang": (9.7833, 105.5000, "Đồng bằng sông Cửu Long"),
    "Sóc Trăng": (9.6000, 105.9833, "Đồng bằng sông Cửu Long"),
    "Bạc Liêu": (9.3000, 105.6667, "Đồng bằng sông Cửu Long"),
    "Cà Mau": (9.1667, 105.1500, "Đồng bằng sông Cửu Long")
}

def create_provinces_dataframe():
    """Chuyển đổi dictionary thành DataFrame."""
    
    data_list = []
    for province, (lat, lon, region) in PROVINCES_63.items():
        data_list.append({
            'province': province,
            'latitude': lat,
            'longitude': lon,
            'region': region
        })
        
    df = pd.DataFrame(data_list)
    return df

def main():
    df = create_provinces_dataframe()
    
    # ⚠️ SỬ DỤNG ĐƯỜNG DẪN TUYỆT ĐỐI (Dứt điểm lỗi này)
    # Xác định thư mục gốc của dự án
    # (Đảm bảo code này chạy đúng từ src/data_collection/provinces.py)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..', '..')) 
    
    # Xây dựng đường dẫn tuyệt đối đến data/raw/provinces.csv
    output_dir = os.path.join(project_root, 'data', 'raw')
    os.makedirs(output_dir, exist_ok=True)
    
    # Lưu file
    output_path = os.path.join(output_dir, 'provinces.csv')
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"✅ Đã tạo và lưu file tọa độ tỉnh thành công tại: {output_path}")

if __name__ == "__main__":
    main()