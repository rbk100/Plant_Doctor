"""
Soil quality advisor service.
Provides soil type recommendations and amendment suggestions.
"""
from typing import Dict, List, Optional
import logging

from ..schemas import SoilRecommendation

logger = logging.getLogger(__name__)


class SoilAdvisor:
    """
    Service for providing soil quality recommendations based on plant type.
    """

    def __init__(self):
        """Initialize the soil advisor."""
        self.soil_amendments = self._load_soil_amendments()

    def _load_soil_amendments(self) -> Dict:
        """
        Load soil amendment database.

        Returns:
            Dictionary of soil amendments and their properties
        """
        return {
            "acidic_plants": {
                "amendments": ["sulfur", "peat moss", "pine needles"],
                "description": "For acid-loving plants"
            },
            "alkaline_plants": {
                "amendments": ["lime", "wood ash", "bone meal"],
                "description": "For alkaline-preferring plants"
            },
            "heavy_clay": {
                "amendments": ["compost", "perlite", "coarse sand", "gypsum"],
                "description": "Improve drainage in clay soil"
            },
            "sandy_soil": {
                "amendments": ["compost", "peat moss", "vermiculite"],
                "description": "Improve water retention in sandy soil"
            },
            "nutrient_poor": {
                "amendments": ["compost", "aged manure", "worm castings"],
                "description": "Improve soil fertility"
            }
        }

    def get_soil_recommendation(
        self,
        plant_info: Optional[Dict],
        species: str,
        health_status: str
    ) -> SoilRecommendation:
        """
        Generate soil recommendations for a plant.

        Args:
            plant_info: Plant information from knowledge base
            species: Plant species name
            health_status: Current health status

        Returns:
            SoilRecommendation object
        """
        # Default values
        soil_type = "loamy"
        ph_min = 6.0
        ph_max = 7.0
        drainage = "well-draining"
        amendments = []

        # Get plant-specific requirements if available
        if plant_info:
            soil_type = plant_info.get("soil_type", "loamy")
            ph_min = plant_info.get("ph_min", 6.0)
            ph_max = plant_info.get("ph_max", 7.0)

        # Generate pH range string
        ph_range = f"{ph_min:.1f}-{ph_max:.1f}"

        # Determine amendments based on soil type and health
        amendments = self._get_amendments(soil_type, ph_min, ph_max, health_status)

        # Determine drainage requirements
        drainage = self._get_drainage_requirements(soil_type)

        # Generate description
        description = self._generate_soil_description(
            soil_type, ph_range, species, health_status
        )

        return SoilRecommendation(
            soil_type=soil_type,
            ph_range=ph_range,
            ph_min=ph_min,
            ph_max=ph_max,
            amendments=amendments,
            drainage=drainage,
            description=description
        )

    def _get_amendments(
        self,
        soil_type: str,
        ph_min: float,
        ph_max: float,
        health_status: str
    ) -> List[str]:
        """
        Get soil amendment recommendations.

        Args:
            soil_type: Preferred soil type
            ph_min: Minimum pH
            ph_max: Maximum pH
            health_status: Plant health status

        Returns:
            List of amendment recommendations
        """
        amendments = []

        # Always recommend compost for general soil health
        amendments.append("High-quality compost or aged manure")

        # pH-specific amendments
        if ph_max < 6.0:
            # Acidic soil preferred
            amendments.extend(self.soil_amendments["acidic_plants"]["amendments"])
        elif ph_min > 7.0:
            # Alkaline soil preferred
            amendments.extend(self.soil_amendments["alkaline_plants"]["amendments"])

        # Soil type-specific amendments
        if "clay" in soil_type.lower():
            amendments.extend(["Perlite or coarse sand for drainage", "Gypsum to break up clay"])
        elif "sandy" in soil_type.lower():
            amendments.extend(["Peat moss or coco coir for water retention", "Vermiculite"])

        # Health-based amendments
        if health_status in ["mild", "severe"]:
            amendments.append("Mycorrhizal fungi to boost root health")
            amendments.append("Beneficial bacteria supplements")

        return amendments

    def _get_drainage_requirements(self, soil_type: str) -> str:
        """
        Get drainage requirements for soil type.

        Args:
            soil_type: Soil type

        Returns:
            Drainage requirement description
        """
        if "sandy" in soil_type.lower():
            return "Excellent drainage (fast-draining)"
        elif "clay" in soil_type.lower():
            return "Improved drainage needed (amend clay soil)"
        else:
            return "Well-draining with good moisture retention"

    def _generate_soil_description(
        self,
        soil_type: str,
        ph_range: str,
        species: str,
        health_status: str
    ) -> str:
        """
        Generate detailed soil recommendation description.

        Args:
            soil_type: Recommended soil type
            ph_range: pH range string
            species: Plant species
            health_status: Health status

        Returns:
            Description string
        """
        description = f"{species} thrives in {soil_type} soil with a pH range of {ph_range}. "

        if soil_type == "loamy":
            description += "Loamy soil provides an ideal balance of drainage, moisture retention, and nutrients. "
        elif "sandy" in soil_type:
            description += "Sandy soil provides excellent drainage but may need amendments to retain moisture and nutrients. "
        elif "clay" in soil_type:
            description += "Clay soil retains moisture well but may need amendments to improve drainage and prevent root rot. "

        if health_status in ["mild", "severe"]:
            description += "Given the current health issues, focus on improving soil quality with organic matter and proper drainage. "
        else:
            description += "Maintain soil health with regular organic matter additions and proper watering. "

        description += f"Test your soil pH regularly to ensure it stays within the {ph_range} range."

        return description


# Global advisor instance
_advisor: Optional[SoilAdvisor] = None


def get_soil_advisor() -> SoilAdvisor:
    """
    Get the global soil advisor instance (singleton).

    Returns:
        SoilAdvisor instance
    """
    global _advisor
    if _advisor is None:
        _advisor = SoilAdvisor()
    return _advisor
