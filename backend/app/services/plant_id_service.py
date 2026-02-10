"""
Plant.id API Service
Integrates with Plant.id API for accurate plant identification and disease detection.
"""
import requests
import base64
import logging
from typing import Dict, List, Optional, Tuple
from io import BytesIO
from PIL import Image

from ..config import settings

logger = logging.getLogger(__name__)


class PlantIdService:
    """Service for interacting with Plant.id API."""

    def __init__(self):
        self.api_key = settings.plant_id_api_key
        self.api_url = settings.plant_id_api_url
        self.headers = {
            "Api-Key": self.api_key,
            "Content-Type": "application/json"
        }

    def identify_plant(self, image_bytes: bytes) -> Dict:
        """
        Identify plant and detect diseases using Plant.id API.

        Args:
            image_bytes: Raw image bytes

        Returns:
            Dictionary with identification results

        Raises:
            Exception: If API call fails
        """
        try:
            # Convert image to base64
            base64_image = base64.b64encode(image_bytes).decode('utf-8')

            # Prepare API request with correct Plant.id API v3 modifiers
            payload = {
                "images": [base64_image],
                "similar_images": True,
                "health": "all",  # Include health assessment
                "disease_model": "full",  # Get full disease information
                # Plant.id API v3 doesn't use array-style detail requests
                # All plant details are returned by default in the response
            }

            # Make API request
            logger.info("Sending request to Plant.id API...")
            response = requests.post(
                f"{self.api_url}/identification",
                json=payload,
                headers=self.headers,
                timeout=30
            )

            if response.status_code != 200 and response.status_code != 201:
                logger.error(f"Plant.id API error: {response.status_code} - {response.text}")
                raise Exception(f"Plant.id API request failed with status {response.status_code}")

            result = response.json()
            logger.info("Plant.id API response received successfully")

            return self._parse_response(result)

        except requests.exceptions.Timeout:
            logger.error("Plant.id API request timed out")
            raise Exception("Plant identification service timed out. Please try again.")
        except requests.exceptions.RequestException as e:
            logger.error(f"Plant.id API request error: {e}")
            raise Exception(f"Failed to connect to plant identification service: {str(e)}")
        except Exception as e:
            logger.error(f"Plant identification failed: {e}")
            raise

    def _parse_response(self, response: Dict) -> Dict:
        """
        Parse Plant.id API response into our application format with ALL details.

        Args:
            response: Raw API response

        Returns:
            Parsed plant identification data with complete details
        """
        try:
            # Get top suggestion
            suggestions = response.get("result", {}).get("classification", {}).get("suggestions", [])

            if not suggestions:
                return self._create_unknown_result()

            top_suggestion = suggestions[0]
            details = top_suggestion.get("details", {})

            # Extract basic plant information
            plant_name = top_suggestion.get("name", "Unknown Plant")
            common_names = details.get("common_names", [])
            common_name = common_names[0] if common_names else plant_name
            probability = top_suggestion.get("probability", 0.0)

            # Extract taxonomy
            taxonomy = details.get("taxonomy", {})

            # Extract description
            description_obj = details.get("description", {})
            if isinstance(description_obj, dict):
                description = description_obj.get("value", "")
                description_citation = description_obj.get("citation", "")
            else:
                description = str(description_obj) if description_obj else ""
                description_citation = ""

            # Extract image information
            image_obj = details.get("image", {})
            if isinstance(image_obj, dict):
                image_url = image_obj.get("value", "")
                image_citation = image_obj.get("citation", "")
            else:
                image_url = ""
                image_citation = ""

            # Extract similar images
            similar_images = top_suggestion.get("similar_images", [])

            # Extract health information
            is_healthy = response.get("result", {}).get("is_healthy", {}).get("binary", True)
            health_assessment = response.get("result", {}).get("disease", {})

            # Get disease information if unhealthy
            disease_name = "Healthy"
            disease_description = None
            disease_common_names = []
            treatment = None

            if not is_healthy and health_assessment:
                disease_suggestions = health_assessment.get("suggestions", [])
                if disease_suggestions:
                    top_disease = disease_suggestions[0]
                    disease_name = top_disease.get("name", "Unknown Disease")
                    disease_details = top_disease.get("details", {})

                    # Get disease description
                    disease_desc_obj = disease_details.get("description")
                    if isinstance(disease_desc_obj, dict):
                        disease_description = disease_desc_obj.get("value", "")
                    else:
                        disease_description = str(disease_desc_obj) if disease_desc_obj else None

                    disease_common_names = disease_details.get("common_names", [])

                    # Get treatment information
                    treatment_info = disease_details.get("treatment", {})
                    if isinstance(treatment_info, dict):
                        treatment = {
                            "chemical": treatment_info.get("chemical", []),
                            "biological": treatment_info.get("biological", []),
                            "prevention": treatment_info.get("prevention", [])
                        }

            # Build comprehensive result with ALL details
            result = {
                # Basic identification
                "species": plant_name,
                "common_name": common_name,
                "common_names": common_names,
                "confidence": probability,

                # Taxonomy
                "taxonomy": {
                    "kingdom": taxonomy.get("kingdom", ""),
                    "phylum": taxonomy.get("phylum", ""),
                    "class": taxonomy.get("class", ""),
                    "order": taxonomy.get("order", ""),
                    "family": taxonomy.get("family", ""),
                    "genus": taxonomy.get("genus", "")
                },

                # Scientific information
                "rank": details.get("rank", ""),
                "synonyms": details.get("synonyms", []),
                "gbif_id": details.get("gbif_id"),
                "inaturalist_id": details.get("inaturalist_id"),

                # URLs and references
                "url": details.get("url", ""),
                "wiki_url": details.get("url", ""),

                # Description
                "description": description,
                "description_citation": description_citation,

                # Images
                "image_url": image_url,
                "image_citation": image_citation,
                "similar_images": [
                    {
                        "url": img.get("url", ""),
                        "similarity": img.get("similarity", 0.0),
                        "license": img.get("license_name", ""),
                        "citation": img.get("citation", "")
                    }
                    for img in similar_images[:3]  # Top 3 similar images
                ],

                # Edible and care information
                "edible_parts": details.get("edible_parts", []),
                "watering": details.get("watering", {}),

                # Health status
                "is_healthy": is_healthy,
                "disease_name": disease_name,
                "disease_description": disease_description,
                "disease_common_names": disease_common_names,
                "treatment": treatment,

                # Alternative suggestions
                "all_suggestions": [
                    {
                        "name": s.get("name", "Unknown"),
                        "probability": s.get("probability", 0.0),
                        "common_names": s.get("details", {}).get("common_names", [])
                    }
                    for s in suggestions[:5]
                ]
            }

            logger.info(f"Identified: {plant_name} (confidence: {probability:.2f})")
            logger.info(f"Taxonomy: {taxonomy.get('family', 'Unknown')} family")

            return result

        except Exception as e:
            logger.error(f"Failed to parse Plant.id response: {e}")
            return self._create_unknown_result()

    def _create_unknown_result(self) -> Dict:
        """Create a result for unknown plants with complete structure."""
        return {
            "species": "Unknown Plant",
            "common_name": "Unknown",
            "common_names": [],
            "confidence": 0.0,
            "taxonomy": {
                "kingdom": "",
                "phylum": "",
                "class": "",
                "order": "",
                "family": "",
                "genus": ""
            },
            "rank": "",
            "synonyms": [],
            "gbif_id": None,
            "inaturalist_id": None,
            "url": "",
            "wiki_url": "",
            "description": "",
            "description_citation": "",
            "image_url": "",
            "image_citation": "",
            "similar_images": [],
            "edible_parts": [],
            "watering": {},
            "is_healthy": True,
            "disease_name": "Unknown",
            "disease_description": None,
            "disease_common_names": [],
            "treatment": None,
            "all_suggestions": []
        }


# Global service instance
_plant_id_service: Optional[PlantIdService] = None


def get_plant_id_service() -> PlantIdService:
    """
    Get the global Plant.id service instance.

    Returns:
        PlantIdService instance
    """
    global _plant_id_service

    if _plant_id_service is None:
        _plant_id_service = PlantIdService()

    return _plant_id_service
