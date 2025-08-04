from fastapi import APIRouter, HTTPException, status, Query, File, UploadFile, Form
from typing import List, Optional

from models.task import TaskCreate, TaskResponse, TaskUpdate, TaskListResponse, ImageAnalysisCreate, PDFAnalysisCreate, TextExtractionCreate
from services.task_service import TaskService

# Initialize router and service
router = APIRouter(prefix="/api/tasks", tags=["tasks"])
task_service = TaskService()


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):
    """
    Create a new software modernization task
    
    - **taskName**: Name of the modernization task
    - **details**: Detailed description of the task
    - **date**: Task date in YYYY-MM-DD format
    - **time**: Task time in HH:MM format
    - **taskType**: Type of task (New Task, Image Analysis, or PDF Analysis)
    """
    try:
        return task_service.create_task(task)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


@router.post("/upload", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task_with_image(
    taskName: str = Form(..., description="Name of the modernization task"),
    details: str = Form(..., description="Detailed description of the task"),
    date: str = Form(..., description="Task date in YYYY-MM-DD format"),
    time: str = Form(..., description="Task time in HH:MM format"),
    taskType: str = Form("New Task", description="Type of task"),
    image: UploadFile = File(..., description="Image file to upload and analyze")
):
    """
    Create a new software modernization task with image upload and analysis
    
    - **taskName**: Name of the modernization task
    - **details**: Detailed description of the task
    - **date**: Task date in YYYY-MM-DD format
    - **time**: Task time in HH:MM format
    - **taskType**: Type of task (New Task, Image Analysis, or PDF Analysis)
    - **image**: Image file to upload (JPEG, PNG, GIF, WebP)
    
    The uploaded image will be analyzed and a description will be generated automatically.
    """
    try:
        # Validate image file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image type. Please upload a JPEG, PNG, GIF, or WebP image."
            )
        
        # Validate image file size (max 5MB)
        max_size = 5 * 1024 * 1024  # 5MB
        image_data = await image.read()
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 5MB."
            )
        
        # Create TaskCreate object
        task_data = TaskCreate(
            taskName=taskName,
            details=details,
            date=date,
            time=time,
            taskType=taskType
        )
        
        # Create task with image
        return task_service.create_task_with_image(task_data, image_data, image.filename or "image.jpg")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task with image: {str(e)}"
        )


@router.post("/analyze", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_image_analysis_task(
    taskName: str = Form(..., description="Name of the image analysis task"),
    details: str = Form(..., description="Description of what to analyze in the image"),
    image: UploadFile = File(..., description="Image file to analyze")
):
    """
    Create an image analysis task with random scheduling
    
    - **taskName**: Name of the analysis task
    - **details**: Description of what to analyze in the image
    - **image**: Image file to analyze (JPEG, PNG, GIF, WebP)
    
    The task will be automatically scheduled at a random future date/time,
    and the uploaded image will be analyzed with AI-generated description.
    """
    try:
        # Validate image file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image type. Please upload a JPEG, PNG, GIF, or WebP image."
            )
        
        # Validate image file size (max 5MB)
        max_size = 5 * 1024 * 1024  # 5MB
        image_data = await image.read()
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 5MB."
            )
        
        # Create ImageAnalysisCreate object
        analysis_data = ImageAnalysisCreate(
            taskName=taskName,
            details=details
        )
        
        # Create image analysis task with random date/time
        return task_service.create_image_analysis_task(analysis_data, image_data, image.filename or "image.jpg")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create image analysis task: {str(e)}"
        )


@router.post("/analyze-image-only", status_code=status.HTTP_200_OK)
async def analyze_image_only(
    image: UploadFile = File(..., description="Image file to analyze")
):
    """
    Analyze an image and return analysis results without creating a task
    
    - **image**: Image file to analyze (JPEG, PNG, GIF, WebP)
    
    Returns analysis results including suggested task name and description
    for populating form fields.
    """
    try:
        # Validate image file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image type. Please upload a JPEG, PNG, GIF, or WebP image."
            )
        
        # Validate image file size (max 5MB)
        max_size = 5 * 1024 * 1024  # 5MB
        image_data = await image.read()
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 5MB."
            )
        
        # Analyze the image using the image service
        analysis_result = task_service.analyze_image_for_task_creation(image_data, image.filename or "image.jpg")
        
        return {
            "success": True,
            "analysis": analysis_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze image: {str(e)}"
        )


@router.post("/pdf-analyze", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_pdf_analysis_task(
    taskName: str = Form(..., description="Name of the PDF analysis task"),
    details: str = Form(..., description="Description of what to analyze in the PDF"),
    pdf: UploadFile = File(..., description="PDF file to analyze")
):
    """
    Create a PDF analysis task with random scheduling
    
    - **taskName**: Name of the analysis task
    - **details**: Description of what to analyze in the PDF
    - **pdf**: PDF file to analyze
    
    The task will be automatically scheduled at a random future date/time,
    and the uploaded PDF will be analyzed with AI-generated description based on content.
    """
    try:
        # Validate PDF file type
        if pdf.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Please upload a PDF file."
            )
        
        # Validate PDF file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        pdf_data = await pdf.read()
        if len(pdf_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="PDF size must be less than 10MB."
            )
        
        # Create PDFAnalysisCreate object
        analysis_data = PDFAnalysisCreate(
            taskName=taskName,
            details=details
        )
        
        # Create PDF analysis task with random date/time
        return task_service.create_pdf_analysis_task(analysis_data, pdf_data, pdf.filename or "document.pdf")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create PDF analysis task: {str(e)}"
        )


@router.post("/analyze-pdf-only", status_code=status.HTTP_200_OK)
async def analyze_pdf_only(
    pdf: UploadFile = File(..., description="PDF file to analyze")
):
    """
    Analyze a PDF and return analysis results without creating a task
    
    - **pdf**: PDF file to analyze
    
    Returns analysis results including suggested task name and description
    for populating form fields, plus extracted text preview.
    """
    try:
        # Validate PDF file type
        if pdf.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Please upload a PDF file."
            )
        
        # Validate PDF file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        pdf_data = await pdf.read()
        if len(pdf_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="PDF size must be less than 10MB."
            )
        
        # Analyze the PDF using the PDF service
        analysis_result = task_service.analyze_pdf_for_task_creation(pdf_data, pdf.filename or "document.pdf")
        
        return {
            "success": True,
            "analysis": analysis_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze PDF: {str(e)}"
        )


@router.post("/text-extract", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_text_extraction_task(
    taskName: str = Form(..., description="Name of the text extraction task"),
    details: str = Form(..., description="Description of text extraction requirements"),
    image: UploadFile = File(..., description="Image file to extract text from")
):
    """
    Create a text extraction task with OCR processing
    
    - **taskName**: Name of the text extraction task
    - **details**: Description of what text to extract or analyze
    - **image**: Image file containing text to extract (JPEG, PNG, GIF, WebP, BMP, TIFF)
    
    The task will be scheduled for the current date/time,
    and the uploaded image will be processed with OCR to extract text content.
    """
    try:
        # Validate image file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp", "image/bmp", "image/tiff"]
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image type. Please upload a JPEG, PNG, GIF, WebP, BMP, or TIFF image."
            )
        
        # Validate image file size (max 10MB for OCR processing)
        max_size = 10 * 1024 * 1024  # 10MB
        image_data = await image.read()
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 10MB."
            )
        
        # Create TextExtractionCreate object
        extraction_data = TextExtractionCreate(
            taskName=taskName,
            details=details
        )
        
        # Create text extraction task
        return task_service.create_text_extraction_task(extraction_data, image_data, image.filename or "image.png")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create text extraction task: {str(e)}"
        )


@router.post("/analyze-text-only", status_code=status.HTTP_200_OK)
async def analyze_text_only(
    image: UploadFile = File(..., description="Image file to extract text from")
):
    """
    Analyze an image with OCR and return text extraction results without creating a task
    
    - **image**: Image file containing text to extract (JPEG, PNG, GIF, WebP, BMP, TIFF)
    
    Returns OCR results including extracted text, confidence scores, and analysis
    for populating form fields.
    """
    try:
        # Validate image file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp", "image/bmp", "image/tiff"]
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image type. Please upload a JPEG, PNG, GIF, WebP, BMP, or TIFF image."
            )
        
        # Validate image file size (max 10MB for OCR processing)
        max_size = 10 * 1024 * 1024  # 10MB
        image_data = await image.read()
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 10MB."
            )
        
        # Analyze the image text using OCR
        analysis_result = task_service.analyze_text_for_task_creation(image_data, image.filename or "image.png")
        
        return {
            "success": True,
            "analysis": analysis_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze text: {str(e)}"
        )


@router.get("/", response_model=TaskListResponse)
async def get_all_tasks():
    """
    Get all software modernization tasks
    
    Returns a list of all tasks sorted by date and time
    """
    try:
        tasks = task_service.get_all_tasks()
        return TaskListResponse(tasks=tasks, total=len(tasks))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve tasks: {str(e)}"
        )


@router.get("/upcoming", response_model=TaskListResponse)
async def get_upcoming_tasks():
    """
    Get upcoming software modernization tasks
    
    Returns tasks that are scheduled for the future
    """
    try:
        tasks = task_service.get_upcoming_tasks()
        return TaskListResponse(tasks=tasks, total=len(tasks))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve upcoming tasks: {str(e)}"
        )


@router.get("/past", response_model=TaskListResponse)
async def get_past_tasks():
    """
    Get past software modernization tasks
    
    Returns tasks that have passed their scheduled time
    """
    try:
        tasks = task_service.get_past_tasks()
        return TaskListResponse(tasks=tasks, total=len(tasks))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve past tasks: {str(e)}"
        )


@router.get("/count")
async def get_tasks_count():
    """
    Get total number of tasks
    
    Returns the count of all tasks in the system
    """
    try:
        count = task_service.get_tasks_count()
        return {"total_tasks": count}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tasks count: {str(e)}"
        )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """
    Get a specific task by ID
    
    - **task_id**: Unique identifier of the task
    """
    task = task_service.get_task_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, task_update: TaskUpdate):
    """
    Update a specific task
    
    - **task_id**: Unique identifier of the task
    - **task_update**: Fields to update (only provided fields will be updated)
    """
    updated_task = task_service.update_task(task_id, task_update)
    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str):
    """
    Delete a specific task and its associated image file
    
    - **task_id**: Unique identifier of the task
    
    This operation will:
    - Remove the task from the database
    - Delete any associated image file from the data/images folder
    - Return 204 No Content on success
    - Return 404 Not Found if the task doesn't exist
    """
    deleted = task_service.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )


@router.post("/cleanup-images", status_code=status.HTTP_200_OK)
async def cleanup_orphaned_images():
    """
    Clean up orphaned image files
    
    This maintenance endpoint will:
    - Scan the data/images folder for image files
    - Check which images are not referenced by any task
    - Delete orphaned image files
    - Return a summary of the cleanup operation
    """
    try:
        result = task_service.cleanup_orphaned_images()
        return {
            "success": True,
            "message": f"Cleanup completed. Found {result['orphaned_count']} orphaned images.",
            "details": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cleanup images: {str(e)}"
        ) 