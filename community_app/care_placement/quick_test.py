#!/usr/bin/env python3
"""
Quick test to debug ML prediction issues
"""

import sys
import os
sys.path.append('/home/frappe/frappe-bench')
sys.path.append('/home/frappe/frappe-bench/apps/frappe')

import frappe
from care_placement.ml_predictor import get_predictor

def test_simple_prediction():
    """Test a simple prediction to see what's happening"""
    
    # Initialize Frappe
    frappe.init(site='care.m2m.com.ng')
    frappe.connect()
    
    print("🔬 Quick ML Prediction Test")
    print("=" * 30)
    
    # Get predictor
    predictor = get_predictor()
    
    print(f"Model loaded: {predictor.model_loaded}")
    if predictor.feature_names:
        print(f"Expected features: {len(predictor.feature_names)}")
        print("First 10 features:", predictor.feature_names[:10])
    
    # Test data - high functioning senior (should NOT be Memory Care)
    test_data = {
        'age': 72,
        'gender': 'Female',
        'mmse_score': 28,  # Normal cognition
        'moca_score': 27,  # Normal cognition
        'adl_score': 6,    # Fully independent
        'iadl_score': 8,   # Fully independent
        'mobility': 'Independent',
        'fall_risk': 'Low',
        'gds_score': 2,    # No depression
        'social_support': 'High',
        'living_situation': 'With Spouse',
        'primary_diagnosis': 'None',
        'comorbidities': 1
    }
    
    print("\n📊 Test Input:")
    for key, value in test_data.items():
        print(f"  {key}: {value}")
    
    # Test preprocessing
    print("\n🔧 Testing preprocessing...")
    try:
        input_df = predictor.preprocess_patient_data(test_data)
        if input_df is not None:
            print(f"✅ Preprocessing successful: {input_df.shape}")
            print("Feature columns created:", list(input_df.columns)[:10], "...")
            print("Sample values:", input_df.iloc[0][:10].tolist())
        else:
            print("❌ Preprocessing failed")
            return
    except Exception as e:
        print(f"❌ Preprocessing error: {e}")
        return
    
    # Test prediction
    print("\n🎯 Testing prediction...")
    result = predictor.predict_care_placement(test_data)
    
    if result['success']:
        print(f"✅ Prediction: {result['prediction']}")
        print(f"   Confidence: {result['confidence']:.1%}")
        print("   Probabilities:")
        for care_type, prob in result['probabilities'].items():
            print(f"     {care_type}: {prob:.1%}")
        
        if result['prediction'] == 'Memory_Care':
            print("\n⚠️  WARNING: High-functioning senior predicted as Memory Care!")
            print("   This suggests the model is not working correctly.")
    else:
        print(f"❌ Prediction failed: {result.get('error')}")

if __name__ == "__main__":
    test_simple_prediction()
