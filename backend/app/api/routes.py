"""
API routes for Plant Doctor API.
Handles image upload, analysis, and history endpoints.
"""
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
from datetime import datetime
import logging

from ..database import get_db
from ..models import Analysis, TreatmentPlan as TreatmentPlanModel, TreatmentStep as TreatmentStepModel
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
    TreatmentStepUpdate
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

            # Create treatment plan record
            treatment_plan = TreatmentPlanModel(
                analysis_id=analysis.id,
                disease_name=plan_data["disease_name"],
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
            treatment_plan = db.query(TreatmentPlanModel).filter(
                TreatmentPlanModel.id == treatment_plan_id
            ).first()
            if treatment_plan:
                treatment_plan_response = TreatmentPlan.model_validate(treatment_plan)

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

        # Create treatment plan record
        treatment_plan = TreatmentPlanModel(
            analysis_id=analysis.id,
            disease_name=plan_data["disease_name"],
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
        db.refresh(treatment_plan)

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
