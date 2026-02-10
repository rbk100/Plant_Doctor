"""
Treatment Plan Generator Service.
Creates structured, actionable treatment plans for plant diseases.
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class TreatmentPlanGenerator:
    """
    Generates detailed, step-by-step treatment plans for plant diseases.
    This is a core differentiator - provides actionable steps, not just labels.
    """

    def __init__(self):
        """Initialize the treatment plan generator."""
        self.disease_treatments = self._load_disease_treatments()

    def _load_disease_treatments(self) -> Dict:
        """
        Load comprehensive disease treatment protocols.
        Maps disease types to structured treatment plans.
        """
        return {
            "blight": {
                "category": "fungal",
                "severity_multiplier": 1.3,  # Blights are serious
                "can_be_saved": True,
                "recovery_time": "2-4 weeks",
                "treatment_steps": [
                    {
                        "title": "Immediate Isolation and Assessment",
                        "timing": "Immediately",
                        "description": "Remove plant from other plants to prevent spread. Assess the extent of infection.",
                        "method": "Physically move the plant to an isolated location. Take photos for progress tracking. Count affected leaves/stems.",
                        "checklist": [
                            "Move plant away from healthy plants (minimum 3 feet)",
                            "Take 'before' photos from multiple angles",
                            "Count and mark affected leaves/areas",
                            "Check soil moisture level"
                        ],
                        "products": [],
                        "warnings": ["Do not compost removed plant material - dispose in trash to prevent spore spread"]
                    },
                    {
                        "title": "Remove Infected Plant Material",
                        "timing": "Immediately",
                        "description": "Carefully remove all visibly infected leaves, stems, and fruits.",
                        "method": "Use sterilized pruning shears (wipe with rubbing alcohol between cuts). Cut 1-2 inches below visible infection into healthy tissue. Make clean cuts at 45-degree angles.",
                        "checklist": [
                            "Sterilize pruning shears with 70% rubbing alcohol",
                            "Cut infected parts 1-2 inches into healthy tissue",
                            "Place removed material in sealed plastic bag",
                            "Dispose in household trash (not compost)",
                            "Re-sterilize tools after use"
                        ],
                        "products": [
                            {"name": "Pruning shears", "type": "tool"},
                            {"name": "Rubbing alcohol (70%)", "type": "sanitizer"},
                            {"name": "Plastic bags for disposal", "type": "supply"}
                        ],
                        "warnings": ["Wear gloves to avoid skin contact with infected tissue"]
                    },
                    {
                        "title": "Apply Copper-Based Fungicide",
                        "timing": "Within 24 hours",
                        "description": "Apply copper-based fungicide to remaining plant parts to halt disease progression.",
                        "method": "Mix copper fungicide according to package directions (typically 1-2 tablespoons per gallon of water). Spray thoroughly covering all leaf surfaces, top and bottom. Apply in early morning or late evening to avoid leaf burn.",
                        "checklist": [
                            "Read fungicide label completely",
                            "Mix appropriate concentration (follow package)",
                            "Spray all leaf surfaces - top and bottom",
                            "Coat stems and remaining healthy tissue",
                            "Apply in early morning or evening (avoid hot sun)",
                            "Allow to dry completely"
                        ],
                        "products": [
                            {"name": "Copper fungicide (e.g., Bonide Copper Fungicide)", "type": "fungicide"},
                            {"name": "Spray bottle or garden sprayer", "type": "tool"}
                        ],
                        "warnings": [
                            "Wear protective gloves and eyewear",
                            "Do not apply in direct sunlight - can cause leaf burn",
                            "Keep pets and children away until dry"
                        ]
                    },
                    {
                        "title": "Improve Cultural Conditions",
                        "timing": "Within 48 hours",
                        "description": "Adjust watering and air circulation to create unfavorable conditions for disease.",
                        "method": "Reduce watering frequency. Water at soil level only, avoiding leaves. Ensure good air circulation around plant. If indoors, use a small fan on low setting.",
                        "checklist": [
                            "Switch to watering at soil level only",
                            "Reduce watering frequency by 30-40%",
                            "Improve air circulation (fan, spacing, pruning)",
                            "Remove any mulch touching stems",
                            "Ensure drainage holes are clear"
                        ],
                        "products": [
                            {"name": "Small fan (if indoors)", "type": "equipment", "optional": True}
                        ],
                        "warnings": []
                    },
                    {
                        "title": "First Follow-Up Application",
                        "timing": "7 days after initial treatment",
                        "description": "Reapply fungicide and assess progress.",
                        "method": "Repeat copper fungicide application following same method as Step 3. Take photos to compare with initial assessment. Look for new growth and check for new infections.",
                        "checklist": [
                            "Take progress photos from same angles",
                            "Look for new healthy growth",
                            "Check for new infections on other parts",
                            "Reapply copper fungicide to all parts",
                            "Compare photos with Day 0"
                        ],
                        "products": [
                            {"name": "Copper fungicide", "type": "fungicide"}
                        ],
                        "warnings": ["If disease has spread significantly, consult a professional"]
                    },
                    {
                        "title": "Second Follow-Up and Final Assessment",
                        "timing": "14 days after initial treatment",
                        "description": "Final fungicide application and recovery assessment.",
                        "method": "Apply fungicide one last time. Assess overall plant health and recovery trajectory. If no new infections appear and plant shows new growth, treatment is successful.",
                        "checklist": [
                            "Apply final fungicide treatment",
                            "Take final progress photos",
                            "Check for new healthy growth",
                            "Verify no new infections in past 7 days",
                            "Resume normal care if recovered"
                        ],
                        "products": [
                            {"name": "Copper fungicide", "type": "fungicide"}
                        ],
                        "warnings": ["If condition has not improved, the plant may not be salvageable"]
                    }
                ]
            },
            "leaf_spot": {
                "category": "fungal",
                "severity_multiplier": 0.8,
                "can_be_saved": True,
                "recovery_time": "1-3 weeks",
                "treatment_steps": [
                    {
                        "title": "Remove Affected Leaves",
                        "timing": "Immediately",
                        "description": "Remove all leaves showing spotting symptoms.",
                        "method": "Using clean, sterilized scissors, remove leaves with spots. Cut at the base of the leaf stem. Dispose in sealed bag.",
                        "checklist": [
                            "Sterilize scissors with rubbing alcohol",
                            "Remove all spotted leaves",
                            "Cut at base of leaf petiole",
                            "Bag and dispose in trash (not compost)"
                        ],
                        "products": [
                            {"name": "Sharp scissors or pruning shears", "type": "tool"},
                            {"name": "Rubbing alcohol", "type": "sanitizer"}
                        ],
                        "warnings": []
                    },
                    {
                        "title": "Apply Fungicide Treatment",
                        "timing": "Within 24 hours",
                        "description": "Apply broad-spectrum fungicide or neem oil solution.",
                        "method": "Mix neem oil at 2 tablespoons per gallon of water with a few drops of dish soap as emulsifier. Spray thoroughly. OR use commercial fungicide per package directions.",
                        "checklist": [
                            "Prepare neem oil solution (2 tbsp/gallon + soap drops)",
                            "Spray all remaining leaves - both sides",
                            "Coat stems",
                            "Apply in evening to avoid sun damage",
                            "Let dry completely overnight"
                        ],
                        "products": [
                            {"name": "Neem oil (organic option)", "type": "fungicide"},
                            {"name": "Liquid dish soap", "type": "emulsifier"},
                            {"name": "OR commercial fungicide", "type": "fungicide"}
                        ],
                        "warnings": ["Test on one leaf first if using neem oil for the first time"]
                    },
                    {
                        "title": "Adjust Watering Practices",
                        "timing": "Ongoing",
                        "description": "Modify watering to reduce leaf wetness.",
                        "method": "Water only at soil level. Water in morning so any splash dries quickly. Avoid overhead watering. Let soil dry slightly between waterings.",
                        "checklist": [
                            "Water at soil level only",
                            "Water in morning hours",
                            "Reduce frequency if soil stays wet",
                            "Never wet leaves when watering"
                        ],
                        "products": [],
                        "warnings": []
                    },
                    {
                        "title": "Weekly Follow-Up Treatment",
                        "timing": "7 days after initial treatment",
                        "description": "Reapply fungicide weekly for 3 weeks total.",
                        "method": "Repeat neem oil or fungicide application weekly. Monitor for new spots.",
                        "checklist": [
                            "Reapply fungicide/neem oil",
                            "Check for new spots on remaining leaves",
                            "Take progress photo",
                            "Continue adjusted watering"
                        ],
                        "products": [
                            {"name": "Neem oil or fungicide", "type": "fungicide"}
                        ],
                        "warnings": []
                    }
                ]
            },
            "powdery_mildew": {
                "category": "fungal",
                "severity_multiplier": 0.6,
                "can_be_saved": True,
                "recovery_time": "1-2 weeks",
                "treatment_steps": [
                    {
                        "title": "Remove Heavily Infected Leaves",
                        "timing": "Immediately",
                        "description": "Remove leaves that are more than 50% covered with white powder.",
                        "method": "Cut off heavily infected leaves at the base. Lightly infected leaves can be treated in place.",
                        "checklist": [
                            "Identify leaves >50% covered",
                            "Remove these leaves only",
                            "Dispose in sealed bag",
                            "Leave lightly affected leaves for treatment"
                        ],
                        "products": [
                            {"name": "Pruning shears", "type": "tool"}
                        ],
                        "warnings": []
                    },
                    {
                        "title": "Apply Sulfur or Neem Treatment",
                        "timing": "Immediately",
                        "description": "Apply sulfur-based fungicide or neem oil spray.",
                        "method": "Mix treatment per directions. Spray to runoff, covering all surfaces. Sulfur is most effective but neem oil works for mild cases.",
                        "checklist": [
                            "Mix sulfur fungicide or neem oil spray",
                            "Spray all plant surfaces thoroughly",
                            "Ensure good coverage on both sides of leaves",
                            "Apply in cool part of day"
                        ],
                        "products": [
                            {"name": "Sulfur-based fungicide (most effective)", "type": "fungicide"},
                            {"name": "OR Neem oil (for mild cases)", "type": "organic_fungicide"}
                        ],
                        "warnings": ["Do not apply sulfur in temperatures above 85°F - can damage plant"]
                    },
                    {
                        "title": "Improve Air Circulation",
                        "timing": "Within 24 hours",
                        "description": "Increase airflow around plant to reduce humidity.",
                        "method": "Space plants further apart. Prune for better airflow. Add a small fan if indoors. Reduce overhead humidity.",
                        "checklist": [
                            "Move plants apart (at least 6 inches spacing)",
                            "Prune crowded interior growth",
                            "Set up fan for indoor plants",
                            "Stop misting leaves"
                        ],
                        "products": [
                            {"name": "Small oscillating fan", "type": "equipment", "optional": True}
                        ],
                        "warnings": []
                    },
                    {
                        "title": "Follow-Up Applications",
                        "timing": "Every 7-10 days for 3 weeks",
                        "description": "Repeat fungicide application at weekly intervals.",
                        "method": "Reapply sulfur or neem treatment every 7-10 days until mildew is gone and no new growth appears.",
                        "checklist": [
                            "Reapply treatment every week",
                            "Check for new white patches",
                            "Monitor air circulation",
                            "Take weekly progress photos"
                        ],
                        "products": [
                            {"name": "Sulfur fungicide or neem oil", "type": "fungicide"}
                        ],
                        "warnings": []
                    }
                ]
            },
            "root_rot": {
                "category": "fungal",
                "severity_multiplier": 1.5,
                "can_be_saved": False,  # Often too late when detected
                "recovery_time": "3-6 weeks if caught early",
                "treatment_steps": [
                    {
                        "title": "Emergency Root Inspection",
                        "timing": "Immediately",
                        "description": "Remove plant from pot to assess root damage.",
                        "method": "Carefully remove plant from container. Gently shake off soil. Inspect roots for brown, mushy, or smelly tissue. Healthy roots are white/tan and firm.",
                        "checklist": [
                            "Remove plant from pot carefully",
                            "Shake off excess soil gently",
                            "Inspect root color and texture",
                            "Smell roots (rot has distinctive odor)",
                            "Assess percentage of roots affected"
                        ],
                        "products": [],
                        "warnings": ["If >70% of roots are rotted, plant may not be salvageable"]
                    },
                    {
                        "title": "Trim Rotted Roots",
                        "timing": "Immediately after inspection",
                        "description": "Cut away all brown, mushy, or rotted root tissue.",
                        "method": "Using sterilized scissors or knife, cut away all rotted roots back to healthy white tissue. Be aggressive - any remaining rot will spread. Sterilize blade between cuts.",
                        "checklist": [
                            "Sterilize cutting tool with rubbing alcohol",
                            "Cut all brown/mushy roots completely",
                            "Cut back to firm, white/tan tissue",
                            "Re-sterilize blade between cuts",
                            "Remove at least 1/4 inch into healthy tissue"
                        ],
                        "products": [
                            {"name": "Sharp knife or scissors", "type": "tool"},
                            {"name": "Rubbing alcohol (70%)", "type": "sanitizer"}
                        ],
                        "warnings": ["This is plant surgery - be thorough or rot will return"]
                    },
                    {
                        "title": "Treat Remaining Roots",
                        "timing": "Immediately after trimming",
                        "description": "Treat remaining healthy roots with antifungal solution.",
                        "method": "Prepare hydrogen peroxide solution (1 part 3% peroxide to 2 parts water). Soak remaining roots for 10-15 minutes. This kills remaining fungal spores. Let air dry for 30 minutes.",
                        "checklist": [
                            "Mix hydrogen peroxide solution (1:2 ratio)",
                            "Soak trimmed roots for 10-15 minutes",
                            "Remove and let air dry for 30 minutes",
                            "Optional: dust roots with cinnamon (natural fungicide)"
                        ],
                        "products": [
                            {"name": "Hydrogen peroxide 3%", "type": "treatment"},
                            {"name": "Cinnamon powder (optional)", "type": "natural_fungicide", "optional": True}
                        ],
                        "warnings": []
                    },
                    {
                        "title": "Repot in Fresh, Well-Draining Mix",
                        "timing": "Within 1 hour of treatment",
                        "description": "Plant in completely fresh soil with excellent drainage.",
                        "method": "Use NEW potting mix - never reuse old soil. Add 30-40% perlite for extra drainage. Use a pot with drainage holes. Pot should be smaller than before since root mass is reduced.",
                        "checklist": [
                            "Get fresh, sterile potting soil",
                            "Mix in 30-40% perlite for drainage",
                            "Choose pot with drainage holes",
                            "Use smaller pot to match reduced roots",
                            "Plant at same depth as before",
                            "Gently firm soil - don't compact"
                        ],
                        "products": [
                            {"name": "Fresh sterile potting mix", "type": "soil"},
                            {"name": "Perlite", "type": "amendment"},
                            {"name": "Pot with drainage holes", "type": "container"}
                        ],
                        "warnings": ["Never reuse the old soil - it's contaminated with rot fungus"]
                    },
                    {
                        "title": "Establish New Watering Routine",
                        "timing": "Ongoing",
                        "description": "Drastically reduce watering to prevent re-infection.",
                        "method": "Water VERY sparingly. Let soil dry out significantly between waterings. Plant needs less water now with reduced roots. Check soil 2-3 inches deep before watering.",
                        "checklist": [
                            "Wait until soil is dry 2-3 inches down",
                            "Water with 50% less volume than before",
                            "Ensure water drains freely from bottom",
                            "Empty saucer immediately after watering",
                            "Monitor soil moisture daily"
                        ],
                        "products": [
                            {"name": "Moisture meter (optional)", "type": "tool", "optional": True}
                        ],
                        "warnings": ["Overwatering again will kill the plant - less is more"]
                    },
                    {
                        "title": "Monitor Recovery Progress",
                        "timing": "Weekly for 6 weeks",
                        "description": "Watch for new root and top growth as signs of recovery.",
                        "method": "Check for new growth weekly. Gently tug plant - if it resists, new roots are growing. New leaf growth is a good sign. Continue minimal watering. Recovery takes 3-6 weeks.",
                        "checklist": [
                            "Check for new leaf growth weekly",
                            "Gently test root anchoring",
                            "Look for improved leaf color/firmness",
                            "Continue minimal watering schedule",
                            "Take weekly photos to track progress"
                        ],
                        "products": [],
                        "warnings": ["If plant continues to decline after 3 weeks, it may not recover"]
                    }
                ]
            }
        }

    def generate_treatment_plan(self,
                                disease_name: str,
                                confidence: float,
                                plant_species: Optional[str] = None) -> Dict:
        """
        Generate a comprehensive treatment plan for a diagnosed disease.

        Args:
            disease_name: Name of the detected disease
            confidence: Detection confidence score (0-1)
            plant_species: Optional plant species for customization

        Returns:
            Complete treatment plan dictionary
        """
        # Determine disease category
        disease_type = self._categorize_disease(disease_name)

        # Get base treatment protocol
        treatment_data = self.disease_treatments.get(disease_type, self._get_generic_treatment())

        # Calculate severity
        severity = self._calculate_treatment_severity(confidence, treatment_data.get("severity_multiplier", 1.0))

        # Generate plan
        plan = {
            "disease_name": disease_name,
            "disease_category": treatment_data.get("category", "unknown"),
            "severity": severity,
            "can_be_saved": treatment_data.get("can_be_saved", True),
            "expected_recovery_time": treatment_data.get("recovery_time", "2-4 weeks"),
            "treatment_duration_days": self._estimate_treatment_duration(disease_type, severity),
            "prognosis_notes": self._generate_prognosis(disease_name, severity, confidence, treatment_data),
            "next_action_description": treatment_data["treatment_steps"][0]["title"] if treatment_data.get("treatment_steps") else "Consult professional",
            "steps": self._format_treatment_steps(treatment_data.get("treatment_steps", []))
        }

        return plan

    def _categorize_disease(self, disease_name: str) -> str:
        """Categorize disease into treatment protocol groups."""
        disease_lower = disease_name.lower()

        if any(keyword in disease_lower for keyword in ["blight", "early_blight", "late_blight"]):
            return "blight"
        elif any(keyword in disease_lower for keyword in ["leaf_spot", "spot", "septoria"]):
            return "leaf_spot"
        elif any(keyword in disease_lower for keyword in ["mildew", "powdery"]):
            return "powdery_mildew"
        elif any(keyword in disease_lower for keyword in ["rot", "root_rot", "stem_rot"]):
            return "root_rot"
        else:
            return "generic"

    def _calculate_treatment_severity(self, confidence: float, multiplier: float) -> str:
        """Calculate treatment severity based on confidence and disease type."""
        adjusted_score = confidence * multiplier

        if adjusted_score > 0.85:
            return "severe"
        elif adjusted_score > 0.65:
            return "moderate"
        else:
            return "mild"

    def _estimate_treatment_duration(self, disease_type: str, severity: str) -> int:
        """Estimate treatment duration in days."""
        base_days = {
            "blight": 21,
            "leaf_spot": 14,
            "powdery_mildew": 14,
            "root_rot": 42,
            "generic": 21
        }

        severity_multiplier = {
            "mild": 0.7,
            "moderate": 1.0,
            "severe": 1.3
        }

        base = base_days.get(disease_type, 21)
        mult = severity_multiplier.get(severity, 1.0)

        return int(base * mult)

    def _generate_prognosis(self, disease_name: str, severity: str, confidence: float, treatment_data: Dict) -> str:
        """Generate prognosis description."""
        can_be_saved = treatment_data.get("can_be_saved", True)
        recovery_time = treatment_data.get("recovery_time", "2-4 weeks")

        if not can_be_saved:
            return f"This condition is difficult to treat and may not be reversible. Early intervention is critical. Expected recovery time if caught early: {recovery_time}. Consider taking cuttings from healthy parts as backup."

        if severity == "severe":
            return f"Severe infection detected (confidence: {confidence:.1%}). Aggressive treatment required immediately. With proper treatment, recovery expected in {recovery_time}. Success rate depends on how quickly treatment begins."
        elif severity == "moderate":
            return f"Moderate infection (confidence: {confidence:.1%}). Plant can recover with consistent treatment. Expected recovery: {recovery_time}. Follow all steps carefully for best results."
        else:
            return f"Mild infection (confidence: {confidence:.1%}). Prognosis is good with treatment. Expected recovery: {recovery_time}. Act now to prevent progression to more severe stage."

    def _format_treatment_steps(self, raw_steps: List[Dict]) -> List[Dict]:
        """Format raw treatment steps into structured step objects."""
        formatted_steps = []

        for idx, step in enumerate(raw_steps, start=1):
            formatted_step = {
                "step_number": idx,
                "title": step.get("title", f"Treatment Step {idx}"),
                "description": step.get("description", ""),
                "timing_description": step.get("timing", "As directed"),
                "specific_method": step.get("method", ""),
                "checklist_items": step.get("checklist", []),
                "products_needed": step.get("products", []),
                "warnings": step.get("warnings", []),
                "is_completed": False
            }
            formatted_steps.append(formatted_step)

        return formatted_steps

    def _get_generic_treatment(self) -> Dict:
        """Fallback generic treatment for unknown diseases."""
        return {
            "category": "unknown",
            "severity_multiplier": 1.0,
            "can_be_saved": True,
            "recovery_time": "2-4 weeks",
            "treatment_steps": [
                {
                    "title": "Isolate and Assess",
                    "timing": "Immediately",
                    "description": "Isolate the affected plant and document symptoms.",
                    "method": "Move plant away from others. Take clear photos of affected areas. Note any environmental changes recently.",
                    "checklist": [
                        "Isolate plant from others",
                        "Take photos of all affected areas",
                        "Note recent changes (watering, location, etc.)",
                        "Check nearby plants for similar symptoms"
                    ],
                    "products": [],
                    "warnings": []
                },
                {
                    "title": "Remove Affected Parts",
                    "timing": "Within 24 hours",
                    "description": "Prune away any severely affected plant parts.",
                    "method": "Using sterilized tools, remove obviously diseased tissue. Cut into healthy tissue by 1 inch. Dispose properly.",
                    "checklist": [
                        "Sterilize pruning tools",
                        "Remove diseased parts",
                        "Dispose in sealed bag (not compost)",
                        "Clean up any fallen debris"
                    ],
                    "products": [
                        {"name": "Pruning shears", "type": "tool"},
                        {"name": "Rubbing alcohol", "type": "sanitizer"}
                    ],
                    "warnings": []
                },
                {
                    "title": "Consult Expert or Extension Office",
                    "timing": "Within 48 hours",
                    "description": "Get professional identification and treatment advice.",
                    "method": "Contact your local agricultural extension office or a professional plant pathologist with photos and description.",
                    "checklist": [
                        "Prepare clear photos showing symptoms",
                        "Write description of when symptoms started",
                        "Note plant care routine",
                        "Contact local extension office or expert"
                    ],
                    "products": [],
                    "warnings": []
                }
            ]
        }


# Global instance
_treatment_planner: Optional[TreatmentPlanGenerator] = None


def get_treatment_planner() -> TreatmentPlanGenerator:
    """Get the global treatment planner instance (singleton)."""
    global _treatment_planner
    if _treatment_planner is None:
        _treatment_planner = TreatmentPlanGenerator()
    return _treatment_planner
