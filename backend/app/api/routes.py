"""
API routes for Plant Doctor API.
Handles image upload, analysis, and history endpoints.
"""
from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload
from typing import List
import os
import uuid
from datetime import datetime
import logging

from ..database import get_db
from ..models import Analysis, TreatmentPlan as TreatmentPlanModel, TreatmentStep as TreatmentStepModel, ProgressPhoto as ProgressPhotoModel
from ..schemas import (
    AnalysisResult,
    AnalysisSummary,
    UploadResponse,
    ErrorResponse,
    PlantDetails,
    PlantTaxonomy,
    SimilarImage,
    DiseaseDetails,
    TreatmentPlan,
    TreatmentPlanCreate,
    TreatmentStepUpdate,
    ProgressPhoto,
    RecoveryTimeline,
    HealthComparisonMetrics
)
from ..config import settings
from ..ml.preprocessor import is_valid_image_format, validate_image_size
from ..services.plant_id_service import get_plant_id_service
from ..services.plant_analyzer import get_analyzer
from ..services.soil_advisor import get_soil_advisor
from ..services.fertilizer import get_fertilizer_engine
from ..services.care_tasks import get_care_task_generator
from ..services.treatment_planner import get_treatment_planner

logger = logging.getLogger(__name__)

router = APIRouter()


# ========== Helper Functions ==========

def create_treatment_plan_with_steps(
    db: Session,
    analysis_id: int,
    plan_data: dict
) -> TreatmentPlanModel:
    """
    Helper function to create a treatment plan with steps.
    Eliminates code duplication between /analyze and /treatment-plan endpoints.

    Args:
        db: Database session
        analysis_id: ID of the analysis to link to
        plan_data: Treatment plan data from treatment planner

    Returns:
        Created TreatmentPlanModel instance with steps
    """
    # Create treatment plan record
    treatment_plan = TreatmentPlanModel(
        analysis_id=analysis_id,
        disease_name=plan_data["disease_name"],
        disease_category=plan_data["disease_category"],
        severity=plan_data["severity"],
        treatment_duration_days=plan_data["treatment_duration_days"],
        expected_recovery_time=plan_data["expected_recovery_time"],
        can_be_saved=plan_data["can_be_saved"],
        prognosis_notes=plan_data["prognosis_notes"],
        next_action_description=plan_data["next_action_description"],
        status="active",
        progress_percentage=0.0
    )

    db.add(treatment_plan)
    db.commit()
    db.refresh(treatment_plan)

    # Create treatment steps
    for step_data in plan_data["steps"]:
        treatment_step = TreatmentStepModel(
            treatment_plan_id=treatment_plan.id,
            step_number=step_data["step_number"],
            title=step_data["title"],
            description=step_data["description"],
            timing_description=step_data.get("timing_description"),
            specific_method=step_data.get("specific_method"),
            checklist_items=step_data.get("checklist_items", []),
            products_needed=step_data.get("products_needed", []),
            warnings=step_data.get("warnings", []),
            is_completed=False
        )
        db.add(treatment_step)

    db.commit()

    return treatment_plan


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_plant(
    file: UploadFile = File(..., description="Plant image to analyze"),
    db: Session = Depends(get_db)
):
    """
    Analyze a plant image and return comprehensive results.

    This endpoint:
    1. Accepts an image upload (JPG, PNG, WebP)
    2. Runs ML model to identify plant species and health
    3. Generates soil, fertilizer, and care recommendations
    4. Saves results to database
    5. Returns complete analysis

    Args:
        file: Uploaded image file
        db: Database session

    Returns:
        AnalysisResult with complete plant analysis

    Raises:
        HTTPException: If image is invalid or processing fails
    """
    try:
        # Validate file format
        if not is_valid_image_format(file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file format. Allowed: {', '.join(settings.allowed_extensions)}"
            )

        # Read file content
        file_content = await file.read()

        # Validate file size
        if not validate_image_size(file_content):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size: {settings.max_file_size / 1024 / 1024:.1f}MB"
            )

        # Generate unique filename
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.upload_dir, unique_filename)

        # Save uploaded file
        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"File saved: {file_path}")

        # Run Plant.id API identification
        logger.info("Identifying plant with Plant.id API...")
        plant_id_service = get_plant_id_service()
        identification = plant_id_service.identify_plant(file_content)

        # Extract results from Plant.id
        species = identification["species"]
        common_name = identification["common_name"]
        confidence = identification["confidence"]
        is_healthy = identification["is_healthy"]
        disease_name = identification["disease_name"]

        # Get plant analyzer
        analyzer = get_analyzer()

        # Get plant information from our database
        plant_info = analyzer.get_plant_info(species)

        # Determine health status
        if is_healthy:
            health_status = "healthy"
        elif confidence > 0.8:
            health_status = "severe_disease"
        else:
            health_status = "mild_disease"

        # Get soil recommendations
        soil_advisor = get_soil_advisor()
        soil_rec = soil_advisor.get_soil_recommendation(
            plant_info,
            species,
            health_status
        )

        # Get fertilizer recommendations
        fertilizer_engine = get_fertilizer_engine()
        fertilizer_rec = fertilizer_engine.get_fertilizer_recommendation(
            plant_info,
            species,
            health_status,
            plant_info.get("type") if plant_info else None
        )

        # Generate care tasks
        care_generator = get_care_task_generator()
        care_tasks = care_generator.generate_care_tasks(
            plant_info,
            species,
            health_status,
            plant_info.get("type") if plant_info else None
        )

        # Get image dimensions
        from PIL import Image
        with Image.open(file_path) as img:
            img_width, img_height = img.size

        # Create database record
        analysis = Analysis(
            image_path=file_path,
            plant_species=species,
            common_name=common_name,
            confidence_score=float(confidence),
            health_status=health_status,
            disease_name=disease_name if not is_healthy else None,
            soil_recommendation=soil_rec.model_dump(),
            fertilizer_recommendation=fertilizer_rec.model_dump(),
            care_tasks=care_tasks.model_dump(),
            image_size=len(file_content),
            image_width=img_width,
            image_height=img_height
        )

        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        logger.info(f"Analysis saved to database: ID {analysis.id}")

        # Automatically create treatment plan for diseased plants
        treatment_plan_id = None
        if not is_healthy and disease_name:
            logger.info(f"Creating treatment plan for disease: {disease_name}")
            treatment_planner = get_treatment_planner()
            plan_data = treatment_planner.generate_treatment_plan(
                disease_name=disease_name,
                confidence=confidence,
                plant_species=species
            )

            # Create treatment plan with steps using helper function
            treatment_plan = create_treatment_plan_with_steps(db, analysis.id, plan_data)
            treatment_plan_id = treatment_plan.id
            logger.info(f"Treatment plan created: ID {treatment_plan_id}")

        # Build enhanced Plant.id details
        plant_details = PlantDetails(
            common_names=identification.get("common_names", []),
            taxonomy=PlantTaxonomy(**identification.get("taxonomy", {})) if identification.get("taxonomy") else None,
            rank=identification.get("rank", ""),
            synonyms=identification.get("synonyms", []),
            gbif_id=identification.get("gbif_id"),
            inaturalist_id=identification.get("inaturalist_id"),
            url=identification.get("url", ""),
            wiki_url=identification.get("wiki_url", ""),
            description=identification.get("description", ""),
            description_citation=identification.get("description_citation", ""),
            image_url=identification.get("image_url", ""),
            image_citation=identification.get("image_citation", ""),
            similar_images=[
                SimilarImage(**img) for img in identification.get("similar_images", [])
            ],
            edible_parts=identification.get("edible_parts", []),
            watering=identification.get("watering", {})
        )

        # Build disease details if unhealthy
        disease_details = None
        if not is_healthy:
            disease_details = DiseaseDetails(
                disease_common_names=identification.get("disease_common_names", []),
                disease_description=identification.get("disease_description"),
                treatment=identification.get("treatment")
            )

        # Get treatment plan if created
        treatment_plan_response = None
        if treatment_plan_id:
            # Query fresh from database with eager loading of steps
            treatment_plan_for_response = db.query(TreatmentPlanModel).options(
                joinedload(TreatmentPlanModel.steps)
            ).filter(TreatmentPlanModel.id == treatment_plan_id).first()

            if treatment_plan_for_response:
                treatment_plan_response = TreatmentPlan.model_validate(treatment_plan_for_response)

        # Build complete response with ALL details
        result = AnalysisResult(
            id=analysis.id,
            timestamp=analysis.timestamp,
            plant_species=species,
            common_name=common_name,
            confidence_score=float(confidence),
            health_status=health_status,
            disease_name=disease_name if not is_healthy else None,
            plant_details=plant_details,
            disease_details=disease_details,
            soil_recommendation=soil_rec,
            fertilizer_recommendation=fertilizer_rec,
            care_tasks=care_tasks,
            treatment_plan=treatment_plan_response,
            image_path=file_path,
            image_width=img_width,
            image_height=img_height
        )

        logger.info(f"Analysis complete: {species} ({confidence:.2f})")
        if plant_details.taxonomy:
            logger.info(f"Family: {plant_details.taxonomy.family}")

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.get("/history", response_model=List[AnalysisSummary])
async def get_analysis_history(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get history of past plant analyses.

    Args:
        limit: Maximum number of results to return (default: 50)
        offset: Number of results to skip (default: 0)
        db: Database session

    Returns:
        List of AnalysisSummary objects
    """
    try:
        analyses = db.query(Analysis)\
            .order_by(Analysis.timestamp.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()

        return [
            AnalysisSummary(
                id=a.id,
                timestamp=a.timestamp,
                plant_species=a.plant_species,
                common_name=a.common_name,
                health_status=a.health_status,
                confidence_score=a.confidence_score
            )
            for a in analyses
        ]

    except Exception as e:
        logger.error(f"Failed to fetch history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch history: {str(e)}"
        )


@router.get("/analysis/{analysis_id}", response_model=AnalysisResult)
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific analysis by ID.

    Args:
        analysis_id: Analysis ID
        db: Database session

    Returns:
        AnalysisResult object

    Raises:
        HTTPException: If analysis not found
    """
    try:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {analysis_id} not found"
            )

        # Reconstruct schemas from JSON
        from ..schemas import SoilRecommendation, FertilizerRecommendation, CareTaskList

        soil_rec = SoilRecommendation(**analysis.soil_recommendation) if analysis.soil_recommendation else None
        fertilizer_rec = FertilizerRecommendation(**analysis.fertilizer_recommendation) if analysis.fertilizer_recommendation else None
        care_tasks = CareTaskList(**analysis.care_tasks) if analysis.care_tasks else None

        result = AnalysisResult(
            id=analysis.id,
            timestamp=analysis.timestamp,
            plant_species=analysis.plant_species,
            common_name=analysis.common_name,
            confidence_score=analysis.confidence_score,
            health_status=analysis.health_status,
            disease_name=analysis.disease_name,
            soil_recommendation=soil_rec,
            fertilizer_recommendation=fertilizer_rec,
            care_tasks=care_tasks,
            image_path=analysis.image_path,
            image_width=analysis.image_width,
            image_height=analysis.image_height
        )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch analysis: {str(e)}"
        )


@router.delete("/analysis/{analysis_id}")
async def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete an analysis by ID.

    Args:
        analysis_id: Analysis ID
        db: Database session

    Returns:
        Success message

    Raises:
        HTTPException: If analysis not found
    """
    try:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {analysis_id} not found"
            )

        # Delete image file if it exists
        if os.path.exists(analysis.image_path):
            os.remove(analysis.image_path)
            logger.info(f"Deleted image file: {analysis.image_path}")

        # Delete database record
        db.delete(analysis)
        db.commit()

        logger.info(f"Deleted analysis: {analysis_id}")

        return {"message": f"Analysis {analysis_id} deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete analysis: {str(e)}"
        )


@router.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """
    Get statistics about analyses.

    Args:
        db: Database session

    Returns:
        Statistics dictionary
    """
    try:
        total_analyses = db.query(Analysis).count()
        healthy_plants = db.query(Analysis).filter(Analysis.health_status == "healthy").count()
        diseased_plants = total_analyses - healthy_plants

        # Get most common species
        from sqlalchemy import func as sql_func
        common_species = db.query(
            Analysis.plant_species,
            sql_func.count(Analysis.id).label('count')
        ).group_by(Analysis.plant_species)\
         .order_by(sql_func.count(Analysis.id).desc())\
         .limit(5)\
         .all()

        return {
            "total_analyses": total_analyses,
            "healthy_plants": healthy_plants,
            "diseased_plants": diseased_plants,
            "health_percentage": (healthy_plants / total_analyses * 100) if total_analyses > 0 else 0,
            "most_common_species": [
                {"species": species, "count": count}
                for species, count in common_species
            ]
        }

    except Exception as e:
        logger.error(f"Failed to fetch statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch statistics: {str(e)}"
        )


# ========== Treatment Plan Endpoints ==========

@router.post("/treatment-plan", response_model=TreatmentPlan)
async def create_treatment_plan(
    request: TreatmentPlanCreate,
    db: Session = Depends(get_db)
):
    """
    Create a treatment plan for an existing analysis.

    This is typically called automatically when a diseased plant is analyzed,
    but can be manually triggered if needed.

    Args:
        request: TreatmentPlanCreate with analysis_id
        db: Database session

    Returns:
        Created TreatmentPlan

    Raises:
        HTTPException: If analysis not found or already has a plan
    """
    try:
        # Get the analysis
        analysis = db.query(Analysis).filter(Analysis.id == request.analysis_id).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {request.analysis_id} not found"
            )

        # Check if analysis is for a diseased plant
        if analysis.health_status == "healthy":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot create treatment plan for a healthy plant"
            )

        # Check if treatment plan already exists
        existing_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.analysis_id == request.analysis_id
        ).first()

        if existing_plan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Treatment plan already exists for analysis {request.analysis_id}"
            )

        # Generate treatment plan
        treatment_planner = get_treatment_planner()
        plan_data = treatment_planner.generate_treatment_plan(
            disease_name=analysis.disease_name,
            confidence=analysis.confidence_score,
            plant_species=analysis.plant_species
        )

        # Create treatment plan with steps using helper function
        treatment_plan = create_treatment_plan_with_steps(db, analysis.id, plan_data)

        logger.info(f"Treatment plan created: ID {treatment_plan.id}")

        # Return complete plan with steps
        return TreatmentPlan.model_validate(treatment_plan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create treatment plan: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create treatment plan: {str(e)}"
        )


@router.get("/analysis/{analysis_id}/treatment-plan", response_model=TreatmentPlan)
async def get_treatment_plan_for_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Get the treatment plan for a specific analysis.

    Args:
        analysis_id: Analysis ID
        db: Database session

    Returns:
        TreatmentPlan with all steps

    Raises:
        HTTPException: If analysis or treatment plan not found
    """
    try:
        # Check if analysis exists
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {analysis_id} not found"
            )

        # Get treatment plan
        treatment_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.analysis_id == analysis_id
        ).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No treatment plan found for analysis {analysis_id}"
            )

        return TreatmentPlan.model_validate(treatment_plan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch treatment plan: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch treatment plan: {str(e)}"
        )


@router.get("/treatment-plan/{plan_id}", response_model=TreatmentPlan)
async def get_treatment_plan(
    plan_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific treatment plan by ID.

    Args:
        plan_id: Treatment plan ID
        db: Database session

    Returns:
        TreatmentPlan with all steps

    Raises:
        HTTPException: If treatment plan not found
    """
    try:
        treatment_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.id == plan_id
        ).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Treatment plan {plan_id} not found"
            )

        return TreatmentPlan.model_validate(treatment_plan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch treatment plan: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch treatment plan: {str(e)}"
        )


@router.put("/treatment-plan/{plan_id}/step/{step_number}", response_model=TreatmentPlan)
async def update_treatment_step(
    plan_id: int,
    step_number: int,
    update: TreatmentStepUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a treatment step's completion status.

    This endpoint allows users to mark steps as complete and track progress.

    Args:
        plan_id: Treatment plan ID
        step_number: Step number to update
        update: TreatmentStepUpdate with completion status
        db: Database session

    Returns:
        Updated TreatmentPlan with all steps

    Raises:
        HTTPException: If plan or step not found
    """
    try:
        # Get treatment plan
        treatment_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.id == plan_id
        ).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Treatment plan {plan_id} not found"
            )

        # Get treatment step
        treatment_step = db.query(TreatmentStepModel).filter(
            TreatmentStepModel.treatment_plan_id == plan_id,
            TreatmentStepModel.step_number == step_number
        ).first()

        if not treatment_step:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Step {step_number} not found in treatment plan {plan_id}"
            )

        # Update step
        treatment_step.is_completed = update.is_completed
        if update.is_completed:
            treatment_step.completed_at = datetime.now()
        else:
            treatment_step.completed_at = None

        if update.completion_notes:
            treatment_step.completion_notes = update.completion_notes

        # Update overall progress
        total_steps = db.query(TreatmentStepModel).filter(
            TreatmentStepModel.treatment_plan_id == plan_id
        ).count()

        completed_steps = db.query(TreatmentStepModel).filter(
            TreatmentStepModel.treatment_plan_id == plan_id,
            TreatmentStepModel.is_completed == True
        ).count()

        treatment_plan.progress_percentage = (completed_steps / total_steps * 100) if total_steps > 0 else 0

        # If all steps completed, mark plan as completed
        if completed_steps == total_steps:
            treatment_plan.status = "completed"

        db.commit()
        db.refresh(treatment_plan)

        logger.info(f"Updated step {step_number} of treatment plan {plan_id}. Progress: {treatment_plan.progress_percentage:.1f}%")

        return TreatmentPlan.model_validate(treatment_plan)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update treatment step: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update treatment step: {str(e)}"
        )


# ========== Recovery Timeline Endpoints ==========

@router.post("/treatment-plan/{plan_id}/progress-photo", response_model=ProgressPhoto)
async def upload_progress_photo(
    plan_id: int,
    file: UploadFile = File(..., description="Progress photo to upload"),
    user_notes: str = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload a progress photo for tracking recovery over time.

    Args:
        plan_id: Treatment plan ID
        file: Image file to upload
        user_notes: Optional notes from user
        db: Database session

    Returns:
        Created ProgressPhoto record
    """
    try:
        # Validate treatment plan exists
        treatment_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.id == plan_id
        ).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Treatment plan {plan_id} not found"
            )

        # Validate file format
        if not is_valid_image_format(file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file format. Allowed: {', '.join(settings.allowed_extensions)}"
            )

        # Read and validate file size
        file_content = await file.read()
        if not validate_image_size(file_content):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size: {settings.max_file_size / 1024 / 1024:.1f}MB"
            )

        # Generate unique filename with progress prefix
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"progress_{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.upload_dir, unique_filename)

        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"Progress photo saved: {file_path}")

        # Get image dimensions
        from PIL import Image
        with Image.open(file_path) as img:
            img_width, img_height = img.size

        # Calculate days since treatment started (strip timezone for SQLite compatibility)
        now = datetime.utcnow()
        treatment_start = treatment_plan.created_at.replace(tzinfo=None) if treatment_plan.created_at and treatment_plan.created_at.tzinfo else treatment_plan.created_at
        days_elapsed = (now - treatment_start).days if treatment_start else 0

        # Optional: Run AI health assessment
        ai_assessment = None
        ai_confidence = None
        try:
            plant_id_service = get_plant_id_service()
            health_check = plant_id_service.identify_plant(file_content)
            # Check if plant is healthy
            is_healthy_check = health_check.get("is_healthy", False)
            ai_assessment = "healthy" if is_healthy_check else "diseased"
            # Get confidence from first health assessment
            health_suggestions = health_check.get("health_assessment", {}).get("diseases", [])
            if health_suggestions:
                ai_confidence = health_suggestions[0].get("probability", 0.0)
        except Exception as e:
            logger.warning(f"AI health assessment failed: {e}")

        # Create progress photo record
        progress_photo = ProgressPhotoModel(
            treatment_plan_id=plan_id,
            image_path=file_path,
            days_since_treatment_start=days_elapsed,
            user_notes=user_notes,
            image_size=len(file_content),
            image_width=img_width,
            image_height=img_height,
            ai_health_assessment=ai_assessment,
            ai_confidence=ai_confidence
        )

        db.add(progress_photo)
        db.commit()
        db.refresh(progress_photo)

        logger.info(f"Progress photo created: ID {progress_photo.id} for plan {plan_id}")

        return ProgressPhoto.model_validate(progress_photo)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload progress photo: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload progress photo: {str(e)}"
        )


@router.get("/treatment-plan/{plan_id}/timeline", response_model=RecoveryTimeline)
async def get_recovery_timeline(
    plan_id: int,
    db: Session = Depends(get_db)
):
    """
    Get complete recovery timeline with all progress photos.

    Args:
        plan_id: Treatment plan ID
        db: Database session

    Returns:
        RecoveryTimeline with initial and progress photos
    """
    try:
        # Get treatment plan with progress photos
        treatment_plan = db.query(TreatmentPlanModel).options(
            joinedload(TreatmentPlanModel.progress_photos)
        ).filter(TreatmentPlanModel.id == plan_id).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Treatment plan {plan_id} not found"
            )

        # Get original analysis photo
        analysis = db.query(Analysis).filter(
            Analysis.id == treatment_plan.analysis_id
        ).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {treatment_plan.analysis_id} not found"
            )

        # Calculate total days elapsed (strip timezone for SQLite compatibility)
        now = datetime.utcnow()
        created = treatment_plan.created_at.replace(tzinfo=None) if treatment_plan.created_at and treatment_plan.created_at.tzinfo else treatment_plan.created_at
        total_days = (now - created).days if created else 0

        # Calculate overall improvement based on AI assessments
        overall_improvement = None
        if treatment_plan.progress_photos:
            healthy_photos = [
                p for p in treatment_plan.progress_photos
                if p.ai_health_assessment == "healthy"
            ]
            if len(treatment_plan.progress_photos) > 0:
                overall_improvement = (len(healthy_photos) / len(treatment_plan.progress_photos)) * 100

        timeline = RecoveryTimeline(
            treatment_plan_id=plan_id,
            treatment_start_date=treatment_plan.created_at,
            total_days_elapsed=total_days,
            initial_photo_path=analysis.image_path,
            progress_photos=[ProgressPhoto.model_validate(p) for p in treatment_plan.progress_photos],
            overall_improvement=overall_improvement
        )

        return timeline

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch timeline: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch recovery timeline: {str(e)}"
        )


@router.get("/treatment-plan/{plan_id}/compare/{photo_id}", response_model=HealthComparisonMetrics)
async def compare_progress(
    plan_id: int,
    photo_id: int,
    db: Session = Depends(get_db)
):
    """
    Compare initial photo with a specific progress photo.

    Args:
        plan_id: Treatment plan ID
        photo_id: Progress photo ID to compare
        db: Database session

    Returns:
        HealthComparisonMetrics with comparison data
    """
    try:
        # Get treatment plan
        treatment_plan = db.query(TreatmentPlanModel).filter(
            TreatmentPlanModel.id == plan_id
        ).first()

        if not treatment_plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Treatment plan {plan_id} not found"
            )

        # Get analysis for initial health status
        analysis = db.query(Analysis).filter(
            Analysis.id == treatment_plan.analysis_id
        ).first()

        # Get progress photo
        progress_photo = db.query(ProgressPhotoModel).filter(
            ProgressPhotoModel.id == photo_id,
            ProgressPhotoModel.treatment_plan_id == plan_id
        ).first()

        if not progress_photo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Progress photo {photo_id} not found"
            )

        # Calculate improvement
        initial_status = analysis.health_status if analysis else "diseased"
        current_status = progress_photo.ai_health_assessment or "unknown"

        # Simple improvement calculation
        improvement = 0.0
        if current_status == "healthy" and initial_status != "healthy":
            improvement = 100.0
        elif current_status == "healthy":
            improvement = 100.0
        elif current_status == initial_status:
            improvement = 50.0
        elif current_status == "unknown":
            improvement = 50.0

        # Get visible improvements from notes
        visible_improvements = []
        if progress_photo.user_notes:
            visible_improvements.append(progress_photo.user_notes)
        if progress_photo.visible_changes:
            for change in progress_photo.visible_changes:
                if isinstance(change, dict) and change.get("description"):
                    visible_improvements.append(change["description"])

        days_elapsed = progress_photo.days_since_treatment_start or 0

        metrics = HealthComparisonMetrics(
            initial_health_status=initial_status,
            current_health_status=current_status,
            improvement_percentage=improvement,
            days_elapsed=days_elapsed,
            visible_improvements=visible_improvements
        )

        return metrics

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to compare progress: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compare progress: {str(e)}"
        )


@router.delete("/treatment-plan/{plan_id}/progress-photo/{photo_id}")
async def delete_progress_photo(
    plan_id: int,
    photo_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a progress photo.

    Args:
        plan_id: Treatment plan ID
        photo_id: Progress photo ID
        db: Database session

    Returns:
        Success message
    """
    try:
        # Get progress photo
        progress_photo = db.query(ProgressPhotoModel).filter(
            ProgressPhotoModel.id == photo_id,
            ProgressPhotoModel.treatment_plan_id == plan_id
        ).first()

        if not progress_photo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Progress photo {photo_id} not found"
            )

        # Delete image file
        if os.path.exists(progress_photo.image_path):
            os.remove(progress_photo.image_path)
            logger.info(f"Deleted image file: {progress_photo.image_path}")

        # Delete database record
        db.delete(progress_photo)
        db.commit()

        logger.info(f"Deleted progress photo: {photo_id}")

        return {"message": f"Progress photo {photo_id} deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete progress photo: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete progress photo: {str(e)}"
        )
