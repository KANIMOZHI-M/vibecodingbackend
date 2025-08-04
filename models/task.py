from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class TaskType(str, Enum):
    NEW_TASK = "New Task"
    IMAGE_ANALYSIS = "Image Analysis"
    PDF_ANALYSIS = "PDF Analysis"
    TEXT_EXTRACTION = "Text Extraction"


class TaskCreate(BaseModel):
    """Model for creating a new task"""
    taskName: str = Field(..., min_length=1, max_length=200, description="Name of the task")
    details: str = Field(..., min_length=1, max_length=10000, description="Task details")
    date: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$', description="Date in YYYY-MM-DD format")
    time: str = Field(..., pattern=r'^\d{2}:\d{2}$', description="Time in HH:MM format")
    taskType: Optional[TaskType] = Field(TaskType.NEW_TASK, description="Type of task")

    class Config:
        json_schema_extra = {
            "example": {
                "taskName": "Migrate legacy database",
                "details": "Migrate from Oracle 11g to PostgreSQL 14 with data validation",
                "date": "2024-12-25",
                "time": "14:30",
                "taskType": "New Task"
            }
        }


class ImageAnalysisCreate(BaseModel):
    """Model for creating an image analysis task"""
    taskName: str = Field(..., min_length=1, max_length=200, description="Name of the analysis task")
    details: str = Field(..., min_length=1, max_length=10000, description="Analysis task details")

    class Config:
        json_schema_extra = {
            "example": {
                "taskName": "Analyze system architecture diagram",
                "details": "Review the uploaded architecture diagram and provide insights"
            }
        }


class PDFAnalysisCreate(BaseModel):
    """Model for creating a PDF analysis task"""
    taskName: str = Field(..., min_length=1, max_length=200, description="Name of the PDF analysis task")
    details: str = Field(..., min_length=1, max_length=10000, description="PDF analysis task details")

    class Config:
        json_schema_extra = {
            "example": {
                "taskName": "Review technical documentation",
                "details": "Analyze the uploaded PDF document for modernization insights"
            }
        }


class TextExtractionCreate(BaseModel):
    """Model for creating a text extraction task"""
    taskName: str = Field(..., min_length=1, max_length=200, description="Name of the text extraction task")
    details: str = Field(..., min_length=1, max_length=10000, description="Text extraction task details")

    class Config:
        json_schema_extra = {
            "example": {
                "taskName": "Extract text from document",
                "details": "Use OCR to extract and analyze text content from the uploaded image"
            }
        }


class TaskResponse(BaseModel):
    """Model for task response"""
    id: str = Field(..., description="Unique task identifier")
    taskName: str = Field(..., description="Name of the task")
    details: str = Field(..., description="Task details")
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    time: str = Field(..., description="Time in HH:MM format")
    createdAt: datetime = Field(..., description="Task creation timestamp")
    imagePath: Optional[str] = Field(None, description="Path to uploaded image file")
    imageDescription: Optional[str] = Field(None, description="AI-generated description of the image")
    pdfPath: Optional[str] = Field(None, description="Path to uploaded PDF file")
    pdfDescription: Optional[str] = Field(None, description="AI-generated description of the PDF content")
    extractedText: Optional[str] = Field(None, description="Text extracted from image using OCR")
    textExtractionMetadata: Optional[str] = Field(None, description="OCR metadata and analysis results")
    textRegions: Optional[str] = Field(None, description="JSON string of text bounding boxes and coordinates")
    taskType: TaskType = Field(TaskType.NEW_TASK, description="Type of task")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "task_12345",
                "taskName": "Migrate legacy database",
                "details": "Migrate from Oracle 11g to PostgreSQL 14 with data validation",
                "date": "2024-12-25",
                "time": "14:30",
                "createdAt": "2024-01-15T10:30:00",
                "imagePath": "images/task_12345_image.jpg",
                "imageDescription": "A diagram showing database migration architecture",
                "pdfPath": "files/pdfs/task_12345_document.pdf",
                "pdfDescription": "Technical documentation containing system specifications",
                "extractedText": "Sample extracted text from OCR processing",
                "textExtractionMetadata": "OCR confidence: 95%, Words: 150, Characters: 800",
                "taskType": "New Task"
            }
        }


class TaskUpdate(BaseModel):
    """Model for updating a task"""
    taskName: Optional[str] = Field(None, min_length=1, max_length=200)
    details: Optional[str] = Field(None, min_length=1, max_length=10000)
    date: Optional[str] = Field(None, pattern=r'^\d{4}-\d{2}-\d{2}$')
    time: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')

    class Config:
        json_schema_extra = {
            "example": {
                "taskName": "Updated task name",
                "details": "Updated task details",
                "date": "2024-12-26",
                "time": "15:45"
            }
        }


class TaskListResponse(BaseModel):
    """Model for task list response"""
    tasks: list[TaskResponse] = Field(..., description="List of tasks")
    total: int = Field(..., description="Total number of tasks")

    class Config:
        json_schema_extra = {
            "example": {
                "tasks": [
                    {
                        "id": "task_12345",
                        "taskName": "Migrate legacy database",
                        "details": "Migrate from Oracle 11g to PostgreSQL 14",
                        "date": "2024-12-25",
                        "time": "14:30",
                        "createdAt": "2024-01-15T10:30:00",
                        "imagePath": "images/task_12345_image.jpg",
                        "imageDescription": "A diagram showing database migration architecture",
                        "pdfPath": "files/pdfs/task_12345_document.pdf",
                        "pdfDescription": "Technical documentation containing system specifications",
                        "extractedText": "Sample extracted text from OCR processing",
                        "textExtractionMetadata": "OCR confidence: 95%, Words: 150, Characters: 800",
                        "taskType": "New Task"
                    }
                ],
                "total": 1
            }
        } 