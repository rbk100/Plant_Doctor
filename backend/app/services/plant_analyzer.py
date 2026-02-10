"""
Plant analysis service that combines ML predictions with plant knowledge.
Provides comprehensive plant health analysis and recommendations.
"""
from typing import Dict, Optional, List
import logging
from datetime import datetime

from ..ml.predictor import PredictionResult, predict_from_bytes, get_confidence_level
from ..schemas import (
    SoilRecommendation,
    FertilizerRecommendation,
    CareTaskList,
    AnalysisResult
)

logger = logging.getLogger(__name__)


class PlantAnalyzer:
    """
    Main service for analyzing plant health and providing recommendations.
    Integrates ML predictions with domain knowledge.
    """

    def __init__(self):
        """Initialize the plant analyzer."""
        self.plant_knowledge = self._load_plant_knowledge()

    def _load_plant_knowledge(self) -> Dict:
        """
        Load plant knowledge database.
        In production, this would load from a JSON file or database.

        Returns:
            Dictionary mapping species to plant information
        """
        # This is a simplified version - in production, load from data/plant_database.json
        return {
            "Apple": {
                "common_name": "Apple",
                "type": "fruit_tree",
                "water_needs": "moderate",
                "light": "full_sun",
                "soil_type": "loamy",
                "ph_min": 6.0,
                "ph_max": 7.0,
                "nitrogen": "moderate",
                "phosphorus": "moderate",
                "potassium": "high"
            },
            "Tomato": {
                "common_name": "Tomato",
                "type": "vegetable",
                "water_needs": "high",
                "light": "full_sun",
                "soil_type": "loamy",
                "ph_min": 6.0,
                "ph_max": 6.8,
                "nitrogen": "high",
                "phosphorus": "high",
                "potassium": "high"
            },
            "Potato": {
                "common_name": "Potato",
                "type": "vegetable",
                "water_needs": "moderate",
                "light": "full_sun",
                "soil_type": "sandy_loam",
                "ph_min": 5.0,
                "ph_max": 6.5,
                "nitrogen": "moderate",
                "phosphorus": "moderate",
                "potassium": "high"
            },
            "Pepper": {
                "common_name": "Bell Pepper",
                "type": "vegetable",
                "water_needs": "moderate",
                "light": "full_sun",
                "soil_type": "loamy",
                "ph_min": 6.0,
                "ph_max": 6.8,
                "nitrogen": "moderate",
                "phosphorus": "high",
                "potassium": "high"
            },
            "Grape": {
                "common_name": "Grape",
                "type": "fruit_vine",
                "water_needs": "moderate",
                "light": "full_sun",
                "soil_type": "sandy_loam",
                "ph_min": 5.5,
                "ph_max": 7.0,
                "nitrogen": "low",
                "phosphorus": "moderate",
                "potassium": "high"
            },
            # Add more plants as needed
        }

    def get_common_name(self, species: str) -> str:
        """
        Get common name for a plant species.

        Args:
            species: Scientific or model species name

        Returns:
            Common name
        """
        # Clean up species name (remove underscores, parentheses, etc.)
        cleaned_species = species.split("(")[0].strip().replace("_", " ")

        # Look up in knowledge base
        if cleaned_species in self.plant_knowledge:
            return self.plant_knowledge[cleaned_species]["common_name"]

        return cleaned_species

    def get_plant_info(self, species: str) -> Optional[Dict]:
        """
        Get plant information from knowledge base.

        Args:
            species: Plant species name

        Returns:
            Plant information dictionary or None if not found
        """
        cleaned_species = species.split("(")[0].strip().replace("_", " ")

        if cleaned_species in self.plant_knowledge:
            return self.plant_knowledge[cleaned_species]

        # If exact match not found, try to find partial match
        for key in self.plant_knowledge:
            if key.lower() in cleaned_species.lower() or cleaned_species.lower() in key.lower():
                return self.plant_knowledge[key]

        return None

    def analyze_health_status(self, prediction: PredictionResult) -> Dict:
        """
        Analyze plant health status and provide insights.

        Args:
            prediction: ML prediction result

        Returns:
            Health analysis dictionary
        """
        analysis = {
            "status": "healthy" if prediction.is_healthy else (
                "severe" if prediction.confidence > 0.8 else "mild"
            ),
            "confidence_level": get_confidence_level(prediction.confidence),
            "disease_detected": not prediction.is_healthy,
            "disease_name": prediction.disease if not prediction.is_healthy else None,
            "severity": self._calculate_severity(prediction),
            "treatment_urgency": self._get_treatment_urgency(prediction),
            "recommendations": self._get_health_recommendations(prediction)
        }

        return analysis

    def _calculate_severity(self, prediction: PredictionResult) -> str:
        """Calculate disease severity level."""
        if prediction.is_healthy:
            return "none"

        if prediction.confidence > 0.85:
            return "severe"
        elif prediction.confidence > 0.65:
            return "moderate"
        else:
            return "mild"

    def _get_treatment_urgency(self, prediction: PredictionResult) -> str:
        """Determine treatment urgency."""
        if prediction.is_healthy:
            return "none"

        severity = self._calculate_severity(prediction)

        if severity == "severe":
            return "immediate"
        elif severity == "moderate":
            return "within_week"
        else:
            return "monitor"

    def _get_health_recommendations(self, prediction: PredictionResult) -> List[str]:
        """Get health-specific recommendations."""
        if prediction.is_healthy:
            return [
                "Continue current care routine",
                "Monitor plant regularly for any changes",
                "Maintain consistent watering and sunlight"
            ]

        disease = prediction.disease.lower()
        recommendations = []

        # Common disease treatments
        if "blight" in disease:
            recommendations.extend([
                "Remove and destroy affected leaves immediately",
                "Apply copper-based fungicide",
                "Improve air circulation around plants",
                "Avoid overhead watering"
            ])
        elif "spot" in disease or "rot" in disease:
            recommendations.extend([
                "Remove infected plant parts",
                "Apply appropriate fungicide",
                "Reduce watering frequency",
                "Ensure good drainage"
            ])
        elif "mildew" in disease:
            recommendations.extend([
                "Spray with neem oil or sulfur-based fungicide",
                "Improve air circulation",
                "Avoid watering late in the day",
                "Remove heavily infected leaves"
            ])
        elif "rust" in disease:
            recommendations.extend([
                "Remove infected leaves",
                "Apply sulfur-based fungicide",
                "Water at soil level, not on leaves",
                "Thin out plants for better air flow"
            ])
        else:
            recommendations.extend([
                "Identify and remove affected plant parts",
                "Consult with local agricultural extension office",
                "Consider organic or chemical treatment options",
                "Isolate plant if possible to prevent spread"
            ])

        return recommendations


# Global analyzer instance
_analyzer: Optional[PlantAnalyzer] = None


def get_analyzer() -> PlantAnalyzer:
    """
    Get the global plant analyzer instance (singleton).

    Returns:
        PlantAnalyzer instance
    """
    global _analyzer
    if _analyzer is None:
        _analyzer = PlantAnalyzer()
    return _analyzer
