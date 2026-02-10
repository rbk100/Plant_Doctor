"""
Fertilizer recommendation engine.
Provides NPK recommendations and fertilizer suggestions.
"""
from typing import Dict, List, Optional
import logging

from ..schemas import FertilizerRecommendation

logger = logging.getLogger(__name__)


class FertilizerEngine:
    """
    Service for generating fertilizer recommendations based on plant needs.
    """

    def __init__(self):
        """Initialize the fertilizer engine."""
        self.npk_ratios = self._load_npk_ratios()
        self.fertilizer_products = self._load_fertilizer_products()

    def _load_npk_ratios(self) -> Dict:
        """
        Load NPK ratio recommendations for different nutrient needs.

        Returns:
            Dictionary mapping nutrient combinations to NPK ratios
        """
        return {
            ("high", "high", "high"): "20-20-20",  # All-purpose
            ("high", "high", "moderate"): "20-20-10",
            ("high", "moderate", "high"): "20-10-20",
            ("high", "low", "low"): "20-5-5",  # Leaf growth
            ("moderate", "high", "high"): "10-20-20",
            ("moderate", "high", "moderate"): "10-20-10",
            ("moderate", "moderate", "high"): "10-10-20",
            ("moderate", "moderate", "moderate"): "10-10-10",  # Balanced
            ("low", "high", "high"): "5-20-20",  # Flowering/fruiting
            ("low", "moderate", "high"): "5-10-20",  # Root development
        }

    def _load_fertilizer_products(self) -> Dict:
        """
        Load fertilizer product recommendations.

        Returns:
            Dictionary of organic and synthetic fertilizer options
        """
        return {
            "organic": {
                "all_purpose": [
                    "Compost tea",
                    "Fish emulsion (5-1-1)",
                    "Worm castings",
                    "All-purpose organic fertilizer (4-4-4)"
                ],
                "nitrogen": [
                    "Blood meal (12-0-0)",
                    "Feather meal (12-0-0)",
                    "Alfalfa meal (3-1-2)",
                    "Coffee grounds (composted)"
                ],
                "phosphorus": [
                    "Bone meal (3-15-0)",
                    "Rock phosphate (0-3-0)",
                    "Fish bone meal (4-12-0)"
                ],
                "potassium": [
                    "Kelp meal (1-0-2)",
                    "Wood ash (0-1-3)",
                    "Greensand (0-0-3)",
                    "Banana peel tea"
                ],
                "flowering": [
                    "Worm castings",
                    "Bone meal",
                    "Kelp meal",
                    "Organic bloom booster (3-9-4)"
                ]
            },
            "synthetic": {
                "all_purpose": [
                    "Miracle-Gro All Purpose (24-8-16)",
                    "Osmocote Smart-Release (14-14-14)",
                    "Peters Professional (20-20-20)"
                ],
                "vegetables": [
                    "Miracle-Gro Vegetable Food (18-18-21)",
                    "Jobe's Vegetable Spikes (2-7-4)"
                ],
                "flowering": [
                    "Miracle-Gro Bloom Booster (15-30-15)",
                    "Schultz Bloom Plus (10-54-10)"
                ],
                "tomatoes": [
                    "Miracle-Gro Tomato Food (18-18-21)",
                    "Jobe's Tomato Fertilizer (2-7-4)"
                ]
            }
        }

    def get_fertilizer_recommendation(
        self,
        plant_info: Optional[Dict],
        species: str,
        health_status: str,
        plant_type: Optional[str] = None
    ) -> FertilizerRecommendation:
        """
        Generate fertilizer recommendations for a plant.

        Args:
            plant_info: Plant information from knowledge base
            species: Plant species name
            health_status: Current health status
            plant_type: Type of plant (vegetable, fruit, flower, etc.)

        Returns:
            FertilizerRecommendation object
        """
        # Get nutrient needs
        if plant_info:
            nitrogen = plant_info.get("nitrogen", "moderate")
            phosphorus = plant_info.get("phosphorus", "moderate")
            potassium = plant_info.get("potassium", "moderate")
            plant_type = plant_info.get("type", plant_type)
        else:
            nitrogen = phosphorus = potassium = "moderate"

        # Get NPK ratio
        npk_ratio = self._get_npk_ratio(nitrogen, phosphorus, potassium)

        # Get application frequency
        frequency = self._get_application_frequency(plant_type, health_status)

        # Get product recommendations
        organic_options = self._get_organic_options(
            nitrogen, phosphorus, potassium, plant_type
        )
        synthetic_options = self._get_synthetic_options(
            plant_type, species
        )

        # Generate special notes
        special_notes = self._generate_special_notes(
            health_status, nitrogen, phosphorus, potassium
        )

        return FertilizerRecommendation(
            npk_ratio=npk_ratio,
            nitrogen_level=nitrogen,
            phosphorus_level=phosphorus,
            potassium_level=potassium,
            application_frequency=frequency,
            organic_options=organic_options,
            synthetic_options=synthetic_options,
            special_notes=special_notes
        )

    def _get_npk_ratio(
        self,
        nitrogen: str,
        phosphorus: str,
        potassium: str
    ) -> str:
        """
        Get NPK ratio for nutrient needs.

        Args:
            nitrogen: Nitrogen need level
            phosphorus: Phosphorus need level
            potassium: Potassium need level

        Returns:
            NPK ratio string (e.g., "10-10-10")
        """
        key = (nitrogen, phosphorus, potassium)

        if key in self.npk_ratios:
            return self.npk_ratios[key]

        # Default to balanced fertilizer
        return "10-10-10"

    def _get_application_frequency(
        self,
        plant_type: Optional[str],
        health_status: str
    ) -> str:
        """
        Get fertilizer application frequency.

        Args:
            plant_type: Type of plant
            health_status: Health status

        Returns:
            Frequency description
        """
        if health_status in ["mild", "severe"]:
            return "Every 2 weeks during growing season (reduce strength by 50% if plant is stressed)"

        if plant_type in ["vegetable", "fruit", "fruit_tree"]:
            return "Every 2-3 weeks during growing season"
        elif plant_type in ["flower", "flowering_plant"]:
            return "Every 2 weeks during flowering season"
        else:
            return "Every 4 weeks during growing season"

    def _get_organic_options(
        self,
        nitrogen: str,
        phosphorus: str,
        potassium: str,
        plant_type: Optional[str]
    ) -> List[str]:
        """
        Get organic fertilizer options.

        Args:
            nitrogen: Nitrogen need
            phosphorus: Phosphorus need
            potassium: Potassium need
            plant_type: Plant type

        Returns:
            List of organic fertilizer recommendations
        """
        options = []

        # Start with all-purpose options
        options.extend(self.fertilizer_products["organic"]["all_purpose"][:2])

        # Add nutrient-specific options
        if nitrogen == "high":
            options.append(self.fertilizer_products["organic"]["nitrogen"][0])

        if phosphorus == "high":
            options.append(self.fertilizer_products["organic"]["phosphorus"][0])

        if potassium == "high":
            options.append(self.fertilizer_products["organic"]["potassium"][0])

        # Add type-specific options
        if plant_type in ["flower", "flowering_plant", "fruit", "fruit_tree"]:
            options.extend(self.fertilizer_products["organic"]["flowering"][:2])

        return list(set(options))[:5]  # Return up to 5 unique options

    def _get_synthetic_options(
        self,
        plant_type: Optional[str],
        species: str
    ) -> List[str]:
        """
        Get synthetic fertilizer options.

        Args:
            plant_type: Plant type
            species: Plant species

        Returns:
            List of synthetic fertilizer recommendations
        """
        options = []

        # Species-specific recommendations
        if "tomato" in species.lower():
            options.extend(self.fertilizer_products["synthetic"]["tomatoes"])
        elif plant_type == "vegetable":
            options.extend(self.fertilizer_products["synthetic"]["vegetables"])
        elif plant_type in ["flower", "flowering_plant"]:
            options.extend(self.fertilizer_products["synthetic"]["flowering"])
        else:
            options.extend(self.fertilizer_products["synthetic"]["all_purpose"][:2])

        return options[:4]  # Return up to 4 options

    def _generate_special_notes(
        self,
        health_status: str,
        nitrogen: str,
        phosphorus: str,
        potassium: str
    ) -> Optional[str]:
        """
        Generate special fertilizer notes.

        Args:
            health_status: Plant health status
            nitrogen: Nitrogen need
            phosphorus: Phosphorus need
            potassium: Potassium need

        Returns:
            Special notes string or None
        """
        notes = []

        if health_status in ["mild", "severe"]:
            notes.append(
                "For stressed or diseased plants, use diluted fertilizer (50% strength) "
                "to avoid further stress. Focus on recovery before heavy feeding."
            )

        if nitrogen == "high":
            notes.append(
                "High nitrogen promotes lush leaf growth. "
                "Reduce nitrogen during flowering/fruiting to prevent excessive foliage."
            )

        if phosphorus == "high":
            notes.append(
                "Phosphorus promotes strong root development and flowering. "
                "Apply bone meal or rock phosphate at planting time."
            )

        if potassium == "high":
            notes.append(
                "Potassium improves disease resistance and fruit quality. "
                "Essential during fruiting and flowering stages."
            )

        notes.append(
            "Always water plants before and after fertilizing to prevent root burn. "
            "Follow package instructions for application rates."
        )

        return " ".join(notes) if notes else None


# Global engine instance
_engine: Optional[FertilizerEngine] = None


def get_fertilizer_engine() -> FertilizerEngine:
    """
    Get the global fertilizer engine instance (singleton).

    Returns:
        FertilizerEngine instance
    """
    global _engine
    if _engine is None:
        _engine = FertilizerEngine()
    return _engine
