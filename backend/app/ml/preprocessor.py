"""
Image preprocessing pipeline for plant disease detection.
Handles image loading, resizing, normalization, and augmentation.
"""
import numpy as np
from PIL import Image
import io
from typing import Tuple, Optional
import logging

from ..config import settings

logger = logging.getLogger(__name__)


def load_image_from_bytes(image_bytes: bytes) -> Image.Image:
    """
    Load image from raw bytes.

    Args:
        image_bytes: Raw image file bytes

    Returns:
        PIL Image object

    Raises:
        ValueError: If image cannot be loaded
    """
    try:
        image = Image.open(io.BytesIO(image_bytes))
        # Convert to RGB if necessary (handles RGBA, grayscale, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        return image
    except Exception as e:
        logger.error(f"Failed to load image: {e}")
        raise ValueError(f"Invalid image file: {str(e)}")


def load_image_from_path(image_path: str) -> Image.Image:
    """
    Load image from file path.

    Args:
        image_path: Path to image file

    Returns:
        PIL Image object

    Raises:
        ValueError: If image cannot be loaded
    """
    try:
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        return image
    except Exception as e:
        logger.error(f"Failed to load image from {image_path}: {e}")
        raise ValueError(f"Invalid image file: {str(e)}")


def get_image_dimensions(image: Image.Image) -> Tuple[int, int]:
    """
    Get image dimensions (width, height).

    Args:
        image: PIL Image object

    Returns:
        Tuple of (width, height)
    """
    return image.size


def resize_image(image: Image.Image, target_size: int = None) -> Image.Image:
    """
    Resize image to target size while maintaining aspect ratio.
    Then center crop to square.

    Args:
        image: PIL Image object
        target_size: Target size for square output (default from settings)

    Returns:
        Resized PIL Image object
    """
    if target_size is None:
        target_size = settings.model_input_size

    # Get original dimensions
    width, height = image.size

    # Calculate scaling factor to make shortest side = target_size
    scale = target_size / min(width, height)
    new_width = int(width * scale)
    new_height = int(height * scale)

    # Resize image
    image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

    # Center crop to square
    left = (new_width - target_size) // 2
    top = (new_height - target_size) // 2
    right = left + target_size
    bottom = top + target_size

    image = image.crop((left, top, right, bottom))

    return image


def normalize_image(image: Image.Image) -> np.ndarray:
    """
    Convert PIL Image to normalized numpy array for model input.

    Args:
        image: PIL Image object (should be already resized to model input size)

    Returns:
        Normalized numpy array with shape (height, width, 3)
        Values are in range [0, 1]
    """
    # Convert to numpy array
    img_array = np.array(image, dtype=np.float32)

    # Normalize to [0, 1]
    img_array = img_array / 255.0

    return img_array


def preprocess_image(image: Image.Image, target_size: int = None) -> np.ndarray:
    """
    Complete preprocessing pipeline: resize and normalize.

    Args:
        image: PIL Image object
        target_size: Target size for square output (default from settings)

    Returns:
        Preprocessed numpy array ready for model inference
        Shape: (height, width, 3)
    """
    # Resize to target size
    image = resize_image(image, target_size)

    # Normalize
    normalized = normalize_image(image)

    return normalized


def preprocess_batch(images: list[Image.Image], target_size: int = None) -> np.ndarray:
    """
    Preprocess a batch of images.

    Args:
        images: List of PIL Image objects
        target_size: Target size for square output (default from settings)

    Returns:
        Numpy array with shape (batch_size, height, width, 3)
    """
    preprocessed_images = [preprocess_image(img, target_size) for img in images]
    return np.array(preprocessed_images)


def preprocess_from_bytes(image_bytes: bytes, target_size: int = None) -> Tuple[np.ndarray, Image.Image]:
    """
    Complete preprocessing from raw image bytes.

    Args:
        image_bytes: Raw image file bytes
        target_size: Target size for square output (default from settings)

    Returns:
        Tuple of (preprocessed_array, original_image)
    """
    # Load image
    image = load_image_from_bytes(image_bytes)

    # Preprocess
    preprocessed = preprocess_image(image, target_size)

    return preprocessed, image


def preprocess_from_path(image_path: str, target_size: int = None) -> Tuple[np.ndarray, Image.Image]:
    """
    Complete preprocessing from image file path.

    Args:
        image_path: Path to image file
        target_size: Target size for square output (default from settings)

    Returns:
        Tuple of (preprocessed_array, original_image)
    """
    # Load image
    image = load_image_from_path(image_path)

    # Preprocess
    preprocessed = preprocess_image(image, target_size)

    return preprocessed, image


def augment_image(image: np.ndarray) -> list[np.ndarray]:
    """
    Apply data augmentation for test-time augmentation (TTA).
    Helps improve prediction accuracy.

    Args:
        image: Preprocessed numpy array

    Returns:
        List of augmented images (original + flipped + rotated)
    """
    augmented = [image]

    # Horizontal flip
    augmented.append(np.fliplr(image))

    # Small rotations (for plants, large rotations may not make sense)
    # Note: This is optional and can be enabled for better accuracy

    return augmented


# Validation functions

def is_valid_image_format(filename: str) -> bool:
    """
    Check if filename has a valid image extension.

    Args:
        filename: Name of the file

    Returns:
        True if valid format, False otherwise
    """
    extension = filename.lower().split('.')[-1]
    return extension in settings.allowed_extensions


def validate_image_size(image_bytes: bytes) -> bool:
    """
    Check if image size is within allowed limits.

    Args:
        image_bytes: Raw image file bytes

    Returns:
        True if size is valid, False otherwise
    """
    size = len(image_bytes)
    return size <= settings.max_file_size
