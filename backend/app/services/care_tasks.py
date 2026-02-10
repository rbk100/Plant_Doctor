"""
Care task generator service.
Generates daily, weekly, and monthly care tasks based on plant needs.
"""
from typing import List, Optional, Dict
from datetime import datetime
import logging

from ..schemas import CareTask, CareTaskList

logger = logging.getLogger(__name__)


class CareTaskGenerator:
    """
    Service for generating personalized care task lists for plants.
    """

    def __init__(self):
        """Initialize the care task generator."""
        self.task_templates = self._load_task_templates()

    def _load_task_templates(self) -> Dict:
        """
        Load care task templates.

        Returns:
            Dictionary of task templates by category
        """
        return {
            "watering": {
                "high": {
                    "daily": ["Check soil moisture - water if top inch is dry", "Ensure drainage holes are clear"],
                    "weekly": ["Deep watering session to reach deep roots", "Check for water pooling or drainage issues"]
                },
                "moderate": {
                    "daily": ["Check soil moisture levels"],
                    "weekly": ["Water thoroughly when top 2 inches of soil are dry", "Adjust watering based on weather"]
                },
                "low": {
                    "weekly": ["Check soil moisture - water only when dry 2-3 inches down"],
                    "monthly": ["Deep watering to flush salts from soil"]
                }
            },
            "monitoring": {
                "healthy": {
                    "daily": ["Visual inspection for pests or disease"],
                    "weekly": ["Check leaf color and growth rate", "Inspect undersides of leaves for pests"]
                },
                "mild": {
                    "daily": ["Monitor diseased areas for spread", "Check for new symptoms", "Inspect neighboring plants"],
                    "weekly": ["Document progress with photos", "Assess treatment effectiveness"]
                },
                "severe": {
                    "daily": ["Closely monitor disease progression", "Check treatment areas", "Remove any newly affected parts"],
                    "weekly": ["Evaluate treatment plan effectiveness", "Consult with experts if no improvement"]
                }
            },
            "feeding": {
                "default": {
                    "weekly": ["Check for signs of nutrient deficiency (yellowing, stunted growth)"],
                    "monthly": ["Apply fertilizer according to schedule", "Water before fertilizing"]
                }
            },
            "pruning": {
                "healthy": {
                    "weekly": ["Remove dead or yellowing leaves"],
                    "monthly": ["Prune for shape and air circulation"]
                },
                "diseased": {
                    "daily": ["Remove and dispose of infected leaves/stems"],
                    "weekly": ["Disinfect pruning tools between uses"]
                }
            },
            "general": {
                "daily": ["Check environmental conditions (light, temperature)", "Rotate pot for even light exposure (if potted)"],
                "weekly": ["Clean dust from leaves", "Check stake support if needed"],
                "monthly": ["Test soil pH", "Check root health (for potted plants)", "Refresh mulch layer"]
            }
        }

    def get_current_season(self) -> str:
        """
        Determine current season based on month.

        Returns:
            Season name
        """
        month = datetime.now().month

        if month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        elif month in [9, 10, 11]:
            return "fall"
        else:
            return "winter"

    def generate_care_tasks(
        self,
        plant_info: Optional[Dict],
        species: str,
        health_status: str,
        plant_type: Optional[str] = None
    ) -> CareTaskList:
        """
        Generate personalized care tasks for a plant.

        Args:
            plant_info: Plant information from knowledge base
            species: Plant species name
            health_status: Current health status (healthy, mild, severe)
            plant_type: Type of plant

        Returns:
            CareTaskList object with daily, weekly, monthly, and seasonal tasks
        """
        daily_tasks = []
        weekly_tasks = []
        monthly_tasks = []
        seasonal_tasks = []

        # Get water needs
        water_needs = plant_info.get("water_needs", "moderate") if plant_info else "moderate"

        # Get plant type for specific care
        if plant_info:
            plant_type = plant_info.get("type", plant_type)

        # Generate watering tasks
        watering_tasks = self._get_watering_tasks(water_needs)
        daily_tasks.extend(watering_tasks["daily"])
        weekly_tasks.extend(watering_tasks["weekly"])
        if "monthly" in watering_tasks:
            monthly_tasks.extend(watering_tasks["monthly"])

        # Generate monitoring tasks based on health
        health_key = "healthy" if health_status == "healthy" else (
            "severe" if health_status == "severe" else "mild"
        )
        monitoring_tasks = self._get_monitoring_tasks(health_key)
        daily_tasks.extend(monitoring_tasks["daily"])
        weekly_tasks.extend(monitoring_tasks["weekly"])

        # Generate feeding tasks
        feeding_tasks = self.task_templates["feeding"]["default"]
        weekly_tasks.extend(feeding_tasks.get("weekly", []))
        monthly_tasks.extend(feeding_tasks.get("monthly", []))

        # Generate pruning tasks
        pruning_key = "diseased" if health_status in ["mild", "severe"] else "healthy"
        pruning_tasks = self.task_templates["pruning"][pruning_key]
        if "daily" in pruning_tasks:
            daily_tasks.extend(pruning_tasks["daily"])
        weekly_tasks.extend(pruning_tasks.get("weekly", []))
        if "monthly" in pruning_tasks:
            monthly_tasks.extend(pruning_tasks["monthly"])

        # Add general maintenance tasks
        daily_tasks.extend(self.task_templates["general"]["daily"])
        weekly_tasks.extend(self.task_templates["general"]["weekly"])
        monthly_tasks.extend(self.task_templates["general"]["monthly"])

        # Generate seasonal tasks
        season = self.get_current_season()
        seasonal_tasks = self._get_seasonal_tasks(season, plant_type, species)

        # Convert to CareTask objects
        daily_task_objects = [
            self._create_task(task, "daily", "high", "monitoring")
            for task in daily_tasks
        ]

        weekly_task_objects = [
            self._create_task(task, "weekly", "medium", self._categorize_task(task))
            for task in weekly_tasks
        ]

        monthly_task_objects = [
            self._create_task(task, "monthly", "low", self._categorize_task(task))
            for task in monthly_tasks
        ]

        seasonal_task_objects = [
            self._create_task(task, "seasonal", "medium", "seasonal")
            for task in seasonal_tasks
        ]

        return CareTaskList(
            daily_tasks=daily_task_objects,
            weekly_tasks=weekly_task_objects,
            monthly_tasks=monthly_task_objects,
            seasonal_tasks=seasonal_task_objects
        )

    def _get_watering_tasks(self, water_needs: str) -> Dict[str, List[str]]:
        """Get watering tasks based on water needs."""
        if water_needs in self.task_templates["watering"]:
            return self.task_templates["watering"][water_needs]
        return self.task_templates["watering"]["moderate"]

    def _get_monitoring_tasks(self, health_key: str) -> Dict[str, List[str]]:
        """Get monitoring tasks based on health status."""
        if health_key in self.task_templates["monitoring"]:
            return self.task_templates["monitoring"][health_key]
        return self.task_templates["monitoring"]["healthy"]

    def _get_seasonal_tasks(
        self,
        season: str,
        plant_type: Optional[str],
        species: str
    ) -> List[str]:
        """
        Generate season-specific tasks.

        Args:
            season: Current season
            plant_type: Type of plant
            species: Plant species

        Returns:
            List of seasonal tasks
        """
        tasks = []

        if season == "spring":
            tasks.extend([
                "Prepare for growing season - add fresh compost",
                "Increase watering as temperatures rise",
                "Watch for new pest activity"
            ])
            if plant_type in ["vegetable", "fruit"]:
                tasks.append("Start fertilizing program for growing season")

        elif season == "summer":
            tasks.extend([
                "Mulch to conserve moisture and regulate soil temperature",
                "Monitor for heat stress and increase watering if needed",
                "Provide afternoon shade during heat waves"
            ])
            if plant_type in ["vegetable", "fruit", "fruit_tree"]:
                tasks.append("Harvest regularly to encourage continued production")

        elif season == "fall":
            tasks.extend([
                "Reduce watering as temperatures drop",
                "Apply compost to prepare soil for winter",
                "Clean up fallen leaves to prevent disease"
            ])
            if plant_type in ["vegetable", "fruit"]:
                tasks.append("Plant cover crops or apply mulch for winter")

        elif season == "winter":
            tasks.extend([
                "Reduce watering significantly - check soil before watering",
                "Protect from frost if temperatures drop below freezing",
                "Avoid fertilizing during dormant period"
            ])
            if plant_type in ["fruit_tree"]:
                tasks.append("Prune dormant trees for shape and health")

        return tasks

    def _create_task(
        self,
        task_description: str,
        frequency: str,
        priority: str,
        category: str
    ) -> CareTask:
        """Create a CareTask object."""
        return CareTask(
            task=task_description,
            frequency=frequency,
            priority=priority,
            category=category
        )

    def _categorize_task(self, task_description: str) -> str:
        """
        Categorize a task based on its description.

        Args:
            task_description: Task description text

        Returns:
            Category name
        """
        task_lower = task_description.lower()

        if any(word in task_lower for word in ["water", "watering", "moisture", "drainage"]):
            return "watering"
        elif any(word in task_lower for word in ["fertilizer", "fertilizing", "feeding", "nutrient"]):
            return "feeding"
        elif any(word in task_lower for word in ["prune", "pruning", "trim", "remove"]):
            return "pruning"
        elif any(word in task_lower for word in ["monitor", "check", "inspect", "watch"]):
            return "monitoring"
        elif any(word in task_lower for word in ["pest", "disease", "treatment"]):
            return "pest_control"
        else:
            return "general"


# Global generator instance
_generator: Optional[CareTaskGenerator] = None


def get_care_task_generator() -> CareTaskGenerator:
    """
    Get the global care task generator instance (singleton).

    Returns:
        CareTaskGenerator instance
    """
    global _generator
    if _generator is None:
        _generator = CareTaskGenerator()
    return _generator
