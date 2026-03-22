"""PDF Extractor for Tourist Places Data"""

import logging
from typing import List, Dict, Any
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract tourist places information from PDF documents"""

    def __init__(self):
        """Initialize PDF extractor"""
        self.tourist_places: List[Dict[str, Any]] = []
        self.logger = logging.getLogger(__name__)

    def extract_from_pdf(self, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Extract tourist places information from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of extracted place information
        """
        if not pdfplumber:
            self.logger.warning("pdfplumber not installed. Install with: pip install pdfplumber")
            return []

        try:
            places = []
            
            with pdfplumber.open(pdf_path) as pdf:
                self.logger.info(f"📄 Extracting content from {Path(pdf_path).name} ({len(pdf.pages)} pages)")
                
                full_text = ""
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        full_text += f"\n--- Page {page_num} ---\n{text}"
                
                # Parse the extracted text
                places = self._parse_tourist_places(full_text)
                self.tourist_places = places
                self.logger.info(f"✅ Extracted {len(places)} tourist places")
                
            return places
            
        except Exception as e:
            self.logger.error(f"❌ Error extracting PDF: {str(e)}")
            return []

    def _parse_tourist_places(self, text: str) -> List[Dict[str, Any]]:
        """
        Parse extracted text to identify tourist places.
        
        Args:
            text: Raw text from PDF
            
        Returns:
            List of parsed place dictionaries
        """
        places = []
        
        # Split by common section markers
        sections = text.split('\n\n')
        
        for section in sections:
            if not section.strip():
                continue
                
            lines = section.strip().split('\n')
            if len(lines) < 2:
                continue
            
            # First line is typically the place name
            place_name = lines[0].strip()
            
            # Rest is description/details
            description = '\n'.join(lines[1:]).strip()
            
            if place_name and description:
                # Extract location info if available
                location = self._extract_location(description)
                
                place_dict = {
                    "name": place_name,
                    "description": description,
                    "location": location,
                    "state": "Andhra Pradesh",
                    "district": location if location else "Unknown",
                    "type": self._classify_place(place_name, description)
                }
                
                places.append(place_dict)
        
        return places

    def _extract_location(self, text: str) -> str:
        """Extract location/district from text"""
        # Common districts in AP
        districts = [
            "Visakhapatnam", "Vijayawada", "Tirupati", "Nellore",
            "Guntur", "Ongole", "Tenali", "Rajahmundry",
            "Vizianagaram", "Kakinada", "Srikakulam", "Chittoor",
            "Kadapa", "Anantapur", "Kurnool", "Hyderabad"
        ]
        
        for district in districts:
            if district.lower() in text.lower():
                return district
        
        return ""

    def _classify_place(self, name: str, description: str) -> str:
        """Classify the type of place"""
        text_lower = (name + " " + description).lower()
        
        if any(word in text_lower for word in ["temple", "shrine", "mandir", "gopuram"]):
            return "Religious"
        elif any(word in text_lower for word in ["beach", "sea", "coast", "island"]):
            return "Beach"
        elif any(word in text_lower for word in ["fort", "palace", "monument", "historic"]):
            return "Historical"
        elif any(word in text_lower for word in ["cave", "rock", "mountain", "hill"]):
            return "Natural"
        elif any(word in text_lower for word in ["museum", "gallery", "art"]):
            return "Museum"
        elif any(word in text_lower for word in ["park", "garden", "zoo", "forest"]):
            return "Nature"
        else:
            return "Tourist Attraction"

    def get_places_by_type(self, place_type: str) -> List[Dict[str, Any]]:
        """Get all places of a specific type"""
        return [p for p in self.tourist_places if p.get("type") == place_type]

    def get_places_by_district(self, district: str) -> List[Dict[str, Any]]:
        """Get all places in a specific district"""
        return [p for p in self.tourist_places if district.lower() in p.get("district", "").lower()]

    def search_by_name(self, query: str) -> List[Dict[str, Any]]:
        """Search places by name"""
        query_lower = query.lower()
        return [p for p in self.tourist_places if query_lower in p.get("name", "").lower()]
