# -*- coding: utf-8 -*-
"""
DeepSeek AI Service for Care Placement Predictions
Provides AI-powered care recommendations with structured JSON output
"""

import frappe
import json
import requests
from frappe.utils import now_datetime
from typing import Dict, List, Optional

class DeepSeekService:
    """DeepSeek AI Service for Care Placement Predictions"""
    
    # Replace the __init__ method with this corrected version:
    def __init__(self):
        # Get settings from care settings
        try:
            from care_placement.care_placement.doctype.care_settings.care_settings import get_care_settings
            settings_result = get_care_settings()
            settings = settings_result.get('settings', {})
        except Exception as e:
            frappe.logger().warning(f"Could not load care settings: {str(e)}")
            settings = {}
        
        self.api_key = settings.get('deepseek_api_key', '')
        self.model = settings.get('deepseek_model', 'deepseek-chat')
        self.base_url = "https://api.deepseek.com"
        self.enabled = settings.get('enable_deepseek', True)
        self.fallback_to_ml = settings.get('deepseek_fallback_to_ml', True)
        
        # Care types mapping
        self.care_types = {
            'Independent_Living': 'Independent Living',
            'Home_Care': 'Home Care', 
            'Assisted_Living': 'Assisted Living',
            'Memory_Care': 'Memory Care',
            'Skilled_Nursing': 'Skilled Nursing'
        }

    def is_configured(self) -> bool:
        """Check if DeepSeek is properly configured"""
        return self.enabled and self.api_key and len(self.api_key.strip()) > 0
        
    def predict_care_placement(self, patient_data: Dict) -> Dict:
        """Generate care placement prediction using DeepSeek"""
        try:
            # Create the prompt
            prompt = self._create_care_assessment_prompt(patient_data)
            
            # Call DeepSeek API
            response = self._call_deepseek_api(prompt)
            
            if not response:
                return {
                    'success': False,
                    'error': 'Failed to get response from DeepSeek'
                }
            
            # Parse response to maintain existing structure
            return self._parse_deepseek_response(response, patient_data)
            
        except Exception as e:
            frappe.logger().error(f"DeepSeek prediction error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_care_assessment_prompt(self, patient_data: Dict) -> str:
        """Create comprehensive prompt for care assessment"""
        
        # Extract key patient information
        age = patient_data.get('age', 'Unknown')
        gender = patient_data.get('gender', 'Unknown')
        mmse_score = patient_data.get('mmse_score', 'Unknown')
        moca_score = patient_data.get('moca_score', 'Unknown')
        adl_score = patient_data.get('adl_score', 'Unknown')
        iadl_score = patient_data.get('iadl_score', 'Unknown')
        mobility = patient_data.get('mobility', 'Unknown')
        fall_risk = patient_data.get('fall_risk', 'Unknown')
        gds_score = patient_data.get('gds_score', 'Unknown')
        social_support = patient_data.get('social_support', 'Unknown')
        living_situation = patient_data.get('living_situation', 'Unknown')
        primary_diagnosis = patient_data.get('primary_diagnosis', 'Unknown')
        comorbidities = patient_data.get('comorbidities', 'Unknown')
        
        prompt = f"""
You are a clinical assessment AI specializing in care placement recommendations for elderly patients. Based on the following patient assessment, provide a comprehensive care recommendation.

PATIENT ASSESSMENT DATA:
- Age: {age} years old
- Gender: {gender}
- MMSE Score: {mmse_score} (out of 30)
- MoCA Score: {moca_score} (out of 30)
- ADL Score: {adl_score} (0-6, lower is better)
- IADL Score: {iadl_score} (0-8, lower is better)
- Mobility: {mobility}
- Fall Risk: {fall_risk}
- GDS Score: {gds_score} (0-15, lower is better)
- Social Support: {social_support}
- Living Situation: {living_situation}
- Primary Diagnosis: {primary_diagnosis}
- Comorbidities: {comorbidities}

CARE OPTIONS AVAILABLE:
1. Independent_Living: For patients with minimal assistance needs
2. Home_Care: Professional caregivers provide regular assistance at home
3. Assisted_Living: Residential community with 24/7 staff support
4. Memory_Care: Specialized secure environment for dementia/Alzheimer's

Please provide your assessment in the following JSON format:

{{
    "prediction": "Care_Type_Name",
    "confidence": 0.85,
    "reasoning": "Detailed clinical reasoning for this recommendation",
    "probabilities": {{
        "Independent_Living": 0.05,
        "Home_Care": 0.25,
        "Assisted_Living": 0.35,
        "Memory_Care": 0.25,
        "Skilled_Nursing": 0.10
    }},
    "clinical_recommendations": [
        "Specific recommendation 1",
        "Specific recommendation 2"
    ],
    "patient_analysis": {{
        "cognitive_status": "Mild cognitive impairment",
        "functional_status": "Moderate dependency",
        "safety_concerns": ["Fall risk", "Medication management"],
        "support_needs": ["ADL assistance", "Transportation"]
    }},
    "next_steps": [
        "Schedule follow-up assessment",
        "Contact recommended care facilities",
        "Review insurance coverage"
    ],
    "agreement_analysis": {{
        "care_type_match": true,
        "confidence_level": "High",
        "alternative_options": ["Alternative care type if applicable"]
    }}
}}

Focus on clinical reasoning, safety considerations, and evidence-based recommendations.
"""
        return prompt.strip()
    
    def _call_deepseek_api(self, prompt: str) -> Optional[Dict]:
        """Call DeepSeek API with the prompt"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a clinical assessment AI. Always respond with valid JSON format as requested."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "temperature": 0.3,  # Lower temperature for more consistent medical advice
                "max_tokens": 2000
            }
            
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                frappe.logger().error(f"DeepSeek API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            frappe.logger().error(f"DeepSeek API call failed: {str(e)}")
            return None
    
    def _parse_deepseek_response(self, api_response: Dict, patient_data: Dict) -> Dict:
        """Parse DeepSeek response to match existing ML predictor format"""
        try:
            # Extract the content from API response
            content = api_response['choices'][0]['message']['content']
            
            # Parse JSON from the response
            ai_assessment = json.loads(content)
            
            # Create feature contributions based on assessment factors
            feature_contributions = self._generate_feature_contributions(patient_data, ai_assessment)
            
            # Format response to match existing structure
            result = {
                'success': True,
                'prediction': ai_assessment.get('prediction', 'Home_Care'),
                'confidence': float(ai_assessment.get('confidence', 0.8)),
                'probabilities': ai_assessment.get('probabilities', {}),
                'feature_contributions': feature_contributions,
                'model_version': '3.0.0-deepseek',
                'prediction_date': now_datetime(),
                'ai_reasoning': ai_assessment.get('reasoning', ''),
                'clinical_recommendations': ai_assessment.get('clinical_recommendations', []),
                'patient_analysis': ai_assessment.get('patient_analysis', {}),
                'next_steps': ai_assessment.get('next_steps', []),
                'agreement_analysis': ai_assessment.get('agreement_analysis', {})
            }
            
            return result
            
        except json.JSONDecodeError as e:
            frappe.logger().error(f"Failed to parse DeepSeek JSON response: {str(e)}")
            # Fallback parsing if JSON is malformed
            return self._fallback_response(api_response, patient_data)
        except Exception as e:
            frappe.logger().error(f"Error parsing DeepSeek response: {str(e)}")
            return {
                'success': False,
                'error': f'Failed to parse AI response: {str(e)}'
            }
    
    def _generate_feature_contributions(self, patient_data: Dict, ai_assessment: Dict) -> List[Dict]:
        """Generate feature contributions based on AI reasoning"""
        contributions = []
        
        # Key factors that influence care recommendations
        key_factors = [
            ('mmse_score', 'Cognitive Assessment', patient_data.get('mmse_score', 0)),
            ('adl_score', 'Daily Living Activities', patient_data.get('adl_score', 0)),
            ('fall_risk', 'Fall Risk Level', patient_data.get('fall_risk', 'Unknown')),
            ('social_support', 'Social Support', patient_data.get('social_support', 'Unknown')),
            ('living_situation', 'Living Situation', patient_data.get('living_situation', 'Unknown'))
        ]
        
        for factor, description, value in key_factors:
            # Assign importance based on typical clinical weighting
            importance_scores = {
                'mmse_score': 0.25,
                'adl_score': 0.20, 
                'fall_risk': 0.20,
                'social_support': 0.20,
                'living_situation': 0.15
            }
            
            contributions.append({
                'feature': factor,
                'description': description,
                'importance': importance_scores.get(factor, 0.1),
                'value': value,
                'contribution': self._calculate_contribution(factor, value, ai_assessment)
            })
        
        return sorted(contributions, key=lambda x: x['importance'], reverse=True)
    
    def _calculate_contribution(self, factor: str, value, ai_assessment: Dict) -> str:
        """Calculate how this factor contributed to the recommendation"""
        prediction = ai_assessment.get('prediction', '')
        
        if factor == 'mmse_score' and isinstance(value, (int, float)):
            if value <= 18:
                return "Severe cognitive impairment strongly indicates Memory_Care"
            elif value <= 24:
                return "Mild cognitive impairment suggests Assisted_Living"
            else:
                return "Good cognitive function supports Independent_Living"
        
        elif factor == 'adl_score' and isinstance(value, (int, float)):
            if value >= 4:
                return "High ADL dependency requires skilled nursing care"
            elif value >= 2:
                return "Moderate ADL needs suggest assisted living"
            else:
                return "Low ADL needs support home care"
        
        elif factor == 'fall_risk':
            if value == 'High':
                return "High fall risk indicates need for 24/7 supervision"
            elif value == 'Medium':
                return "Medium fall risk suggests assisted living with safety measures"
            else:
                return "Low fall risk supports independent living"
        
        return f"Factor considered in {prediction} recommendation"
    
    def _fallback_response(self, api_response: Dict, patient_data: Dict) -> Dict:
        """Fallback response if JSON parsing fails"""
        content = api_response.get('choices', [{}])[0].get('message', {}).get('content', '')
        
        # Simple fallback logic based on key indicators
        prediction = 'Home_Care'  # Default
        confidence = 0.7
        
        # Basic logic based on common patterns
        if 'memory' in content.lower() or 'dementia' in content.lower():
            prediction = 'Memory_Care'
            confidence = 0.8
        elif 'nursing' in content.lower() or 'medical' in content.lower():
            prediction = 'Skilled_Nursing'
            confidence = 0.8
        
        return {
            'success': True,
            'prediction': prediction,
            'confidence': confidence,
            'probabilities': {
                'Independent_Living': 0.1,
                'Home_Care': 0.4,
                'Assisted_Living': 0.3,
                'Memory_Care': 0.1,
                'Skilled_Nursing': 0.1
            },
            'feature_contributions': [],
            'model_version': '3.0.0-deepseek-fallback',
            'prediction_date': now_datetime(),
            'ai_reasoning': content[:500] + "..." if len(content) > 500 else content,
            'clinical_recommendations': ["See full AI response in reasoning field"],
            'patient_analysis': {},
            'next_steps': [],
            'agreement_analysis': {}
        }