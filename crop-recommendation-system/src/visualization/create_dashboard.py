"""Tạo dashboard trực quan"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# --- CẤU HÌNH ĐƯỜNG DẪN & TÊN FILE ---
# ⚠️ Tên file dữ liệu cuối cùng của bạn đã được xác nhận
DATA_FILE_NAME = 'crop_recommendation_dataset_20251106.csv' 
# File tọa độ tỉnh đã được tạo và xác nhận tên/vị trí
PROVINCES_FILE_NAME = 'provinces.csv' 

# Xác định thư mục gốc của dự án để đảm bảo đường dẫn tuyệt đối (D:\ML\crop-recommendation-system)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Đảm bảo thư mục outputs tồn tại
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, 'outputs')
os.makedirs(OUTPUTS_DIR, exist_ok=True)

# 1. Load dữ liệu chính
DATA_PATH = os.path.join(PROJECT_ROOT, 'data', 'final', DATA_FILE_NAME)
try:
    df = pd.read_csv(DATA_PATH)
    print(f"✅ Đã tải {len(df):,} mẫu dữ liệu để trực quan hóa.")
except FileNotFoundError:
    print(f"❌ LỖI: Không tìm thấy file dữ liệu tại {DATA_PATH}. Vui lòng kiểm tra lại tên file.")
    exit()

# 2. Load và Merge dữ liệu Tọa độ
PROVINCES_PATH = os.path.join(PROJECT_ROOT, 'data', 'raw', PROVINCES_FILE_NAME)
try:
    df_provinces = pd.read_csv(PROVINCES_PATH, encoding='utf-8')
    print(f"✅ Đã tìm thấy tọa độ tại: {PROVINCES_PATH}")
        
except FileNotFoundError:
    # Nếu vẫn lỗi, in ra đường dẫn tuyệt đối để xác nhận lại
    print(f"❌ LỖI: Không tìm thấy file tọa độ tỉnh tại {PROVINCES_PATH}. Vui lòng kiểm tra thư mục data/raw/.")
    exit()

# Chuẩn bị dữ liệu tỉnh (chỉ lấy tỉnh, lat, lon)
df_provinces = df_provinces[['province', 'latitude', 'longitude']].drop_duplicates()

# Merge dữ liệu chính với tọa độ dựa trên cột 'province'
df_merged = pd.merge(df, df_provinces, on='province', how='left')

# Dữ liệu duy nhất cho mỗi tỉnh (đã có tọa độ)
df_unique = df_merged.drop_duplicates('province').dropna(subset=['latitude', 'longitude'])

# --- BƯỚC TRỰC QUAN HÓA ---

# 1. Bản đồ nhiệt độ Việt Nam
fig_map = px.scatter_geo(
    df_unique,
    lat='latitude',
    lon='longitude',
    color='temperature',
    size='humidity',
    hover_name='province',
    title='1. Bản đồ Nhiệt độ & Độ ẩm Việt Nam',
    color_continuous_scale='RdYlBu_r'
)
fig_map.update_geos(
    scope='asia', 
    projection_type='natural earth', 
    center={'lat': 16, 'lon': 107}, 
    lataxis_range=[8, 24], 
    lonaxis_range=[100, 115]
)
fig_map.write_html(os.path.join(OUTPUTS_DIR, 'vietnam_weather_map.html'))
print("✅ Đã tạo 'vietnam_weather_map.html'")


# 2. Biểu đồ cây trồng phù hợp theo vùng
suitable_crops = df_merged[df_merged['is_suitable']==1].groupby(['region', 'crop_name']).size().reset_index(name='count')
fig_crops = px.sunburst(
    suitable_crops,
    path=['region', 'crop_name'],
    values='count',
    title='2. Phân bố Cây trồng phù hợp theo Vùng miền'
)
fig_crops.write_html(os.path.join(OUTPUTS_DIR, 'crops_by_region.html'))
print("✅ Đã tạo 'crops_by_region.html'")

print("\n🎉 Đã hoàn thành Giai đoạn Trực quan hóa tại thư mục outputs/")