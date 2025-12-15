"""Training model Machine Learning để gợi ý cây trồng"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import os
from datetime import datetime


def prepare_features(df):
    """Chuẩn bị features cho model và chuẩn hóa (scaling) dữ liệu số"""
    
    print("🔧 CHUẨN BỊ FEATURES")
    print("=" * 60)
    
    # 1. Chọn features
    numerical_features = [
        'temperature', 'humidity', 'pressure', 'wind_speed',
        'pH', 'organic_carbon', 'nitrogen', 'clay', 'sand', 'elevation'
    ]
    
    # 2. Chuẩn hóa (Scaling) dữ liệu số
    print("   ➡️ Đang chuẩn hóa (StandardScaler) dữ liệu số...")
    scaler = StandardScaler()
    df[numerical_features] = scaler.fit_transform(df[numerical_features])
    
    # 3. Encode categorical variables (Giữ LabelEncoder như code gốc, nhưng OHE tốt hơn)
    print("   ⚠️ Sử dụng LabelEncoder cho 'region' và 'crop_type' (OHE sẽ tốt hơn!)")
    le_region = LabelEncoder()
    le_crop_type = LabelEncoder()
    
    df['region_encoded'] = le_region.fit_transform(df['region'])
    df['crop_type_encoded'] = le_crop_type.fit_transform(df['crop_type'])
    
    # 4. Tập hợp Features cuối cùng
    feature_columns = numerical_features.copy()
    feature_columns.extend(['region_encoded', 'crop_type_encoded'])
    
    # X và y
    X = df[feature_columns]
    y = df['is_suitable']
    
    print(f"✅ Features: {len(feature_columns)} cột")
    print(f"✅ Samples: {len(X):,} mẫu")
    print(f"✅ Positive class: {y.sum():,} ({y.mean()*100:.1f}%)")
    
    return X, y, feature_columns, le_region, le_crop_type, scaler

def train_models(X_train, X_test, y_train, y_test):
    """Training nhiều models và so sánh"""
    
    print("\n🤖 TRAINING MODELS")
    print("=" * 60)
    
    # Thêm class_weight='balanced' cho RandomForest để xử lý mất cân bằng
    models = {
        'Random Forest': RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=4,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced' # Thêm tham số quan trọng này
        ),
        'Gradient Boosting': GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\n📊 Training {name}...")
        
        # Train
        model.fit(X_train, y_train)
        
        # Predict
        y_pred = model.predict(X_test)
        
        # Evaluate (Lưu ý: Accuracy không phải chỉ số tốt nhất cho dữ liệu mất cân bằng)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Cross-validation
        # Sử dụng 'f1' hoặc 'recall' nếu muốn ưu tiên lớp thiểu số
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='f1') 
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred
        }
        
        print(f"   ✅ Accuracy (Test): {accuracy:.4f}")
        print(f"   ✅ CV Score (F1-mean): {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
    # Chọn model tốt nhất dựa trên F1-Score (giả định đây là mục tiêu chính)
    best_model_name = max(results.keys(), key=lambda k: results[k]['cv_mean']) 
    best_model = results[best_model_name]['model']
    
    print(f"\n🏆 BEST MODEL (Dựa trên F1 CV Score): {best_model_name}")
    print(f"   F1 CV Mean: {results[best_model_name]['cv_mean']:.4f}")
    
    return best_model, best_model_name, results


def evaluate_model(model, X_test, y_test, model_name, feature_columns):
    """Đánh giá chi tiết model"""
    
    print(f"\n📊 ĐÁNH GIÁ CHI TIẾT {model_name}")
    print("=" * 60)
    
    y_pred = model.predict(X_test)
    
    # Classification report
    print("\n📋 Classification Report:")
    # Thay đổi target_names để tránh lỗi nếu ngôn ngữ không được hỗ trợ
    print(classification_report(y_test, y_pred, target_names=['Class 0', 'Class 1'])) 
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print("\n🔢 Confusion Matrix:")
    print(f"   True Negatives:  {cm[0,0]:,}")
    print(f"   False Positives: {cm[0,1]:,}")
    print(f"   False Negatives: {cm[1,0]:,}")
    print(f"   True Positives:  {cm[1,1]:,}")
    
    # Feature importance (nếu có)
    if hasattr(model, 'feature_importances_'):
        feature_imp_df = pd.DataFrame({
            'feature': feature_columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        return feature_imp_df
    return None


def save_model(model, feature_columns, le_region, le_crop_type, scaler, model_name):
    """Lưu model và metadata"""
    
    os.makedirs('models', exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Lưu model (bao gồm LabelEncoders và Scaler)
    # Lưu dưới dạng dictionary để dễ dàng tái sử dụng
    full_model_package = {
        'model': model,
        'scaler': scaler,
        'le_region': le_region,
        'le_crop_type': le_crop_type,
        'feature_columns': feature_columns,
        'model_name': model_name,
        'trained_at': timestamp
    }
    
    model_path = f'models/crop_recommendation_package_{timestamp}.joblib'
    joblib.dump(full_model_package, model_path)
    
    print(f"\n💾 ĐÃ LƯU MODEL VÀ METADATA")
    print(f"   📂 File Package: {model_path}")
    
    return model_path


def main():
    """Main training pipeline"""
    
    print("🌾 HỆ THỐNG GỢI Ý CÂY TRỒNG - TRAINING PIPELINE")
    print("=" * 60)
    
    # 1. Load dữ liệu (Cần cập nhật ngày tháng file của bạn)
    # ⚠️ CẦN CHỈNH SỬA TÊN FILE DƯỚI ĐÂY NẾU KHÁC!
    data_file_path = 'data/final/crop_recommendation_dataset_20251106.csv'
    
    print("\n📥 Đang tải dữ liệu...")
    try:
        df = pd.read_csv('../data/final/crop_recommendation_dataset_20251106.csv')
    except FileNotFoundError:
        print(f"❌ LỖI: Không tìm thấy file {data_file_path}. Vui lòng kiểm tra lại tên file.")
        return

    print(f"✅ Đã tải {len(df):,} mẫu")
    
    # Thêm cột 'elevation' vào df nếu chưa có (từ quá trình merge trước đó)
    if 'elevation' not in df.columns:
        print("   ⚠️ Thêm cột 'elevation' vào df (Giả định giá trị trung bình 150) để tránh lỗi.")
        df['elevation'] = 150 # Giá trị giả định để code chạy, thực tế nên dùng giá trị từ merge
        
    # 2. Chuẩn bị features
    X, y, feature_columns, le_region, le_crop_type, scaler = prepare_features(df)
    
    # 3. Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n📊 PHÂN CHIA DỮ LIỆU:")
    print(f"   Training set: {len(X_train):,} mẫu")
    print(f"   Test set: {len(X_test):,} mẫu")
    
    # 4. Training
    best_model, best_model_name, results = train_models(X_train, X_test, y_train, y_test)
    
    # 5. Evaluate
    feature_imp_df = evaluate_model(best_model, X_test, y_test, best_model_name, feature_columns)
    
    # 6. Feature importance
    if feature_imp_df is not None:
        print("\n🎯 TOP 10 FEATURES QUAN TRỌNG NHẤT:")
        for idx, row in feature_imp_df.head(10).iterrows():
            print(f"   {row['feature']:20s}: {row['importance']:.4f}")
    
    # 7. Save model
    model_path = save_model(
        best_model, feature_columns, le_region, le_crop_type, scaler, best_model_name
    )
    
    print("\n" + "=" * 60)
    print("🎉 HOÀN THÀNH TRAINING!")
    print("=" * 60)

if __name__ == "__main__":
    main()