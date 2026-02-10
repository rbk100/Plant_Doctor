"""
TensorFlow model management and loading.
Handles lazy loading of the plant disease detection model.
"""
import tensorflow as tf
import os
from typing import Optional
import logging

from ..config import settings

logger = logging.getLogger(__name__)

# Global model instance (loaded once, reused for all predictions)
_model: Optional[tf.keras.Model] = None
_model_loaded: bool = False


# PlantVillage dataset classes (38 classes)
# This is a simplified version - in production, load from a JSON file
PLANT_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scab",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy"
]


def parse_class_name(class_name: str) -> tuple[str, str, bool]:
    """
    Parse class name into plant species, disease name, and health status.

    Args:
        class_name: Raw class name from model prediction (e.g., "Tomato___Late_blight")

    Returns:
        Tuple of (species, disease_name, is_healthy)

    Example:
        >>> parse_class_name("Tomato___Late_blight")
        ("Tomato", "Late_blight", False)
        >>> parse_class_name("Apple___healthy")
        ("Apple", "Healthy", True)
    """
    parts = class_name.split("___")
    if len(parts) != 2:
        return (class_name, "Unknown", False)

    species = parts[0].replace("_", " ").title()
    disease = parts[1].replace("_", " ").title()
    is_healthy = "healthy" in parts[1].lower()

    return (species, disease, is_healthy)


def create_model() -> tf.keras.Model:
    """
    Create the plant disease classification model.

    This function creates a MobileNetV2-based model for plant disease detection.
    In production, you would load a pre-trained model from disk.

    Returns:
        Compiled Keras model
    """
    # Check if a pre-trained model exists
    if os.path.exists(settings.model_path):
        logger.info(f"Loading pre-trained model from {settings.model_path}")
        try:
            model = tf.keras.models.load_model(settings.model_path)
            logger.info("[+] Pre-trained model loaded successfully")
            return model
        except Exception as e:
            logger.error(f"[!] Failed to load model: {e}")
            logger.info("Creating new model instead...")

    # Create a new model using MobileNetV2 from tf.keras.applications
    logger.info("Creating new MobileNetV2-based model...")

    input_shape = (settings.model_input_size, settings.model_input_size, 3)

    # Use MobileNetV2 as base model (pre-trained on ImageNet)
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights='imagenet',
        pooling='avg'  # Global average pooling
    )
    base_model.trainable = False  # Freeze the base model

    # Build the model using Functional API
    inputs = tf.keras.Input(shape=input_shape)
    x = base_model(inputs, training=False)
    x = tf.keras.layers.Dropout(0.2)(x)
    outputs = tf.keras.layers.Dense(len(PLANT_CLASSES), activation='softmax')(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs)

    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    logger.info(f"[+] Model created with {len(PLANT_CLASSES)} classes")

    # Note: In production, you would fine-tune this model on PlantVillage dataset
    # For now, this is a base model that can be improved with training

    return model


def load_model() -> tf.keras.Model:
    """
    Load the ML model (lazy loading).
    Model is loaded once and cached for subsequent requests.

    Returns:
        Loaded Keras model
    """
    global _model, _model_loaded

    if _model is None and not _model_loaded:
        try:
            logger.info("🧠 Loading plant disease detection model...")
            _model = create_model()
            _model_loaded = True
            logger.info("✅ Model loaded and ready for inference")
        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            _model_loaded = False
            raise Exception(f"Failed to load ML model: {str(e)}")

    return _model


def is_model_loaded() -> bool:
    """
    Check if the model is currently loaded.

    Returns:
        True if model is loaded, False otherwise
    """
    return _model_loaded and _model is not None


def get_model() -> Optional[tf.keras.Model]:
    """
    Get the loaded model instance.

    Returns:
        The model instance or None if not loaded
    """
    return _model
