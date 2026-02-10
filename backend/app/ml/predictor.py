"""
Inference engine for plant disease prediction.
Combines model and preprocessor to make predictions on plant images.
"""
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

from .model import load_model, parse_class_name, PLANT_CLASSES
from .preprocessor import (
    preprocess_from_bytes,
    preprocess_from_path,
    preprocess_image
)
from ..config import settings

logger = logging.getLogger(__name__)


class PredictionResult:
    """Container for prediction results."""

    def __init__(
        self,
        species: str,
        disease: str,
        is_healthy: bool,
        confidence: float,
        all_predictions: List[Tuple[str, float]]
    ):
        self.species = species
        self.disease = disease
        self.is_healthy = is_healthy
        self.confidence = confidence
        self.all_predictions = all_predictions

    def to_dict(self) -> Dict:
        """Convert to dictionary format."""
        return {
            "species": self.species,
            "disease": self.disease,
            "is_healthy": self.is_healthy,
            "confidence": float(self.confidence),
            "health_status": "healthy" if self.is_healthy else (
                "severe_disease" if self.confidence > 0.8 else "mild_disease"
            ),
            "top_predictions": [
                {"class": cls, "confidence": float(conf)}
                for cls, conf in self.all_predictions[:5]
            ]
        }

    def __repr__(self):
        return f"PredictionResult(species={self.species}, disease={self.disease}, confidence={self.confidence:.2f})"


def predict_from_bytes(image_bytes: bytes, top_k: int = 5) -> PredictionResult:
    """
    Make prediction from raw image bytes.

    Args:
        image_bytes: Raw image file bytes
        top_k: Number of top predictions to return

    Returns:
        PredictionResult object with prediction details

    Raises:
        Exception: If prediction fails
    """
    try:
        # Load model
        model = load_model()

        # Preprocess image
        preprocessed, original_image = preprocess_from_bytes(image_bytes)

        # Add batch dimension: (height, width, 3) -> (1, height, width, 3)
        input_tensor = np.expand_dims(preprocessed, axis=0)

        # Run inference
        predictions = model.predict(input_tensor, verbose=0)

        # Get prediction results
        result = _parse_predictions(predictions[0], top_k)

        logger.info(f"Prediction: {result.species} - {result.disease} (confidence: {result.confidence:.2f})")

        return result

    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise Exception(f"Failed to make prediction: {str(e)}")


def predict_from_path(image_path: str, top_k: int = 5) -> PredictionResult:
    """
    Make prediction from image file path.

    Args:
        image_path: Path to image file
        top_k: Number of top predictions to return

    Returns:
        PredictionResult object with prediction details

    Raises:
        Exception: If prediction fails
    """
    try:
        # Load model
        model = load_model()

        # Preprocess image
        preprocessed, original_image = preprocess_from_path(image_path)

        # Add batch dimension
        input_tensor = np.expand_dims(preprocessed, axis=0)

        # Run inference
        predictions = model.predict(input_tensor, verbose=0)

        # Get prediction results
        result = _parse_predictions(predictions[0], top_k)

        logger.info(f"Prediction: {result.species} - {result.disease} (confidence: {result.confidence:.2f})")

        return result

    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise Exception(f"Failed to make prediction: {str(e)}")


def predict_batch(image_bytes_list: List[bytes], top_k: int = 5) -> List[PredictionResult]:
    """
    Make predictions on a batch of images.
    More efficient than individual predictions for multiple images.

    Args:
        image_bytes_list: List of raw image file bytes
        top_k: Number of top predictions to return per image

    Returns:
        List of PredictionResult objects
    """
    try:
        # Load model
        model = load_model()

        # Preprocess all images
        preprocessed_images = []
        for image_bytes in image_bytes_list:
            preprocessed, _ = preprocess_from_bytes(image_bytes)
            preprocessed_images.append(preprocessed)

        # Stack into batch
        batch_tensor = np.array(preprocessed_images)

        # Run inference on batch
        predictions = model.predict(batch_tensor, verbose=0)

        # Parse all predictions
        results = [_parse_predictions(pred, top_k) for pred in predictions]

        logger.info(f"Batch prediction completed: {len(results)} images")

        return results

    except Exception as e:
        logger.error(f"Batch prediction failed: {e}")
        raise Exception(f"Failed to make batch prediction: {str(e)}")


def _parse_predictions(predictions: np.ndarray, top_k: int = 5) -> PredictionResult:
    """
    Parse model predictions into a PredictionResult.

    Args:
        predictions: Numpy array of class probabilities
        top_k: Number of top predictions to include

    Returns:
        PredictionResult object
    """
    # Get top k predictions
    top_indices = np.argsort(predictions)[-top_k:][::-1]
    top_predictions = [
        (PLANT_CLASSES[i], predictions[i])
        for i in top_indices
    ]

    # Get top prediction
    top_class = PLANT_CLASSES[top_indices[0]]
    top_confidence = predictions[top_indices[0]]

    # Parse class name
    species, disease, is_healthy = parse_class_name(top_class)

    # Create result
    result = PredictionResult(
        species=species,
        disease=disease,
        is_healthy=is_healthy,
        confidence=top_confidence,
        all_predictions=top_predictions
    )

    return result


def get_confidence_level(confidence: float) -> str:
    """
    Convert confidence score to human-readable level.

    Args:
        confidence: Confidence score (0-1)

    Returns:
        Confidence level string
    """
    if confidence >= 0.9:
        return "Very High"
    elif confidence >= 0.75:
        return "High"
    elif confidence >= 0.6:
        return "Medium"
    elif confidence >= 0.4:
        return "Low"
    else:
        return "Very Low"


def is_prediction_reliable(confidence: float) -> bool:
    """
    Check if prediction confidence is above threshold.

    Args:
        confidence: Confidence score (0-1)

    Returns:
        True if reliable, False otherwise
    """
    return confidence >= settings.confidence_threshold
