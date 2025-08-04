import os
import uuid
from typing import Optional
from pathlib import Path
import logging

# Try to import PyPDF2, provide fallback if not available
try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False
    print("Warning: PyPDF2 not available. PDF text extraction will be limited.")

logger = logging.getLogger(__name__)

class PDFService:
    def __init__(self):
        self.pdfs_dir = Path("data/files/pdfs")
        self.pdfs_dir.mkdir(parents=True, exist_ok=True)
        
    def save_pdf(self, pdf_data: bytes, filename: str) -> str:
        """
        Save uploaded PDF to the data/files/pdfs directory
        
        Args:
            pdf_data: Raw PDF bytes
            filename: Original filename
            
        Returns:
            str: Relative path to saved PDF
        """
        try:
            # Generate unique filename
            file_extension = Path(filename).suffix.lower()
            if not file_extension or file_extension != '.pdf':
                file_extension = '.pdf'  # Ensure PDF extension
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            pdf_path = self.pdfs_dir / unique_filename
            
            # Save the PDF
            with open(pdf_path, "wb") as f:
                f.write(pdf_data)
            
            # Return relative path
            return f"files/pdfs/{unique_filename}"
            
        except Exception as e:
            logger.error(f"Error saving PDF: {str(e)}")
            raise Exception(f"Failed to save PDF: {str(e)}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text content from PDF file
        
        Args:
            pdf_path: Relative path to the PDF
            
        Returns:
            str: Extracted text content
        """
        if not PYPDF2_AVAILABLE:
            return "PDF text extraction requires PyPDF2. Please install with: pip install PyPDF2==3.0.1"
        
        try:
            full_path = Path("data") / pdf_path
            
            if not full_path.exists():
                return "PDF file not found for text extraction."
            
            text_content = ""
            with open(full_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():
                            text_content += page_text + "\n"
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num}: {str(e)}")
                        continue
            
            return text_content.strip() if text_content.strip() else "No readable text found in PDF."
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return "PDF text extraction failed."
    
    def analyze_pdf_content(self, pdf_path: str) -> str:
        """
        Analyze PDF content and return a description
        
        Args:
            pdf_path: Relative path to the PDF
            
        Returns:
            str: One-sentence description of the PDF content
        """
        try:
            full_path = Path("data") / pdf_path
            
            if not full_path.exists():
                return "PDF file not found for analysis."
            
            # Get basic file information
            file_size = full_path.stat().st_size
            
            if PYPDF2_AVAILABLE:
                # Extract text content if PyPDF2 is available
                text_content = self.extract_text_from_pdf(pdf_path)
                text_length = len(text_content)
                word_count = len(text_content.split()) if text_content else 0
            else:
                # Fallback analysis based on file properties only
                text_content = "PyPDF2 not available"
                text_length = 0
                word_count = 0
            
            # Generate description based on content and file properties
            if PYPDF2_AVAILABLE and word_count > 0:
                descriptions = [
                    f"A PDF document ({self._format_file_size(file_size)}) containing {word_count} words of technical content, likely documenting software architecture, system requirements, or modernization guidelines.",
                    f"Technical PDF file ({self._format_file_size(file_size)}) with {word_count} words that appears to contain project documentation, specifications, or analysis relevant to software modernization efforts.",
                    f"A PDF document ({self._format_file_size(file_size)}) comprising {word_count} words of content that likely includes system documentation, technical specifications, or modernization planning materials.",
                    f"Professional PDF file ({self._format_file_size(file_size)}) containing {word_count} words of technical documentation that may include architectural decisions, system requirements, or implementation guidelines.",
                    f"A technical document in PDF format ({self._format_file_size(file_size)}) with {word_count} words that appears to document software systems, processes, or modernization strategies."
                ]
                # Simple selection based on file properties
                description_index = (file_size + word_count) % len(descriptions)
                return descriptions[description_index]
            else:
                # Fallback descriptions when PyPDF2 is not available
                return f"PDF document ({self._format_file_size(file_size)}) uploaded for analysis - text extraction requires PyPDF2 installation."
            
        except Exception as e:
            logger.error(f"Error analyzing PDF: {str(e)}")
            return "PDF uploaded successfully but content analysis could not be completed."
    
    def extract_document_header(self, text_content: str) -> str:
        """
        Extract the document header/title from PDF content
        
        Args:
            text_content: Extracted text from PDF
            
        Returns:
            str: Document header/title as found in the PDF
        """
        if not PYPDF2_AVAILABLE:
            return "PDF Document"
        
        if not text_content or len(text_content.strip()) < 5:
            return "Untitled Document"
        
        # Split content into lines and clean them
        lines = text_content.strip().split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Clean the line - remove extra whitespace, special characters
            clean_line = ' '.join(line.split()).strip()
            if clean_line and len(clean_line) > 2:
                cleaned_lines.append(clean_line)
        
        if not cleaned_lines:
            return "Untitled Document"
        
        # Strategy 1: Look for title patterns in first few lines
        for i, line in enumerate(cleaned_lines[:5]):  # Check first 5 lines
            # Skip lines that look like headers/footers (too short or contain page numbers)
            if len(line) < 5 or any(char.isdigit() for char in line.split()[0] if line.split()):
                continue
                
            # Skip lines with common non-title patterns
            skip_patterns = ['page', 'confidential', 'copyright', '©', 'date:', 'version:', 'rev:', 'draft']
            if any(pattern in line.lower() for pattern in skip_patterns):
                continue
            
            # Look for title-like characteristics
            # Titles are often:
            # - Not too long (reasonable length)
            # - Don't end with periods (usually)
            # - May be in ALL CAPS or Title Case
            # - Appear early in document
            
            if len(line) <= 200:  # Reasonable title length
                # Check if this looks like a title
                word_count = len(line.split())
                if 2 <= word_count <= 20:  # Reasonable word count for titles
                    # If line is all caps, convert to title case for better readability
                    if line.isupper() and word_count > 1:
                        return line.title()
                    else:
                        return line
        
        # Strategy 2: Look for the longest meaningful line in first 10 lines
        # This helps catch titles that might be formatted differently
        candidate_titles = []
        for line in cleaned_lines[:10]:
            if 10 <= len(line) <= 150 and len(line.split()) >= 3:
                # Avoid lines with too many numbers or special characters
                alpha_ratio = sum(c.isalpha() or c.isspace() for c in line) / len(line)
                if alpha_ratio > 0.7:  # At least 70% alphabetic characters
                    candidate_titles.append(line)
        
        if candidate_titles:
            # Return the first reasonable candidate
            title = candidate_titles[0]
            # Clean up title case if it's all caps
            if title.isupper():
                return title.title()
            return title
        
        # Strategy 3: Take first meaningful line as fallback
        for line in cleaned_lines[:3]:
            if len(line) >= 5 and len(line.split()) >= 2:
                # Clean up formatting
                if line.isupper():
                    return line.title()
                return line
        
        # Final fallback - use first line with some cleanup
        first_line = cleaned_lines[0] if cleaned_lines else "Untitled Document"
        if len(first_line) > 100:
            # Truncate very long first lines
            first_line = first_line[:100] + "..."
        
        return first_line if first_line else "Untitled Document"
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} bytes"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def delete_pdf(self, pdf_path: str) -> bool:
        """
        Delete a PDF file
        
        Args:
            pdf_path: Relative path to the PDF
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            full_path = Path("data") / pdf_path
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting PDF: {str(e)}")
            return False 

    def extract_main_contents_as_json(self, text_content: str) -> str:
        """
        Extract main contents from PDF and structure as JSON key-value pairs
        
        Args:
            text_content: Extracted text from PDF
            
        Returns:
            str: JSON string with key-value pairs of main content
        """
        import json
        
        if not PYPDF2_AVAILABLE:
            return json.dumps({
                "status": "PDF text extraction not available",
                "message": "Install PyPDF2 for full content analysis"
            }, indent=2)
        
        if not text_content or len(text_content.strip()) < 10:
            return json.dumps({
                "status": "No readable content",
                "message": "PDF appears to be empty or unreadable"
            }, indent=2)
        
        # Clean and prepare text for analysis
        lines = text_content.strip().split('\n')
        cleaned_lines = [line.strip() for line in lines if line.strip()]
        
        # Initialize content structure
        content_structure = {
            "document_title": self.extract_document_header(text_content),
            "total_lines": len(cleaned_lines),
            "word_count": len(text_content.split()),
            "character_count": len(text_content),
            "main_sections": [],
            "key_topics": [],
            "important_phrases": [],
            "technical_terms": [],
            "content_summary": ""
        }
        
        # Extract sections (look for headers/titles in content)
        sections = []
        current_section = ""
        
        for i, line in enumerate(cleaned_lines[:50]):  # Analyze first 50 lines
            # Look for section headers (lines that might be titles/headers)
            if len(line) > 5 and len(line) < 100:
                # Check if line looks like a header (uppercase, title case, or ends with colon)
                if (line.isupper() or 
                    line.istitle() or 
                    line.endswith(':') or
                    (len(line.split()) <= 8 and any(word[0].isupper() for word in line.split()))):
                    
                    if current_section:
                        sections.append(current_section)
                    current_section = line
                elif current_section and len(sections) < 5:  # Limit sections
                    current_section += " " + line[:100]  # Add content to current section
        
        if current_section:
            sections.append(current_section)
        
        content_structure["main_sections"] = sections[:5]  # Top 5 sections
        
        # Extract key topics and technical terms
        words = text_content.lower().split()
        word_freq = {}
        
        # Technical domain keywords
        technical_keywords = [
            'architecture', 'design', 'system', 'database', 'api', 'security',
            'authentication', 'authorization', 'microservices', 'docker', 'kubernetes',
            'deployment', 'integration', 'testing', 'performance', 'monitoring',
            'configuration', 'implementation', 'migration', 'modernization',
            'framework', 'platform', 'infrastructure', 'cloud', 'devops',
            'requirements', 'specification', 'documentation', 'analysis',
            'optimization', 'scalability', 'compliance', 'encryption'
        ]
        
        # Count technical terms
        technical_found = []
        for keyword in technical_keywords:
            if keyword in text_content.lower():
                count = text_content.lower().count(keyword)
                if count > 0:
                    technical_found.append(f"{keyword} ({count}x)")
        
        content_structure["technical_terms"] = technical_found[:10]
        
        # Extract important phrases (lines that contain multiple technical keywords)
        important_phrases = []
        for line in cleaned_lines[:30]:
            if len(line) > 20 and len(line) < 200:
                tech_count = sum(1 for keyword in technical_keywords if keyword in line.lower())
                if tech_count >= 2:  # Line contains multiple technical terms
                    important_phrases.append(line[:150])  # Truncate long lines
                    if len(important_phrases) >= 5:
                        break
        
        content_structure["important_phrases"] = important_phrases
        
        # Extract key topics (most frequent meaningful words)
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'from', 'into', 'during', 'before', 'after', 'above', 'below', 'between', 'through', 'during', 'before', 'after', 'above', 'below', 'up', 'down', 'out', 'off', 'over', 'under', 'again', 'further', 'then', 'once'}
        
        for word in words[:500]:  # Analyze first 500 words
            clean_word = ''.join(c for c in word if c.isalnum()).lower()
            if len(clean_word) > 3 and clean_word not in stop_words:
                word_freq[clean_word] = word_freq.get(clean_word, 0) + 1
        
        # Get top meaningful words
        top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:15]
        key_topics = [f"{word} ({count}x)" for word, count in top_words if count > 1]
        content_structure["key_topics"] = key_topics
        
        # Generate content summary
        if len(text_content) > 200:
            # Get first few sentences for summary
            sentences = text_content.replace('\n', ' ').split('.')
            summary_sentences = []
            char_count = 0
            
            for sentence in sentences[:10]:
                sentence = sentence.strip()
                if len(sentence) > 20 and char_count + len(sentence) < 500:
                    summary_sentences.append(sentence)
                    char_count += len(sentence)
                else:
                    break
            
            content_structure["content_summary"] = '. '.join(summary_sentences) + '.' if summary_sentences else text_content[:300] + "..."
        else:
            content_structure["content_summary"] = text_content
        
        # Convert to formatted JSON string with size optimization
        json_string = json.dumps(content_structure, indent=2, ensure_ascii=False)
        
        # If JSON is too large, optimize by reducing content
        if len(json_string) > 8000:  # Leave some buffer from 10000 limit
            # Reduce content for large documents
            content_structure["main_sections"] = content_structure["main_sections"][:3]
            content_structure["key_topics"] = content_structure["key_topics"][:10]
            content_structure["important_phrases"] = content_structure["important_phrases"][:3]
            content_structure["technical_terms"] = content_structure["technical_terms"][:8]
            
            # Truncate summary if needed
            if len(content_structure["content_summary"]) > 400:
                content_structure["content_summary"] = content_structure["content_summary"][:400] + "..."
            
            json_string = json.dumps(content_structure, indent=2, ensure_ascii=False)
        
        return json_string 