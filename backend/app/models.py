"""
SQLAlchemy database models for Plant Doctor API.
Defines the database schema for storing plant analyses.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class Analysis(Base):
    """
    Stores plant analysis results from uploaded images.
    Each analysis includes the image, predictions, and recommendations.
    """
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # ML Predictions
    plant_species = Column(String, nullable=True)
    common_name = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    health_status = Column(String, nullable=True)  # healthy, mild_disease, severe_disease
    disease_name = Column(String, nullable=True)

    # Recommendations (stored as JSON for flexibility)
    soil_recommendation = Column(JSON, nullable=True)
    fertilizer_recommendation = Column(JSON, nullable=True)
    care_tasks = Column(JSON, nullable=True)

    # Additional metadata
    image_size = Column(Integer, nullable=True)  # File size in bytes
    image_width = Column(Integer, nullable=True)
    image_height = Column(Integer, nullable=True)

    def __repr__(self):
        return f"<Analysis(id={self.id}, species={self.plant_species}, health={self.health_status})>"


class PlantRecord(Base):
    """
    Reference database of plant species with care information.
    Pre-populated with common plants and their requirements.
    """
    __tablename__ = "plant_records"

    id = Column(Integer, primary_key=True, index=True)
    species = Column(String, unique=True, nullable=False, index=True)
    common_name = Column(String, nullable=False)

    # Plant characteristics
    plant_type = Column(String, nullable=True)  # vegetable, fruit, flower, herb, etc.
    scientific_name = Column(String, nullable=True)

    # Care requirements
    water_needs = Column(String, nullable=True)  # low, moderate, high
    light_requirements = Column(String, nullable=True)  # full_sun, partial_shade, full_shade
    soil_type = Column(String, nullable=True)  # loamy, sandy, clay
    soil_ph_min = Column(Float, nullable=True)
    soil_ph_max = Column(Float, nullable=True)

    # Fertilizer needs
    nitrogen_need = Column(String, nullable=True)  # low, moderate, high
    phosphorus_need = Column(String, nullable=True)
    potassium_need = Column(String, nullable=True)

    # Additional care information (stored as JSON)
    care_tips = Column(JSON, nullable=True)
    common_diseases = Column(JSON, nullable=True)
    harvest_info = Column(JSON, nullable=True)

    def __repr__(self):
        return f"<PlantRecord(species={self.species}, common_name={self.common_name})>"


class TreatmentPlan(Base):
    """
    Structured treatment plans for sick plants.
    Provides step-by-step actionable treatment with progress tracking.
    """
    __tablename__ = "treatment_plans"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Treatment information
    disease_name = Column(String, nullable=False)
    disease_category = Column(String, nullable=False)  # fungal, bacterial, viral, pest, environmental
    severity = Column(String, nullable=False)  # mild, moderate, severe
    treatment_duration_days = Column(Integer, nullable=True)
    expected_recovery_time = Column(String, nullable=True)  # "7-10 days", "2-3 weeks"

    # Treatment status
    status = Column(String, default="active")  # active, completed, abandoned
    progress_percentage = Column(Float, default=0.0)

    # Next action
    next_followup_date = Column(DateTime(timezone=True), nullable=True)
    next_action_description = Column(String, nullable=True)

    # Prognosis
    can_be_saved = Column(Boolean, default=True)
    prognosis_notes = Column(Text, nullable=True)

    # Relationships
    steps = relationship("TreatmentStep", back_populates="treatment_plan", cascade="all, delete-orphan")
    progress_photos = relationship("ProgressPhoto", back_populates="treatment_plan", cascade="all, delete-orphan", order_by="ProgressPhoto.upload_date")

    def __repr__(self):
        return f"<TreatmentPlan(id={self.id}, disease={self.disease_name}, status={self.status})>"


class TreatmentStep(Base):
    """
    Individual steps in a treatment plan.
    Each step has a description, checklist items, and completion tracking.
    """
    __tablename__ = "treatment_steps"

    id = Column(Integer, primary_key=True, index=True)
    treatment_plan_id = Column(Integer, ForeignKey("treatment_plans.id"), nullable=False)

    # Step information
    step_number = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    # Timing
    timing_description = Column(String, nullable=True)  # "Immediately", "After 7 days", etc.
    scheduled_for = Column(DateTime(timezone=True), nullable=True)

    # Details
    specific_method = Column(Text, nullable=True)  # Specific concentrations, application methods
    products_needed = Column(JSON, nullable=True)  # List of products/materials needed
    photo_guide_url = Column(String, nullable=True)  # Optional photo guide

    # Checklist items
    checklist_items = Column(JSON, nullable=True)  # Array of checklist items

    # Completion tracking
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    completion_notes = Column(Text, nullable=True)

    # Warnings
    warnings = Column(JSON, nullable=True)  # Array of warning messages

    # Relationship
    treatment_plan = relationship("TreatmentPlan", back_populates="steps")

    def __repr__(self):
        return f"<TreatmentStep(id={self.id}, step={self.step_number}, title={self.title})>"


class ProgressPhoto(Base):
    """
    Progress photos for tracking plant recovery over time.
    Linked to treatment plans to monitor healing progress with before/after comparison.
    """
    __tablename__ = "progress_photos"

    id = Column(Integer, primary_key=True, index=True)
    treatment_plan_id = Column(Integer, ForeignKey("treatment_plans.id", ondelete="CASCADE"), nullable=False)

    # Photo information
    image_path = Column(String, nullable=False)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    days_since_treatment_start = Column(Integer, nullable=True)  # Auto-calculated from treatment start

    # User assessment
    health_improvement_score = Column(Float, nullable=True)  # 0-100 scale
    user_notes = Column(Text, nullable=True)
    visible_changes = Column(JSON, nullable=True)  # Array of observed improvements

    # Image metadata
    image_size = Column(Integer, nullable=True)
    image_width = Column(Integer, nullable=True)
    image_height = Column(Integer, nullable=True)

    # Optional AI re-assessment
    ai_health_assessment = Column(String, nullable=True)  # healthy, diseased, improving
    ai_confidence = Column(Float, nullable=True)

    # Relationship
    treatment_plan = relationship("TreatmentPlan", back_populates="progress_photos")

    def __repr__(self):
        return f"<ProgressPhoto(id={self.id}, plan_id={self.treatment_plan_id}, day={self.days_since_treatment_start})>"
