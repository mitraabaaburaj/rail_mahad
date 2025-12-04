import re
from typing import Dict, Tuple
from transformers import pipeline

class ComplaintClassifier:
    def __init__(self):
        # Initialize zero-shot classifier (distilbart-mnli)
        try:
            self.zero_shot_classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli"
            )
        except:
            # Fallback to distilbart if bart-large fails
            self.zero_shot_classifier = pipeline(
                "zero-shot-classification",
                model="typeform/distilbert-base-uncased-mnli"
            )
        
        # Knowledge-Based System: Keyword mappings for direct overrides
        self.kbs_keywords = {
            'cleanliness': ['dirty', 'clean', 'toilet', 'washroom', 'garbage', 'smell', 'hygiene', 'filthy'],
            'food': ['food', 'meal', 'water', 'tea', 'coffee', 'pantry', 'hungry', 'thirsty', 'refund'],
            'staff': ['staff', 'conductor', 'rude', 'behavior', 'service', 'attitude', 'helpful'],
            'technical': ['ac', 'fan', 'light', 'charging', 'wifi', 'broken', 'not working', 'delay'],
            'safety': ['safety', 'security', 'theft', 'harassment', 'emergency', 'accident', 'danger']
        }
        
        # ML candidate labels for zero-shot classification
        self.ml_categories = ['cleanliness issues', 'food and beverage problems', 'staff behavior', 'technical problems', 'safety concerns', 'general complaint']
        
        self.priority_rules = {
            'safety': 'High',
            'technical': 'Medium', 
            'cleanliness': 'Medium',
            'staff': 'Low',
            'food': 'Low',
            'general': 'Low'
        }
    
    def extract_train_coach(self, text: str) -> Tuple[str, str]:
        train_match = re.search(r'train\s*(\d+)', text.lower())
        coach_match = re.search(r'coach\s*([a-z]\d+)', text.lower())
        
        train_number = train_match.group(1) if train_match else ""
        coach_number = coach_match.group(1) if coach_match else ""
        
        return train_number, coach_number
    
    def classify_complaint(self, description: str) -> Dict:
        text_lower = description.lower()
        
        # Step 1: Knowledge-Based System (KBS) - Check for direct keyword matches
        kbs_category = None
        kbs_confidence = 0
        matched_keywords = []
        
        for category, keywords in self.kbs_keywords.items():
            matches = [kw for kw in keywords if kw in text_lower]
            if matches:
                score = len(matches)
                if score > kbs_confidence:
                    kbs_category = category
                    kbs_confidence = score
                    matched_keywords = matches
        
        # Step 2: ML Classification using Zero-shot classifier (distilbart-mnli)
        ml_category = 'general'
        ml_confidence = 0.5
        
        try:
            result = self.zero_shot_classifier(description, self.ml_categories)
            top_label = result['labels'][0]
            ml_confidence = result['scores'][0]
            
            # Map ML labels to our categories
            label_mapping = {
                'cleanliness issues': 'cleanliness',
                'food and beverage problems': 'food',
                'staff behavior': 'staff',
                'technical problems': 'technical',
                'safety concerns': 'safety',
                'general complaint': 'general'
            }
            ml_category = label_mapping.get(top_label, 'general')
        except Exception as e:
            print(f"ML classification failed: {e}")
        
        # Step 3: Decision Logic - KBS overrides ML if confidence is high
        if kbs_category and kbs_confidence >= 2:  # Strong keyword match
            final_category = kbs_category
            final_confidence = min(0.95, 0.7 + (kbs_confidence * 0.1))
            method = "KBS Override"
            explanation_detail = f"Keywords matched: {', '.join(matched_keywords)}"
        elif kbs_category and ml_category == kbs_category:
            # Both agree
            final_category = kbs_category
            final_confidence = min(0.98, (ml_confidence + 0.3))
            method = "KBS + ML Agreement"
            explanation_detail = f"Both systems agreed. Keywords: {', '.join(matched_keywords)}"
        elif ml_confidence > 0.7:
            # High ML confidence
            final_category = ml_category
            final_confidence = ml_confidence
            method = "ML Classification"
            explanation_detail = f"Zero-shot classifier (distilbart-mnli) confidence: {ml_confidence:.0%}"
        elif kbs_category:
            # Fallback to KBS
            final_category = kbs_category
            final_confidence = 0.6
            method = "KBS Fallback"
            explanation_detail = f"Weak ML confidence, using keywords: {', '.join(matched_keywords)}"
        else:
            # Default
            final_category = 'general'
            final_confidence = 0.5
            method = "Default"
            explanation_detail = "No strong indicators found"
        
        # Priority assignment with KBS rules
        priority = self.priority_rules.get(final_category, 'Low')
        
        # Knowledge-based priority escalation rules
        if any(word in text_lower for word in ['emergency', 'urgent', 'immediate', 'accident']):
            priority = 'High'
            explanation_detail += " | Emergency keywords detected - escalated to High priority"
        elif any(word in text_lower for word in ['refund', 'compensation']):
            priority = 'Medium' if priority == 'Low' else priority
            explanation_detail += " | Financial impact detected"
        elif 'delay' in text_lower and final_category == 'technical':
            priority = 'High'
            explanation_detail += " | Train delay - High priority"
        
        # Build comprehensive explanation
        explanation = f"Method: {method}. Category: {final_category.title()} (Confidence: {final_confidence:.0%}). "
        explanation += f"Priority: {priority}. Details: {explanation_detail}"
        
        train_number, coach_number = self.extract_train_coach(description)
        
        return {
            'category': final_category,
            'priority': priority,
            'confidence': final_confidence,
            'explanation': explanation,
            'train_number': train_number,
            'coach_number': coach_number,
            'method': method,
            'ml_category': ml_category,
            'ml_confidence': ml_confidence,
            'kbs_category': kbs_category,
            'matched_keywords': matched_keywords
        }