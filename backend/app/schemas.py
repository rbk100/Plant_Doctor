"""
Pydantic schemas for request/response validation.
These schemas define the shape of data going in and out of the API.
"""
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import TYPE_CHECKING, List, Dict, Optional, Any
from datetime import datetime

if TYPE_CHECKING:
    pass  # Forward references will be handled by __future__ annotations


class SoilRecommendation(BaseModel):
    """Soil quality and amendment recommendations."""
    soil_type: str = Field(..., description="Recommended soil type (loamy, sandy, clay)")
    ph_range: str = Field(..., description="Optimal pH range (e.g., '6.0-7.0')")
    ph_min: float = Field(..., description="Minimum pH value")
    ph_max: float = Field(..., description="Maximum pH value")
    amendments: List[str] = Field(default=[], description="Suggested soil amendments")
    drainage: str = Field(..., description="Drainage requirements")
    description: str = Field(..., description="Detailed soil recommendation")


class FertilizerRecommendation(BaseModel):
    """Fertilizer recommendations with NPK ratios."""
    npk_ratio: str = Field(..., description="Recommended NPK ratio (e.g., '10-10-10')")
    nitrogen_level: str = Field(..., description="Nitrogen need: low, moderate, high")
    phosphorus_level: str = Field(..., description="Phosphorus need: low, moderate, high")
    potassium_level: str = Field(..., description="Potassium need: low, moderate, high")
    application_frequency: str = Field(..., description="How often to apply fertilizer")
    organic_options: List[str] = Field(default=[], description="Organic fertilizer suggestions")
    synthetic_options: List[str] = Field(default=[], description="Synthetic fertilizer suggestions")
    special_notes: Optional[str] = Field(None, description="Additional fertilizer notes")


class CareTask(BaseModel):
    """Individual care task."""
    task: str = Field(..., description="Task description")
    frequency: str = Field(..., description="How often to perform (daily, weekly, monthly)")
    priority: str = Field(..., description="Priority level: high, medium, low")
    category: str = Field(..., description="Category: watering, pruning, monitoring, etc.")


class CareTaskList(BaseModel):
    """Collection of care tasks."""
    daily_tasks: List[CareTask] = Field(default=[], description="Tasks to do daily")
    weekly_tasks: List[CareTask] = Field(default=[], description="Tasks to do weekly")
    monthly_tasks: List[CareTask] = Field(default=[], description="Tasks to do monthly")
    seasonal_tasks: List[CareTask] = Field(default=[], description="Season-specific tasks")


class PlantTaxonomy(BaseModel):
    """Plant taxonomy classification."""
    kingdom: str = ""
    phylum: str = ""
    class_name: str = Field(default="", alias="class")
    order: str = ""
    family: str = ""
    genus: str = ""

    class Config:
        populate_by_name = True


class SimilarImage(BaseModel):
    """Similar plant image reference."""
    url: str
    similarity: float
    license: str = ""
    citation: str = ""


class PlantDetails(BaseModel):
    """Enhanced plant details from Plant.id API."""
    # All common names
    common_names: List[str] = []

    # Taxonomy
    taxonomy: Optional[PlantTaxonomy] = None

    # Scientific information
    rank: str = ""
    synonyms: List[str] = []
    gbif_id: Optional[int] = None
    inaturalist_id: Optional[int] = None

    # URLs and references
    url: str = ""
    wiki_url: str = ""

    # Description
    description: str = ""
    description_citation: str = ""

    # Images
    image_url: str = ""
    image_citation: str = ""
    similar_images: List[SimilarImage] = []

    # Edible and care information
    edible_parts: List[str] = []
    watering: Dict[str, Any] = {}


class DiseaseDetails(BaseModel):
    """Disease information details."""
    disease_common_names: List[str] = []
    disease_description: Optional[str] = None
    treatment: Optional[Dict[str, List[str]]] = None


# ========== Treatment Plan Schemas (defined before AnalysisResult to avoid forward ref issues) ==========

class ProductNeeded(BaseModel):
    """Product or material needed for a treatment step."""
    name: str = Field(..., description="Product name")
    type: str = Field(..., description="Product type (tool, fungicide, etc.)")
    optional: bool = Field(default=False, description="Whether product is optional")


class TreatmentStep(BaseModel):
    """Individual step in a treatment plan."""
    step_number: int = Field(..., description="Step number in sequence")
    title: str = Field(..., description="Step title")
    description: str = Field(..., description="Step description")
    timing_description: Optional[str] = Field(None, description="When to perform this step")
    specific_method: Optional[str] = Field(None, description="Detailed method/instructions")
    checklist_items: List[str] = Field(default=[], description="Checklist items for this step")
    products_needed: List[ProductNeeded] = Field(default=[], description="Products needed")
    warnings: List[str] = Field(default=[], description="Important warnings")
    is_completed: bool = Field(default=False, description="Whether step is completed")
    completed_at: Optional[datetime] = Field(None, description="When step was completed")

    class Config:
        from_attributes = True


class TreatmentPlan(BaseModel):
    """Complete treatment plan for a plant disease."""
    id: Optional[int] = Field(None, description="Treatment plan ID")
    analysis_id: int = Field(..., description="Associated analysis ID")
    disease_name: str = Field(..., description="Disease being treated")
    disease_category: str = Field(..., description="Disease category (fungal, bacterial, etc.)")
    severity: str = Field(..., description="Severity level: mild, moderate, severe")
    can_be_saved: bool = Field(..., description="Whether plant can likely be saved")
    expected_recovery_time: str = Field(..., description="Expected recovery time")
    treatment_duration_days: int = Field(..., description="Treatment duration in days")
    prognosis_notes: str = Field(..., description="Detailed prognosis")
    status: str = Field(default="active", description="Plan status: active, completed, abandoned")
    progress_percentage: float = Field(default=0.0, description="Overall progress (0-100)")
    next_action_description: str = Field(..., description="Next action to take")
    next_followup_date: Optional[datetime] = Field(None, description="Next follow-up date")
    steps: List[TreatmentStep] = Field(default=[], description="Treatment steps")
    progress_photos: List['ProgressPhoto'] = Field(default=[], description="Progress photos tracking recovery")
    created_at: Optional[datetime] = Field(None, description="When plan was created")
    updated_at: Optional[datetime] = Field(None, description="When plan was last updated")

    class Config:
        from_attributes = True


class TreatmentPlanCreate(BaseModel):
    """Request to create a treatment plan."""
    analysis_id: int = Field(..., description="Analysis ID to create plan for")


class TreatmentStepUpdate(BaseModel):
    """Update a treatment step's completion status."""
    is_completed: bool = Field(..., description="Whether step is completed")
    completion_notes: Optional[str] = Field(None, description="Notes about completion")


class ProgressPhoto(BaseModel):
    """Progress photo for tracking recovery over time."""
    id: int = Field(..., description="Photo ID")
    treatment_plan_id: int = Field(..., description="Treatment plan ID")
    image_path: str = Field(..., description="Path to uploaded image")
    upload_date: datetime = Field(..., description="When photo was uploaded")
    days_since_treatment_start: Optional[int] = Field(None, description="Days since treatment started")
    health_improvement_score: Optional[float] = Field(None, description="User-provided health score (0-100)")
    user_notes: Optional[str] = Field(None, description="User notes about progress")
    visible_changes: Optional[List[dict]] = Field(None, description="Observed changes")
    ai_health_assessment: Optional[str] = Field(None, description="AI health assessment (healthy/diseased)")
    ai_confidence: Optional[float] = Field(None, description="AI confidence score")
    image_width: Optional[int] = Field(None, description="Image width in pixels")
    image_height: Optional[int] = Field(None, description="Image height in pixels")

    class Config:
        from_attributes = True


class RecoveryTimeline(BaseModel):
    """Complete recovery timeline with all progress photos."""
    treatment_plan_id: int = Field(..., description="Treatment plan ID")
    treatment_start_date: datetime = Field(..., description="When treatment started")
    total_days_elapsed: int = Field(..., description="Days since treatment started")
    initial_photo_path: str = Field(..., description="Original analysis photo")
    progress_photos: List[ProgressPhoto] = Field(default=[], description="All progress photos")
    overall_improvement: Optional[float] = Field(None, description="Overall improvement percentage")

    class Config:
        from_attributes = True


class HealthComparisonMetrics(BaseModel):
    """Metrics comparing before/after health states."""
    initial_health_status: str = Field(..., description="Initial health status")
    current_health_status: str = Field(..., description="Current health status")
    improvement_percentage: float = Field(..., description="Calculated improvement percentage")
    days_elapsed: int = Field(..., description="Days between initial and current photos")
    visible_improvements: List[str] = Field(default=[], description="List of observed improvements")


class AnalysisResult(BaseModel):
    """Complete analysis result returned to the user with ALL Plant.id details."""
    id: int = Field(..., description="Analysis ID")
    timestamp: datetime = Field(..., description="When the analysis was performed")

    # Plant identification
    plant_species: Optional[str] = Field(None, description="Identified plant species")
    common_name: Optional[str] = Field(None, description="Common name of the plant")
    confidence_score: Optional[float] = Field(None, description="Confidence score (0-1)")

    # Health analysis
    health_status: Optional[str] = Field(None, description="Overall health status")
    disease_name: Optional[str] = Field(None, description="Identified disease if any")

    # Enhanced Plant.id details
    plant_details: Optional[PlantDetails] = Field(None, description="Complete plant information from Plant.id")
    disease_details: Optional[DiseaseDetails] = Field(None, description="Disease information if unhealthy")

    # Recommendations
    soil_recommendation: Optional[SoilRecommendation] = None
    fertilizer_recommendation: Optional[FertilizerRecommendation] = None
    care_tasks: Optional[CareTaskList] = None

    # Treatment plan (for diseased plants) - forward reference
    treatment_plan: Optional[TreatmentPlan] = Field(None, description="Treatment plan if disease detected")

    # Image metadata
    image_path: str = Field(..., description="Path to uploaded image")
    image_width: Optional[int] = None
    image_height: Optional[int] = None

    class Config:
        from_attributes = True


class AnalysisSummary(BaseModel):
    """Summary of an analysis for list views."""
    id: int
    timestamp: datetime
    plant_species: Optional[str]
    common_name: Optional[str]
    health_status: Optional[str]
    confidence_score: Optional[float]

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    """Response after image upload."""
    message: str = Field(..., description="Status message")
    filename: str = Field(..., description="Uploaded filename")
    file_size: int = Field(..., description="File size in bytes")
    analysis_id: Optional[int] = Field(None, description="Analysis ID if processing started")


class ErrorResponse(BaseModel):
    """Error response format."""
    detail: str = Field(..., description="Error description")
    error_code: Optional[str] = Field(None, description="Error code for client handling")


class HealthCheck(BaseModel):
    """Health check response."""
    status: str = Field(..., description="API status")
    version: str = Field(..., description="API version")
    model_loaded: bool = Field(..., description="Whether ML model is loaded")
    database_connected: bool = Field(..., description="Whether database is accessible")
