import json
import os
import uuid
import random
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from pathlib import Path

from models.task import TaskCreate, TaskResponse, TaskUpdate, TaskType, ImageAnalysisCreate, PDFAnalysisCreate, TextExtractionCreate
from services.image_service import ImageService
from services.pdf_service import PDFService
from services.text_extraction_service import TextExtractionService


class TaskService:
    """Service class for managing tasks with JSON file storage"""
    
    def __init__(self, data_file: str = "data/tasks.json"):
        self.data_file = Path(data_file)
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.image_service = ImageService()
        self.pdf_service = PDFService()
        self.text_extraction_service = TextExtractionService()
        self._ensure_data_file_exists()
    
    def _ensure_data_file_exists(self) -> None:
        """Ensure the JSON data file exists with proper structure"""
        if not self.data_file.exists():
            initial_data = {
                "tasks": [],
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat(),
                    "version": "1.0"
                }
            }
            self._write_data(initial_data)
    
    def _read_data(self) -> Dict[str, Any]:
        """Read data from JSON file"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error reading data file: {e}")
            return {"tasks": [], "metadata": {}}
    
    def _write_data(self, data: Dict[str, Any]) -> None:
        """Write data to JSON file"""
        try:
            # Update metadata
            if "metadata" not in data:
                data["metadata"] = {}
            data["metadata"]["last_updated"] = datetime.now().isoformat()
            
            with open(self.data_file, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"Error writing data file: {e}")
            raise
    
    def _generate_random_future_datetime(self) -> tuple[str, str]:
        """Generate random date and time in the future (1-30 days from now)"""
        now = datetime.now()
        random_days = random.randint(1, 30)
        random_hours = random.randint(0, 23)
        random_minutes = random.randint(0, 59)
        
        future_date = now + timedelta(days=random_days)
        future_date = future_date.replace(hour=random_hours, minute=random_minutes, second=0, microsecond=0)
        
        return future_date.strftime("%Y-%m-%d"), future_date.strftime("%H:%M")
    
    def create_task(self, task_data: TaskCreate) -> TaskResponse:
        """Create a new task"""
        data = self._read_data()
        
        # Generate unique ID
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        # Create task object
        new_task = {
            "id": task_id,
            "taskName": task_data.taskName,
            "details": task_data.details,
            "date": task_data.date,
            "time": task_data.time,
            "createdAt": datetime.now().isoformat(),
            "imagePath": None,
            "imageDescription": None,
            "pdfPath": None,
            "pdfDescription": None,
            "extractedText": None,
            "textExtractionMetadata": None,
            "textRegions": None,
            "taskType": task_data.taskType or TaskType.NEW_TASK
        }
        
        # Add to tasks list
        data["tasks"].append(new_task)
        
        # Sort tasks by date and time (ascending)
        data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
        
        # Save to file
        self._write_data(data)
        
        return TaskResponse(**new_task)
    
    def create_task_with_image(self, task_data: TaskCreate, image_data: bytes, filename: str) -> TaskResponse:
        """Create a new task with an uploaded image"""
        data = self._read_data()
        
        # Generate unique ID
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        try:
            # Save the image
            image_path = self.image_service.save_image(image_data, filename)
            
            # Analyze the image
            image_description = self.image_service.analyze_image(image_path)
            
            # Create task object with image information
            new_task = {
                "id": task_id,
                "taskName": task_data.taskName,
                "details": task_data.details,
                "date": task_data.date,
                "time": task_data.time,
                "createdAt": datetime.now().isoformat(),
                "imagePath": image_path,
                "imageDescription": image_description,
                "pdfPath": None,
                "pdfDescription": None,
                "extractedText": None,
                "textExtractionMetadata": None,
                "textRegions": None,
                "taskType": task_data.taskType or TaskType.NEW_TASK
            }
            
            # Add to tasks list
            data["tasks"].append(new_task)
            
            # Sort tasks by date and time (ascending)
            data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
            
            # Save to file
            self._write_data(data)
            
            return TaskResponse(**new_task)
            
        except Exception as e:
            # If image processing fails, create task without image
            print(f"Image processing failed: {e}")
            return self.create_task(task_data)
    
    def create_image_analysis_task(self, analysis_data: ImageAnalysisCreate, image_data: bytes, filename: str) -> TaskResponse:
        """Create a new image analysis task with random future date/time"""
        data = self._read_data()
        
        # Generate unique ID
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        # Generate random future date and time
        random_date, random_time = self._generate_random_future_datetime()
        
        try:
            # Save the image
            image_path = self.image_service.save_image(image_data, filename)
            
            # Analyze the image
            image_description = self.image_service.analyze_image(image_path)
            
            # Create image analysis task object
            new_task = {
                "id": task_id,
                "taskName": analysis_data.taskName,
                "details": analysis_data.details,
                "date": random_date,
                "time": random_time,
                "createdAt": datetime.now().isoformat(),
                "imagePath": image_path,
                "imageDescription": image_description,
                "pdfPath": None,
                "pdfDescription": None,
                "extractedText": None,
                "textExtractionMetadata": None,
                "textRegions": None,
                "taskType": TaskType.IMAGE_ANALYSIS
            }
            
            # Add to tasks list
            data["tasks"].append(new_task)
            
            # Sort tasks by date and time (ascending)
            data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
            
            # Save to file
            self._write_data(data)
            
            return TaskResponse(**new_task)
            
        except Exception as e:
            print(f"Image analysis failed: {e}")
            raise Exception(f"Failed to create image analysis task: {str(e)}")
    
    def create_pdf_analysis_task(self, analysis_data: PDFAnalysisCreate, pdf_data: bytes, filename: str) -> TaskResponse:
        """Create a new PDF analysis task with current date/time"""
        data = self._read_data()
        
        # Generate unique ID
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        # Use current date and time for task addition
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%Y-%m-%d")
        current_time = current_datetime.strftime("%H:%M")
        
        try:
            # Save the PDF
            pdf_path = self.pdf_service.save_pdf(pdf_data, filename)
            
            # Extract text content for JSON analysis
            text_content = self.pdf_service.extract_text_from_pdf(pdf_path)
            
            # Generate JSON content description for task details
            json_content_description = self.pdf_service.extract_main_contents_as_json(text_content)
            
            # Analyze the PDF content for pdfDescription
            pdf_description = self.pdf_service.analyze_pdf_content(pdf_path)
            
            # Create PDF analysis task object
            new_task = {
                "id": task_id,
                "taskName": analysis_data.taskName,
                "details": json_content_description,  # Use JSON content instead of user-provided details
                "date": current_date,
                "time": current_time,
                "createdAt": datetime.now().isoformat(),
                "imagePath": None,
                "imageDescription": None,
                "pdfPath": pdf_path,
                "pdfDescription": pdf_description,
                "extractedText": None,
                "textExtractionMetadata": None,
                "textRegions": None,
                "taskType": TaskType.PDF_ANALYSIS
            }
            
            # Add to tasks list
            data["tasks"].append(new_task)
            
            # Sort tasks by date and time (ascending)
            data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
            
            # Save to file
            self._write_data(data)
            
            return TaskResponse(**new_task)
            
        except Exception as e:
            print(f"PDF analysis failed: {e}")
            raise Exception(f"Failed to create PDF analysis task: {str(e)}")
    
    def analyze_pdf_for_task_creation(self, pdf_data: bytes, filename: str) -> dict:
        """
        Analyze PDF and return structured suggestions for task creation
        
        Args:
            pdf_data: Raw PDF bytes
            filename: Original filename
            
        Returns:
            dict: Analysis results with suggested task name and description
        """
        try:
            # Save PDF temporarily for analysis
            pdf_path = self.pdf_service.save_pdf(pdf_data, filename)
            
            # Extract text content
            text_content = self.pdf_service.extract_text_from_pdf(pdf_path)
            
            # Extract document header/title as task name
            suggested_name = self.pdf_service.extract_document_header(text_content)
            
            # Get file information
            full_path = Path("data") / pdf_path
            file_size = full_path.stat().st_size
            word_count = len(text_content.split()) if text_content else 0
            
            # Generate detailed description from PDF main contents as JSON
            suggested_description = self.pdf_service.extract_main_contents_as_json(text_content)
            
            # Get the full analysis description
            full_analysis = self.pdf_service.analyze_pdf_content(pdf_path)
            
            # Prepare the return data before deleting the temporary PDF
            analysis_result = {
                "suggested_task_name": suggested_name,
                "suggested_description": suggested_description,
                "full_analysis": full_analysis,
                "extracted_text_preview": text_content[:500] + "..." if len(text_content) > 500 else text_content,
                "file_info": {
                    "filename": filename,
                    "size": self.pdf_service._format_file_size(file_size),
                    "word_count": word_count,
                    "path": pdf_path
                }
            }
            
            # Delete the temporary PDF after analysis is complete
            try:
                pdf_deleted = self.pdf_service.delete_pdf(pdf_path)
                if pdf_deleted:
                    print(f"Temporary PDF deleted after analysis: {pdf_path}")
                else:
                    print(f"Warning: Could not delete temporary PDF: {pdf_path}")
            except Exception as e:
                print(f"Error deleting temporary PDF {pdf_path}: {str(e)}")
                # Continue even if deletion fails
            
            return analysis_result
            
        except Exception as e:
            raise Exception(f"Failed to analyze PDF for task creation: {str(e)}")
    
    def get_all_tasks(self) -> List[TaskResponse]:
        """Get all tasks"""
        data = self._read_data()
        return [TaskResponse(**task) for task in data.get("tasks", [])]
    
    def get_task_by_id(self, task_id: str) -> Optional[TaskResponse]:
        """Get a specific task by ID"""
        data = self._read_data()
        for task in data.get("tasks", []):
            if task["id"] == task_id:
                return TaskResponse(**task)
        return None
    
    def update_task(self, task_id: str, task_update: TaskUpdate) -> Optional[TaskResponse]:
        """Update a task"""
        data = self._read_data()
        
        for i, task in enumerate(data.get("tasks", [])):
            if task["id"] == task_id:
                # Update fields that were provided
                update_data = task_update.model_dump(exclude_none=True)
                for key, value in update_data.items():
                    task[key] = value
                
                # Re-sort tasks after update
                data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
                
                # Save to file
                self._write_data(data)
                
                return TaskResponse(**task)
        
        return None
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task and its associated image if it exists"""
        data = self._read_data()
        
        # Find the task to be deleted to check for associated image
        task_to_delete = None
        for task in data.get("tasks", []):
            if task["id"] == task_id:
                task_to_delete = task
                break
        
        if not task_to_delete:
            return False  # Task not found
        
        # Delete associated image if it exists (for regular tasks and text extraction)
        if task_to_delete.get("imagePath"):
            try:
                # Use appropriate service based on task type
                if task_to_delete.get("taskType") == TaskType.TEXT_EXTRACTION:
                    image_deleted = self.text_extraction_service.delete_image(task_to_delete["imagePath"])
                else:
                    image_deleted = self.image_service.delete_image(task_to_delete["imagePath"])
                
                if image_deleted:
                    print(f"Successfully deleted image: {task_to_delete['imagePath']}")
                else:
                    print(f"Image file not found or could not be deleted: {task_to_delete['imagePath']}")
            except Exception as e:
                print(f"Error deleting image {task_to_delete['imagePath']}: {str(e)}")
                # Continue with task deletion even if image deletion fails
        
        # Delete associated PDF if it exists
        if task_to_delete.get("pdfPath"):
            try:
                pdf_deleted = self.pdf_service.delete_pdf(task_to_delete["pdfPath"])
                if pdf_deleted:
                    print(f"Successfully deleted PDF: {task_to_delete['pdfPath']}")
                else:
                    print(f"PDF file not found or could not be deleted: {task_to_delete['pdfPath']}")
            except Exception as e:
                print(f"Error deleting PDF {task_to_delete['pdfPath']}: {str(e)}")
                # Continue with task deletion even if PDF deletion fails
        
        # Remove the task from the list
        original_length = len(data.get("tasks", []))
        data["tasks"] = [task for task in data.get("tasks", []) if task["id"] != task_id]
        
        if len(data["tasks"]) < original_length:
            self._write_data(data)
            return True
        
        return False
    
    def get_tasks_count(self) -> int:
        """Get total number of tasks"""
        data = self._read_data()
        return len(data.get("tasks", []))
    
    def get_past_tasks(self) -> List[TaskResponse]:
        """Get tasks that have passed their scheduled time"""
        current_datetime = datetime.now()
        all_tasks = self.get_all_tasks()
        
        past_tasks = []
        for task in all_tasks:
            try:
                task_datetime = datetime.fromisoformat(f"{task.date}T{task.time}")
                if task_datetime < current_datetime:
                    past_tasks.append(task)
            except ValueError:
                # Skip tasks with invalid date/time format
                continue
        
        return past_tasks
    
    def get_upcoming_tasks(self) -> List[TaskResponse]:
        """Get tasks that are scheduled for the future"""
        current_datetime = datetime.now()
        all_tasks = self.get_all_tasks()
        
        upcoming_tasks = []
        for task in all_tasks:
            try:
                task_datetime = datetime.fromisoformat(f"{task.date}T{task.time}")
                if task_datetime >= current_datetime:
                    upcoming_tasks.append(task)
            except ValueError:
                # Skip tasks with invalid date/time format
                continue
        
        return upcoming_tasks 

    def cleanup_orphaned_images(self) -> dict:
        """Clean up orphaned image files that don't have corresponding tasks"""
        data = self._read_data()
        
        # Get all image paths from existing tasks
        task_image_paths = set()
        for task in data.get("tasks", []):
            if task.get("imagePath"):
                task_image_paths.add(task["imagePath"])
        
        # Get all image files in the images directory
        images_dir = Path("data/images")
        if not images_dir.exists():
            return {"orphaned_count": 0, "deleted_files": [], "errors": []}
        
        all_image_files = set()
        for image_file in images_dir.iterdir():
            if image_file.is_file() and image_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                all_image_files.add(f"images/{image_file.name}")
        
        # Find orphaned images (files that exist but aren't referenced by any task)
        orphaned_images = all_image_files - task_image_paths
        
        deleted_files = []
        errors = []
        
        for orphaned_path in orphaned_images:
            try:
                if self.image_service.delete_image(orphaned_path):
                    deleted_files.append(orphaned_path)
                    print(f"Deleted orphaned image: {orphaned_path}")
                else:
                    errors.append(f"Could not delete: {orphaned_path}")
            except Exception as e:
                errors.append(f"Error deleting {orphaned_path}: {str(e)}")
        
        return {
            "orphaned_count": len(orphaned_images),
            "deleted_files": deleted_files,
            "errors": errors
        } 

    def _generate_image_task_name(self, filename_lower: str, base_filename: str, file_size: int) -> str:
        """
        Generate task name based on image filename and content indicators
        
        Args:
            filename_lower: Lowercase filename
            base_filename: Lowercase filename without extension
            file_size: File size in bytes
            
        Returns:
            str: Content-based task name
        """
        # Content type detection patterns
        content_patterns = {
            # Food and Kitchen
            'fruits': ['fruit', 'fruits', 'apple', 'banana', 'orange', 'grape', 'berry', 'mango', 'pear', 'peach'],
            'vegetables': ['vegetable', 'vegetables', 'carrot', 'potato', 'tomato', 'onion', 'lettuce', 'cabbage'],
            'food': ['food', 'meal', 'dinner', 'lunch', 'breakfast', 'cooking', 'recipe', 'kitchen', 'dish'],
            'drinks': ['drink', 'beverage', 'coffee', 'tea', 'juice', 'water', 'soda', 'beer', 'wine'],
            
            # Animals and Nature
            'animals': ['animal', 'animals', 'dog', 'cat', 'bird', 'fish', 'pet', 'wildlife', 'zoo'],
            'nature': ['nature', 'tree', 'forest', 'mountain', 'lake', 'ocean', 'beach', 'sunset', 'flower', 'garden'],
            'plants': ['plant', 'plants', 'flower', 'flowers', 'garden', 'leaf', 'tree', 'grass'],
            
            # People and Events
            'people': ['people', 'person', 'family', 'friends', 'group', 'crowd', 'portrait'],
            'events': ['party', 'wedding', 'birthday', 'celebration', 'event', 'festival'],
            'sports': ['sport', 'sports', 'football', 'basketball', 'soccer', 'tennis', 'game'],
            
            # Objects and Items
            'vehicles': ['car', 'cars', 'truck', 'bus', 'bike', 'motorcycle', 'vehicle', 'transport'],
            'buildings': ['building', 'house', 'home', 'office', 'store', 'shop', 'architecture'],
            'furniture': ['furniture', 'chair', 'table', 'bed', 'sofa', 'desk', 'shelf'],
            'clothes': ['clothes', 'clothing', 'shirt', 'dress', 'shoes', 'hat', 'fashion'],
            'books': ['book', 'books', 'library', 'reading', 'magazine', 'newspaper'],
            
            # Screenshots and UI (Technical)
            'screenshot': ['screenshot', 'screen', 'capture', 'snap'],
            'ui': ['ui', 'interface', 'frontend', 'dashboard', 'menu', 'button', 'form'],
            'mobile': ['mobile', 'app', 'android', 'ios', 'phone'],
            
            # Documents and diagrams (Technical)
            'diagram': ['diagram', 'chart', 'flowchart', 'flow', 'graph', 'model'],
            'document': ['document', 'doc', 'page', 'report', 'manual', 'guide'],
            'presentation': ['slide', 'presentation', 'ppt', 'deck'],
            
            # Technical content
            'code': ['code', 'programming', 'script', 'function', 'class', 'method'],
            'database': ['database', 'db', 'table', 'schema', 'sql', 'query'],
            'network': ['network', 'server', 'infrastructure', 'topology'],
            'api': ['api', 'endpoint', 'rest', 'json', 'response'],
            
            # Visual content
            'photo': ['photo', 'picture', 'pic', 'image', 'camera'],
            'drawing': ['drawing', 'sketch', 'design', 'artwork', 'illustration'],
            'map': ['map', 'location', 'geography', 'street', 'address'],
            
            # Data and analytics
            'data': ['data', 'analytics', 'statistics', 'metrics', 'performance'],
            'error': ['error', 'bug', 'exception', 'crash', 'issue', 'problem'],
            'log': ['log', 'logs', 'console', 'debug', 'trace']
        }
        
        # Check filename for content type indicators
        detected_type = 'general'
        for content_type, keywords in content_patterns.items():
            if any(keyword in filename_lower for keyword in keywords):
                detected_type = content_type
                break
        
        # Generate task names based on detected content type
        task_names_by_type = {
            # Food and Kitchen
            'fruits': ['Fruits', 'Fresh Fruits', 'Fruit Collection'],
            'vegetables': ['Vegetables', 'Fresh Vegetables', 'Vegetable Collection'],
            'food': ['Food', 'Meal', 'Dish'],
            'drinks': ['Beverages', 'Drinks', 'Refreshments'],
            
            # Animals and Nature
            'animals': ['Animals', 'Pets', 'Wildlife'],
            'nature': ['Nature Scene', 'Natural Landscape', 'Outdoor View'],
            'plants': ['Plants', 'Flowers', 'Garden'],
            
            # People and Events
            'people': ['People', 'Group Photo', 'Portrait'],
            'events': ['Event', 'Celebration', 'Gathering'],
            'sports': ['Sports', 'Game', 'Athletic Activity'],
            
            # Objects and Items
            'vehicles': ['Vehicles', 'Transportation', 'Automotive'],
            'buildings': ['Buildings', 'Architecture', 'Structures'],
            'furniture': ['Furniture', 'Home Furnishing', 'Interior Items'],
            'clothes': ['Clothing', 'Fashion', 'Apparel'],
            'books': ['Books', 'Reading Material', 'Literature'],
            
            # Technical Content
            'screenshot': ['UI Screenshot Review', 'Interface Analysis', 'Screen Capture Evaluation'],
            'ui': ['User Interface Design', 'UI Component Analysis', 'Interface Review'],
            'mobile': ['Mobile App Review', 'Mobile Interface Analysis', 'App Design Evaluation'],
            'diagram': ['Diagram Analysis', 'Flowchart Review', 'Visual Model Study'],
            'document': ['Document Review', 'Content Analysis', 'Text Document Study'],
            'presentation': ['Presentation Review', 'Slide Analysis', 'Presentation Content Study'],
            'code': ['Code Review', 'Programming Analysis', 'Source Code Evaluation'],
            'database': ['Database Schema Review', 'Data Model Analysis', 'DB Structure Study'],
            'network': ['Network Architecture Review', 'Infrastructure Analysis', 'System Topology Study'],
            'api': ['API Documentation Review', 'Endpoint Analysis', 'Service Interface Study'],
            'photo': ['Photo', 'Photography', 'Picture'],
            'drawing': ['Artwork', 'Drawing', 'Design'],
            'map': ['Map', 'Location', 'Geographic View'],
            'data': ['Data Visualization', 'Analytics Chart', 'Metrics Display'],
            'error': ['Error Investigation', 'Bug Analysis', 'Issue Review'],
            'log': ['Log Analysis', 'Debug Review', 'System Log Study'],
            'general': ['Image Content', 'Visual Material', 'Picture']
        }
        
        # Select task name based on content type and file properties
        possible_names = task_names_by_type.get(detected_type, task_names_by_type['general'])
        name_index = (file_size + len(base_filename)) % len(possible_names)
        
        return possible_names[name_index]
    
    def _generate_image_task_description(self, filename_lower: str, base_filename: str, file_size: int, file_extension: str) -> str:
        """
        Generate task description based on image content and properties
        
        Args:
            filename_lower: Lowercase filename
            base_filename: Lowercase filename without extension
            file_size: File size in bytes
            file_extension: File extension
            
        Returns:
            str: Content-based task description
        """
        file_size_str = self.image_service._format_file_size(file_size)
        format_str = file_extension[1:].upper()
        
        # Content-specific descriptions for everyday objects and scenes
        if any(word in filename_lower for word in ['fruit', 'fruits', 'apple', 'banana', 'orange', 'grape', 'berry']):
            return f"Bunch of fresh fruits displayed in a fruit basket or arrangement, captured in this {format_str} image ({file_size_str}) showing various colors, shapes, and natural textures of the produce."
        
        elif any(word in filename_lower for word in ['vegetable', 'vegetables', 'carrot', 'potato', 'tomato', 'onion']):
            return f"Collection of fresh vegetables arranged together, shown in this {format_str} image ({file_size_str}) displaying various farm-fresh produce with natural colors and textures."
        
        elif any(word in filename_lower for word in ['food', 'meal', 'dinner', 'lunch', 'breakfast', 'cooking', 'dish']):
            return f"Delicious food or meal preparation captured in this {format_str} image ({file_size_str}) showing culinary presentation, ingredients, or cooking process."
        
        elif any(word in filename_lower for word in ['drink', 'beverage', 'coffee', 'tea', 'juice', 'water']):
            return f"Refreshing beverages or drinks displayed in this {format_str} image ({file_size_str}) showing liquid refreshments, containers, or beverage preparation."
        
        elif any(word in filename_lower for word in ['animal', 'animals', 'dog', 'cat', 'bird', 'pet', 'wildlife']):
            return f"Animals or pets captured in their natural behavior or environment, shown in this {format_str} image ({file_size_str}) displaying wildlife, domestic animals, or pet activities."
        
        elif any(word in filename_lower for word in ['nature', 'tree', 'forest', 'mountain', 'lake', 'ocean', 'beach', 'sunset']):
            return f"Beautiful natural landscape or outdoor scenery captured in this {format_str} image ({file_size_str}) showing the beauty of nature, terrain, or natural environments."
        
        elif any(word in filename_lower for word in ['flower', 'flowers', 'garden', 'plant', 'plants']):
            return f"Colorful flowers or plants arranged in a garden or natural setting, displayed in this {format_str} image ({file_size_str}) showing botanical beauty and natural growth."
        
        elif any(word in filename_lower for word in ['people', 'person', 'family', 'friends', 'group', 'portrait']):
            return f"People gathered together or individual portraits captured in this {format_str} image ({file_size_str}) showing human interactions, expressions, or group activities."
        
        elif any(word in filename_lower for word in ['car', 'cars', 'vehicle', 'truck', 'bike', 'motorcycle']):
            return f"Vehicles or transportation methods displayed in this {format_str} image ({file_size_str}) showing automotive designs, transportation options, or mechanical features."
        
        elif any(word in filename_lower for word in ['building', 'house', 'home', 'office', 'architecture']):
            return f"Architectural structures or buildings captured in this {format_str} image ({file_size_str}) showing construction design, structural elements, or architectural features."
        
        elif any(word in filename_lower for word in ['clothes', 'clothing', 'fashion', 'shirt', 'dress', 'shoes']):
            return f"Clothing items or fashion accessories displayed in this {format_str} image ({file_size_str}) showing apparel designs, fabric textures, or style presentations."
        
        elif any(word in filename_lower for word in ['book', 'books', 'reading', 'library']):
            return f"Books or reading materials arranged or displayed in this {format_str} image ({file_size_str}) showing literature, educational content, or library collections."
        
        # Technical content descriptions
        elif any(word in filename_lower for word in ['screenshot', 'screen', 'capture']):
            return f"Review and analyze the uploaded screenshot ({format_str}, {file_size_str}) to understand interface design, user experience elements, and visual layout for documentation or improvement purposes."
        
        elif any(word in filename_lower for word in ['ui', 'interface', 'dashboard']):
            return f"Examine the user interface design in this {format_str} image ({file_size_str}) to evaluate usability, design patterns, and interface components for analysis and feedback."
        
        elif any(word in filename_lower for word in ['diagram', 'chart', 'flowchart', 'flow']):
            return f"Analyze the diagram or flowchart in this {format_str} file ({file_size_str}) to understand the processes, relationships, and logical flow depicted in the visual representation."
        
        elif any(word in filename_lower for word in ['code', 'programming', 'script']):
            return f"Review the code content shown in this {format_str} image ({file_size_str}) to understand the programming logic, syntax, and implementation details for documentation or learning purposes."
        
        elif any(word in filename_lower for word in ['database', 'db', 'table', 'schema']):
            return f"Examine the database schema or data structure shown in this {format_str} image ({file_size_str}) to understand data relationships, table structures, and database design patterns."
        
        elif any(word in filename_lower for word in ['error', 'bug', 'exception', 'crash']):
            return f"Investigate the error or issue displayed in this {format_str} image ({file_size_str}) to understand the problem, error messages, and potential debugging information."
        
        elif any(word in filename_lower for word in ['mobile', 'app', 'android', 'ios']):
            return f"Review the mobile application interface or content in this {format_str} image ({file_size_str}) to analyze mobile design patterns, user experience, and app functionality."
        
        elif any(word in filename_lower for word in ['api', 'endpoint', 'rest', 'json']):
            return f"Analyze the API documentation or endpoint information in this {format_str} image ({file_size_str}) to understand service interfaces, request/response formats, and API design."
        
        elif any(word in filename_lower for word in ['network', 'server', 'infrastructure']):
            return f"Review the network architecture or infrastructure diagram in this {format_str} image ({file_size_str}) to understand system topology, server configurations, and network design."
        
        elif any(word in filename_lower for word in ['document', 'doc', 'page', 'report']):
            return f"Examine the document content in this {format_str} image ({file_size_str}) to extract information, understand the content structure, and analyze the documented material."
        
        elif any(word in filename_lower for word in ['photo', 'picture', 'pic']):
            return f"Photographic content captured in this {format_str} image ({file_size_str}) showing visual scenes, moments, or subjects in their natural or arranged setting."
        
        elif any(word in filename_lower for word in ['design', 'artwork', 'drawing']):
            return f"Artistic design or creative artwork displayed in this {format_str} image ({file_size_str}) showcasing visual creativity, artistic expression, or design elements."
        
        elif any(word in filename_lower for word in ['data', 'analytics', 'metrics']):
            return f"Data visualization or analytical information presented in this {format_str} image ({file_size_str}) displaying charts, graphs, or statistical information."
        
        else:
            # Generic description based on file properties
            descriptions = [
                f"Analyze the visual content in this {format_str} image ({file_size_str}) to extract relevant information, understand the displayed content, and document key observations.",
                f"Review the uploaded {format_str} image file ({file_size_str}) to examine the visual elements, content structure, and any important details captured in the image.",
                f"Examine the image content in this {format_str} file ({file_size_str}) to identify key visual elements, text content, and contextual information for analysis and documentation.",
                f"Study the visual information presented in this {format_str} image ({file_size_str}) to understand the content, extract useful details, and provide relevant insights.",
                f"Investigate the image content in this {format_str} file ({file_size_str}) to analyze visual components, identify important elements, and document findings for reference."
            ]
            
            # Select description based on file properties
            desc_index = (file_size + len(base_filename)) % len(descriptions)
            return descriptions[desc_index]

    def analyze_image_for_task_creation(self, image_data: bytes, filename: str) -> dict:
        """
        Analyze image and return structured suggestions for task creation
        
        Args:
            image_data: Raw image bytes
            filename: Original filename
            
        Returns:
            dict: Analysis results with suggested task name and description
        """
        try:
            # Save image temporarily for analysis
            image_path = self.image_service.save_image(image_data, filename)
            
            # Get file information for analysis
            full_path = Path("data") / image_path
            file_size = full_path.stat().st_size
            file_extension = full_path.suffix.lower()
            
            # Analyze filename for content hints
            filename_lower = filename.lower()
            base_filename = Path(filename).stem.lower()
            
            # Generate task names based on image content indicators
            content_based_names = self._generate_image_task_name(filename_lower, base_filename, file_size)
            content_based_description = self._generate_image_task_description(filename_lower, base_filename, file_size, file_extension)
            
            suggested_name = content_based_names
            suggested_description = content_based_description
            
            # Get the full analysis description
            full_analysis = self.image_service.analyze_image(image_path)
            
            # Prepare the return data before deleting the temporary image
            analysis_result = {
                "suggested_task_name": suggested_name,
                "suggested_description": suggested_description,
                "full_analysis": full_analysis,
                "file_info": {
                    "filename": filename,
                    "size": self.image_service._format_file_size(file_size),
                    "format": file_extension[1:].upper(),
                    "path": image_path
                }
            }
            
            # Delete the temporary image after analysis is complete
            try:
                image_deleted = self.image_service.delete_image(image_path)
                if image_deleted:
                    print(f"Temporary image deleted after analysis: {image_path}")
                else:
                    print(f"Warning: Could not delete temporary image: {image_path}")
            except Exception as e:
                print(f"Error deleting temporary image {image_path}: {str(e)}")
                # Continue even if deletion fails
            
            return analysis_result
            
        except Exception as e:
            raise Exception(f"Failed to analyze image for task creation: {str(e)}") 

    def create_text_extraction_task(self, extraction_data: TextExtractionCreate, image_data: bytes, filename: str) -> TaskResponse:
        """Create a new text extraction task with current date/time"""
        data = self._read_data()
        
        # Generate unique ID
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        # Use current date and time for task addition
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%Y-%m-%d")
        current_time = current_datetime.strftime("%H:%M")
        
        try:
            # Save the image
            image_path = self.text_extraction_service.save_image(image_data, filename)
            
            # Extract text from image
            extraction_results = self.text_extraction_service.extract_text_from_image(image_path)
            extracted_text = extraction_results.get("extracted_text", "")
            
            # Generate detailed extraction summary as JSON
            extraction_summary = self.text_extraction_service.generate_text_extraction_summary(extracted_text, extraction_results)
            json_extraction_description = json.dumps(extraction_summary, indent=2, ensure_ascii=False)
            
            # Create text extraction task object
            new_task = {
                "id": task_id,
                "taskName": extraction_data.taskName,
                "details": json_extraction_description,  # Use JSON extraction summary
                "date": current_date,
                "time": current_time,
                "createdAt": datetime.now().isoformat(),
                "imagePath": image_path,
                "imageDescription": None,
                "pdfPath": None,
                "pdfDescription": None,
                "extractedText": extracted_text,
                "textExtractionMetadata": json.dumps(extraction_results, indent=2),
                "textRegions": json.dumps({
                    "regions": extraction_results.get('text_regions', []),
                    "image_dimensions": extraction_results.get('image_dimensions', {})
                }),
                "taskType": TaskType.TEXT_EXTRACTION
            }
            
            # Add to tasks list
            data["tasks"].append(new_task)
            
            # Sort tasks by date and time (ascending)
            data["tasks"].sort(key=lambda x: f"{x['date']}T{x['time']}")
            
            # Save to file
            self._write_data(data)
            
            return TaskResponse(**new_task)
            
        except Exception as e:
            print(f"Text extraction failed: {e}")
            raise Exception(f"Failed to create text extraction task: {str(e)}")
    
    def analyze_text_for_task_creation(self, image_data: bytes, filename: str) -> dict:
        """
        Analyze image text and return structured suggestions for task creation
        
        Args:
            image_data: Raw image bytes
            filename: Original filename
            
        Returns:
            dict: Analysis results with suggested task name and description
        """
        try:
            # Save image temporarily for analysis
            image_path = self.text_extraction_service.save_image(image_data, filename)
            
            # Extract text from image
            extraction_results = self.text_extraction_service.extract_text_from_image(image_path)
            extracted_text = extraction_results.get("extracted_text", "")
            
            # Generate task name based on content
            suggested_name = self._generate_text_extraction_task_name(extracted_text, filename)
            
            # Generate detailed description
            suggested_description = self._generate_text_extraction_task_description(extracted_text, extraction_results, filename)
            
            # Get the full extraction summary
            extraction_summary = self.text_extraction_service.generate_text_extraction_summary(extracted_text, extraction_results)
            
            analysis_result = {
                "suggested_task_name": suggested_name,
                "suggested_description": suggested_description,
                "extraction_summary": extraction_summary,
                "extracted_text_preview": extracted_text[:300] + "..." if len(extracted_text) > 300 else extracted_text,
                "file_info": {
                    "filename": filename,
                    "path": image_path,
                    "word_count": extraction_results.get("word_count", 0),
                    "confidence": f"{extraction_results.get('confidence_score', 0)}%"
                }
            }
            
            # Delete the temporary image after analysis is complete
            try:
                image_deleted = self.text_extraction_service.delete_image(image_path)
                if image_deleted:
                    print(f"Temporary image deleted after text analysis: {image_path}")
                else:
                    print(f"Warning: Could not delete temporary image: {image_path}")
            except Exception as e:
                print(f"Error deleting temporary image {image_path}: {str(e)}")
                # Continue even if deletion fails
            
            return analysis_result
            
        except Exception as e:
            raise Exception(f"Failed to analyze text for task creation: {str(e)}")
    
    def _generate_text_extraction_task_name(self, extracted_text: str, filename: str) -> str:
        """Generate task name based on extracted text content"""
        if not extracted_text or extracted_text.strip() == "No text found in image.":
            return "Text Extraction"
        
        text_lower = extracted_text.lower()
        filename_lower = filename.lower()
        
        # Content-based task names
        if any(word in text_lower for word in ['invoice', 'bill', 'receipt', 'payment', 'total']):
            return "Invoice Text Extraction"
        elif any(word in text_lower for word in ['certificate', 'diploma', 'degree', 'awarded']):
            return "Certificate Text Extraction"
        elif any(word in text_lower for word in ['menu', 'restaurant', 'food', 'price']):
            return "Menu Text Extraction"
        elif any(word in text_lower for word in ['sign', 'notice', 'warning', 'information']):
            return "Sign Text Extraction"
        elif any(word in text_lower for word in ['letter', 'dear', 'sincerely', 'regards']):
            return "Letter Text Extraction"
        elif any(word in text_lower for word in ['report', 'analysis', 'conclusion', 'findings']):
            return "Report Text Extraction"
        elif any(word in text_lower for word in ['code', 'function', 'class', 'import', 'def']):
            return "Code Text Extraction"
        elif any(word in filename_lower for word in ['document', 'doc', 'paper', 'text']):
            return "Document Text Extraction"
        elif any(word in filename_lower for word in ['screenshot', 'screen', 'capture']):
            return "Screenshot Text Extraction"
        else:
            return "Image Text Extraction"
    
    def _generate_text_extraction_task_description(self, extracted_text: str, extraction_results: dict, filename: str) -> str:
        """Generate task description based on extraction results"""
        word_count = extraction_results.get("word_count", 0)
        confidence = extraction_results.get("confidence_score", 0)
        
        if not extracted_text or extracted_text.strip() == "No text found in image.":
            return f"Optical Character Recognition (OCR) processing of '{filename}' completed with {confidence}% confidence. No readable text content was detected in the uploaded image."
        
        # Get file extension for description
        file_ext = Path(filename).suffix.upper() or "IMAGE"
        
        descriptions = [
            f"Successfully extracted {word_count} words from '{filename}' using OCR technology with {confidence}% accuracy. The {file_ext} file contained readable text content that has been digitized for processing and analysis.",
            f"Optical Character Recognition completed on '{filename}' with {confidence}% confidence, extracting {word_count} words of textual content from the image for digital text processing and documentation.",
            f"Text extraction from '{filename}' yielded {word_count} words with {confidence}% OCR accuracy. The image-to-text conversion successfully digitized the visual text content for further analysis.",
            f"OCR processing of '{filename}' completed successfully, extracting {word_count} words of readable text with {confidence}% confidence level for text-based analysis and documentation purposes.",
            f"Image text extraction from '{filename}' generated {word_count} words of digital text content with {confidence}% OCR accuracy, enabling text-based processing of the visual information."
        ]
        
        # Select description based on content characteristics
        desc_index = (word_count + int(confidence)) % len(descriptions)
        return descriptions[desc_index] 