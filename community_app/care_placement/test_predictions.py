#!/usr/bin/env python3
"""
Test script to debug ML predictions with various input combinations
"""

import sys
import os
import random

# Add the Frappe path
sys.path.append('/home/frappe/frappe-bench')
sys.path.append('/home/frappe/frappe-bench/apps/frappe')

import frappe
from care_placement.ml_predictor import get_predictor

def test_prediction_scenarios():
    """Test various prediction scenarios to debug the model"""
    
    # Initialize Frappe
    frappe.init(site='care.m2m.com.ng')
    frappe.connect()
    
    print("🔬 Testing ML Prediction Scenarios")
    print("=" * 50)
    
    # Test scenarios with different cognitive levels
    scenarios = [
        {
            "name": "High Functioning Senior",
            "data": {
                'age': 72,
                'gender': 'Female',
                'mmse_score': 28,  # Normal
                'moca_score': 27,  # Normal
                'adl_score': 6,    # Independent
                'iadl_score': 8,   # Independent
                'mobility': 'Independent',
                'fall_risk': 'Low',
                'gds_score': 2,    # No depression
                'social_support': 'High',
                'living_situation': 'With Spouse',
                'primary_diagnosis': 'None',
                'comorbidities': 1
            }
        },
        {
            "name": "Mild Cognitive Impairment",
            "data": {
                'age': 78,
                'gender': 'Male',
                'mmse_score': 22,  # Mild impairment
                'moca_score': 20,  # Mild impairment
                'adl_score': 5,    # Mostly independent
                'iadl_score': 4,   # Needs some help
                'mobility': 'Independent',
                'fall_risk': 'Low',
                'gds_score': 5,    # Mild depression
                'social_support': 'Moderate',
                'living_situation': 'With Spouse',
                'primary_diagnosis': 'Diabetes',
                'comorbidities': 3
            }
        },
        {
            "name": "Moderate Cognitive Impairment",
            "data": {
                'age': 82,
                'gender': 'Female',
                'mmse_score': 16,  # Moderate impairment
                'moca_score': 14,  # Moderate impairment
                'adl_score': 3,    # Needs help
                'iadl_score': 2,   # Dependent
                'mobility': 'Walker',
                'fall_risk': 'High',
                'gds_score': 8,    # Moderate depression
                'social_support': 'Low',
                'living_situation': 'Alone',
                'primary_diagnosis': 'Dementia',
                'comorbidities': 4
            }
        },
        {
            "name": "Severe Cognitive Impairment",
            "data": {
                'age': 85,
                'gender': 'Male',
                'mmse_score': 8,   # Severe impairment
                'moca_score': 6,   # Severe impairment
                'adl_score': 1,    # Very dependent
                'iadl_score': 0,   # Completely dependent
                'mobility': 'Wheelchair',
                'fall_risk': 'High',
                'gds_score': 12,   # Severe depression
                'social_support': 'None',
                'living_situation': 'Alone',
                'primary_diagnosis': 'Dementia',
                'comorbidities': 6
            }
        }
    ]
    
    # Test each scenario
    predictor = get_predictor()
    
    print(f"Model loaded: {predictor.model_loaded}")
    print(f"Feature count: {len(predictor.feature_names) if predictor.feature_names else 'Unknown'}")
    print()
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"🧪 Test {i}: {scenario['name']}")
        print("-" * 30)
        
        data = scenario['data']
        print(f"Input: MMSE={data['mmse_score']}, ADL={data['adl_score']}, IADL={data['iadl_score']}")
        
        result = predictor.predict_care_placement(data)
        
        if result['success']:
            print(f"✅ Prediction: {result['prediction']}")
            print(f"   Confidence: {result['confidence']:.1%}")
            print(f"   Probabilities:")
            for care_type, prob in result['probabilities'].items():
                print(f"     {care_type}: {prob:.1%}")
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        print()
    
    # Test random scenarios
    print("🎲 Testing Random Scenarios")
    print("=" * 30)
    
    for i in range(5):
        random_data = {
            'age': random.randint(65, 95),
            'gender': random.choice(['Male', 'Female']),
            'mmse_score': random.randint(0, 30),
            'moca_score': random.randint(0, 30),
            'adl_score': random.randint(0, 6),
            'iadl_score': random.randint(0, 8),
            'mobility': random.choice(['Independent', 'Walker', 'Wheelchair']),
            'fall_risk': random.choice(['Low', 'Medium', 'High']),
            'gds_score': random.randint(0, 15),
            'social_support': random.choice(['None', 'Low', 'Moderate', 'High']),
            'living_situation': random.choice(['Alone', 'With Spouse', 'With Family']),
            'primary_diagnosis': random.choice(['None', 'Diabetes', 'Stroke', 'Dementia', 'COPD']),
            'comorbidities': random.randint(0, 8)
        }
        
        print(f"Random Test {i+1}:")
        print(f"  MMSE: {random_data['mmse_score']}, Age: {random_data['age']}, ADL: {random_data['adl_score']}")
        
        result = predictor.predict_care_placement(random_data)
        if result['success']:
            print(f"  → {result['prediction']} ({result['confidence']:.1%})")
        else:
            print(f"  → Error: {result.get('error')}")
        print()

def test_model_details():
    """Check model details and feature importance"""
    frappe.init(site='care.m2m.com.ng')
    frappe.connect()
    
    predictor = get_predictor()
    
    print("🔍 Model Analysis")
    print("=" * 20)
    print(f"Model type: {type(predictor.model).__name__ if predictor.model else 'Not loaded'}")
    print(f"Features: {len(predictor.feature_names) if predictor.feature_names else 0}")
    
    if predictor.model and hasattr(predictor.model, 'feature_importances_'):
        print("\nTop 10 Most Important Features:")
        importance_pairs = list(zip(predictor.feature_names, predictor.model.feature_importances_))
        importance_pairs.sort(key=lambda x: x[1], reverse=True)
        
        for i, (feature, importance) in enumerate(importance_pairs[:10], 1):
            print(f"{i:2d}. {feature}: {importance:.3f}")
    
    if predictor.model and hasattr(predictor.model, 'classes_'):
        print(f"\nPossible outcomes: {list(predictor.model.classes_)}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "details":
        test_model_details()
    else:
        test_prediction_scenarios()
