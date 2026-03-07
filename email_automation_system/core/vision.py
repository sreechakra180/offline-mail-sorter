"""
Computer Vision Engine Module

This module provides comprehensive computer vision capabilities for the automation system,
including element detection, OCR, template matching, visual state tracking,
and screen analysis tools using OpenCV and related libraries.
"""

import cv2
import numpy as np
import pytesseract
import time
import threading
import logging
import base64
import json
import os
import math
from typing import Optional, Dict, Any, List, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
import concurrent.futures
import functools

# Configure vision logger
vision_logger = logging.getLogger('core.vision')
vision_logger.setLevel(logging.INFO)
handler = logging.FileHandler('logs/vision.log')
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)
vision_logger.addHandler(handler)

class VisionMode(Enum):
    """Enumeration of vision operation modes"""
    ELEMENT_DETECTION = "element_detection"
    OCR = "ocr"
    TEMPLATE_MATCHING = "template_matching"
    SCREEN_ANALYSIS = "screen_analysis"
    COLOR_ANALYSIS = "color_analysis"
    TEXT_DETECTION = "text_detection"
    OBJECT_DETECTION = "object_detection"

class DetectionMethod(Enum):
    """Enumeration of detection methods"""
    HAAR_CASCADE = "haar_cascade"
    TEMPLATE_MATCHING = "template_matching"
    CONTOUR_BASED = "contour_based"
    COLOR_BASED = "color_based"
    MACHINE_LEARNING = "machine_learning"
    DEEP_LEARNING = "deep_learning"

class VisionError(Exception):
    """Base exception class for vision-related errors"""
    
    def __init__(
        self,
        message: str,
        operation: str = "Vision Operation",
        component: str = "Vision Engine",
        parameters: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(message)
        self.component = component
        self.operation = operation
        self.parameters = parameters or {}
        self.original_exception = original_exception
        self.error_id = f"VISION-{id(self)}-{time.time()}"
        self.timestamp = datetime.now()
    
    def log_error(self):
        """Log error to vision log"""
        vision_logger.error(
            f"[{self.error_id}] {self.operation}: {self.message}",
            extra={
                'component': self.component,
                'operation': self.operation,
                'parameters': self.parameters,
                'original_exception': str(self.original_exception)
            }
        )

@dataclass
class DetectionResult:
    """Data class for detection results"""
    success: bool
    bounding_box: Optional[Tuple[int, int, int, int]] = None  # x, y, w, h
    confidence: float = 0.0
    center: Optional[Tuple[int, int]] = None
    area: int = 0
    contour: Optional[np.ndarray] = None
    hierarchy: Optional[Any] = None
    additional_data: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class OCRResult:
    """Data class for OCR results"""
    text: str
    confidence: float = 0.0
    bounding_box: Optional[Tuple[int, int, int, int]] = None
    page_num: int = 0
    line_num: int = 0
    word_num: int = 0
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class TemplateMatchResult:
    """Data class for template matching results"""
    max_val: float = 0.0
    max_loc: Optional[Tuple[int, int]] = None
    result: Optional[np.ndarray] = None
    threshold: float = 0.8
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class ColorAnalysisResult:
    """Data class for color analysis results"""
    dominant_colors: List[Tuple[int, int, int]] = field(default_factory=list)
    color_histogram: Optional[np.ndarray] = None
    average_color: Optional[Tuple[int, int, int]] = None
    color_variance: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)

class ElementDetector:
    """Advanced element detection system with multiple methods"""
    
    def __init__(self, min_confidence: float = 0.7, debug_mode: bool = False):
        self.min_confidence = min_confidence
        self.debug_mode = debug_mode
        self.cascade_classifiers = {}
        self.predefined_contours = {}
        self.color_ranges = {}
        
        # Initialize common Haar cascades
        self._initialize_default_cascades()
    
    def _initialize_default_cascades(self):
        """Initialize common Haar cascade classifiers"""
        try:
            # Button detection
            button_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_button.xml'
            )
            if not button_cascade.empty():
                self.cascade_classifiers['button'] = button_cascade
            
            # Input field detection
            input_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_input.xml'
            )
            if not input_cascade.empty():
                self.cascade_classifiers['input'] = input_cascade
            
            # Checkbox detection
            checkbox_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_checkbox.xml'
            )
            if not checkbox_cascade.empty():
                self.cascade_classifiers['checkbox'] = checkbox_cascade
            
        except Exception as e:
            vision_logger.warning(f"Failed to initialize default cascades: {e}")
    
    def add_cascade_classifier(self, name: str, cascade_path: str):
        """Add custom Haar cascade classifier"""
        try:
            cascade = cv2.CascadeClassifier(cascade_path)
            if not cascade.empty():
                self.cascade_classifiers[name] = cascade
                vision_logger.info(f"Added cascade classifier: {name}")
            else:
                vision_logger.error(f"Failed to load cascade: {cascade_path}")
        except Exception as e:
            vision_logger.error(f"Error loading cascade {name}: {e}")
    
    def add_predefined_contour(self, name: str, contour_points: List[Tuple[int, int]]):
        """Add predefined contour for detection"""
        self.predefined_contours[name] = np.array(contour_points, np.int32)
        vision_logger.info(f"Added predefined contour: {name}")
    
    def add_color_range(self, name: str, lower: Tuple[int, int, int], upper: Tuple[int, int, int]):
        """Add color range for detection"""
        self.color_ranges[name] = (np.array(lower), np.array(upper))
        vision_logger.info(f"Added color range: {name}")
    
    def detect_elements(
        self,
        image: np.ndarray,
        method: DetectionMethod = DetectionMethod.CONTOUR_BASED,
        element_type: Optional[str] = None,
        min_area: int = 100,
        max_area: int = 10000,
        debug: bool = False
    ) -> List[DetectionResult]:
        """
        Detect elements in image using specified method.
        
        Args:
            image: Input image (BGR format)
            method: Detection method to use
            element_type: Specific element type to detect
            min_area: Minimum area threshold
            max_area: Maximum area threshold
            debug: Enable debug visualization
            
        Returns:
            List[DetectionResult]: List of detected elements
        """
        if image is None or image.size == 0:
            raise VisionError("Input image is empty or None", "Element Detection")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        results = []
        
        try:
            if method == DetectionMethod.HAAR_CASCADE:
                results = self._detect_with_haar_cascade(gray, element_type, min_area, max_area)
            elif method == DetectionMethod.CONTOUR_BASED:
                results = self._detect_with_contours(gray, element_type, min_area, max_area)
            elif method == DetectionMethod.COLOR_BASED:
                results = self._detect_with_color(gray, element_type, min_area, max_area)
            elif method == DetectionMethod.TEMPLATE_MATCHING:
                results = self._detect_with_template_matching(image, element_type, min_area, max_area)
            else:
                raise VisionError(f"Unsupported detection method: {method}", "Element Detection")
            
            if debug:
                self._debug_visualization(image, results, method.name)
            
            return results
            
        except Exception as e:
            raise VisionError(f"Element detection failed: {e}", "Element Detection", original_exception=e)
    
    def _detect_with_haar_cascade(
        self,
        gray: np.ndarray,
        element_type: Optional[str],
        min_area: int,
        max_area: int
    ) -> List[DetectionResult]:
        """Detect elements using Haar cascades"""
        results = []
        
        for cascade_name, cascade in self.cascade_classifiers.items():
            if element_type and cascade_name != element_type:
                continue
            
            try:
                # Detect objects
                objects = cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30),
                    maxSize=(300, 300)
                )
                
                for (x, y, w, h) in objects:
                    area = w * h
                    if min_area <= area <= max_area:
                        center = (x + w // 2, y + h // 2)
                        confidence = 0.8  # Default confidence for Haar cascades
                        
                        result = DetectionResult(
                            success=True,
                            bounding_box=(x, y, w, h),
                            confidence=confidence,
                            center=center,
                            area=area
                        )
                        results.append(result)
                        
            except Exception as e:
                vision_logger.warning(f"Haar cascade {cascade_name} failed: {e}")
        
        return results
    
    def _detect_with_contours(
        self,
        gray: np.ndarray,
        element_type: Optional[str],
        min_area: int,
        max_area: int
    ) -> List[DetectionResult]:
        """Detect elements using contour analysis"""
        results = []
        
        try:
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Find contours
            contours, hierarchy = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            
            for i, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                
                if min_area <= area <= max_area:
                    # Approximate contour to polygon
                    epsilon = 0.02 * cv2.arcLength(contour, True)
                    approx = cv2.approxPolyDP(contour, epsilon, True)
                    
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    center = (x + w // 2, y + h // 2)
                    
                    # Calculate confidence based on contour simplicity
                    perimeter = cv2.arcLength(contour, True)
                    if perimeter > 0:
                        circularity = 4 * math.pi * area / (perimeter * perimeter)
                        confidence = min(1.0, circularity + 0.2)  # Higher confidence for more circular shapes
                    else:
                        confidence = 0.7
                    
                    result = DetectionResult(
                        success=True,
                        bounding_box=(x, y, w, h),
                        confidence=confidence,
                        center=center,
                        area=area,
                        contour=contour,
                        hierarchy=hierarchy[i] if hierarchy is not None else None
                    )
                    results.append(result)
                    
        except Exception as e:
            vision_logger.warning(f"Contour detection failed: {e}")
        
        return results
    
    def _detect_with_color(
        self,
        gray: np.ndarray,
        element_type: Optional[str],
        min_area: int,
        max_area: int
    ) -> List[DetectionResult]:
        """Detect elements using color ranges"""
        results = []
        
        try:
            # Convert to BGR for color detection
            color_image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
            hsv = cv2.cvtColor(color_image, cv2.COLOR_BGR2HSV)
            
            for color_name, (lower, upper) in self.color_ranges.items():
                if element_type and color_name != element_type:
                    continue
                
                # Create mask
                mask = cv2.inRange(hsv, lower, upper)
                
                # Find contours in mask
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    area = cv2.contourArea(contour)
                    
                    if min_area <= area <= max_area:
                        x, y, w, h = cv2.boundingRect(contour)
                        center = (x + w // 2, y + h // 2)
                        
                        # Calculate confidence based on color match quality
                        mask_ratio = np.sum(mask[y:y+h, x:x+w]) / (w * h * 255)
                        confidence = min(1.0, mask_ratio + 0.3)
                        
                        result = DetectionResult(
                            success=True,
                            bounding_box=(x, y, w, h),
                            confidence=confidence,
                            center=center,
                            area=area,
                            contour=contour
                        )
                        results.append(result)
                        
        except Exception as e:
            vision_logger.warning(f"Color detection failed: {e}")
        
        return results
    
    def _detect_with_template_matching(
        self,
        image: np.ndarray,
        element_type: Optional[str],
        min_area: int,
        max_area: int
    ) -> List[DetectionResult]:
        """Detect elements using template matching"""
        results = []
        
        # Define common templates
        templates = {
            'button': [
                ('search_button', cv2.imread('templates/search_button.png', cv2.IMREAD_COLOR)),
                ('submit_button', cv2.imread('templates/submit_button.png', cv2.IMREAD_COLOR))
            ],
            'input': [
                ('text_input', cv2.imread('templates/text_input.png', cv2.IMREAD_COLOR))
            ]
        }
        
        if element_type:
            templates = {k: v for k, v in templates.items() if k == element_type}
        
        for template_name, template_list in templates.items():
            for template_name, template in template_list:
                if template is None:
                    vision_logger.warning(f"Template {template_name} not found")
                    continue
                
                try:
                    # Resize template to match image scale
                    template_resized = cv2.resize(template, (0, 0), fx=0.5, fy=0.5)
                    
                    # Match template
                    result = cv2.matchTemplate(image, template_resized, cv2.TM_CCOEFF_NORMED)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    
                    if max_val > 0.8:  # Confidence threshold
                        h, w = template_resized.shape[:2]
                        top_left = max_loc
                        bottom_right = (top_left[0] + w, top_left[1] + h)
                        
                        area = w * h
                        if min_area <= area <= max_area:
                            center = (top_left[0] + w // 2, top_left[1] + h // 2)
                            
                            match_result = DetectionResult(
                                success=True,
                                bounding_box=(top_left[0], top_left[1], w, h),
                                confidence=max_val,
                                center=center,
                                area=area
                            )
                            results.append(match_result)
                            
                except Exception as e:
                    vision_logger.warning(f"Template matching failed for {template_name}: {e}")
        
        return results
    
    def _debug_visualization(self, image: np.ndarray, results: List[DetectionResult], method: str):
        """Create debug visualization of detection results"""
        if not self.debug_mode:
            return
        
        debug_image = image.copy()
        
        for i, result in enumerate(results):
            if result.bounding_box:
                x, y, w, h = result.bounding_box
                color = (0, 255, 0)  # Green for detected elements
                cv2.rectangle(debug_image, (x, y), (x + w, y + h), color, 2)
                
                # Draw center point
                if result.center:
                    cx, cy = result.center
                    cv2.circle(debug_image, (cx, cy), 5, (0, 0, 255), -1)  # Red center point
                
                # Draw confidence
                cv2.putText(
                    debug_image, f"{result.confidence:.2f}",
                    (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
                )
        
        # Save debug image
        cv2.imwrite(f"debug_{method}_{int(time.time())}.png", debug_image)
        vision_logger.info(f"Debug visualization saved for {method}")

class OCRProcessor:
    """Advanced OCR processing with multiple preprocessing options"""
    
    def __init__(self, language: str = 'eng', psm: int = 6, debug_mode: bool = False):
        self.language = language
        self.psm = psm  # Page segmentation mode
        self.debug_mode = debug_mode
        self.preprocessors = [
            self._preprocess_threshold,
            self._preprocess_noise_removal,
            self._preprocess_scale,
            self._preprocess_adaptive_threshold
        ]
    
    def _preprocess_threshold(self, image: np.ndarray) -> np.ndarray:
        """Apply simple thresholding"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh
    
    def _preprocess_noise_removal(self, image: np.ndarray) -> np.ndarray:
        """Remove noise using morphological operations"""
        kernel = np.ones((1, 1), np.uint8)
        return cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
    
    def _preprocess_scale(self, image: np.ndarray) -> np.ndarray:
        """Scale image for better OCR"""
        h, w = image.shape[:2]
        if h < 100 or w < 100:
            scale_factor = max(100 / h, 100 / w)
            image = cv2.resize(image, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_CUBIC)
        return image
    
    def _preprocess_adaptive_threshold(self, image: np.ndarray) -> np.ndarray:
        """Apply adaptive thresholding"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
    
    def extract_text(
        self,
        image: np.ndarray,
        preprocess: bool = True,
        region: Optional[Tuple[int, int, int, int]] = None,
        psm: Optional[int] = None,
        language: Optional[str] = None
    ) -> List[OCRResult]:
        """
        Extract text from image using OCR.
        
        Args:
            image: Input image (BGR format)
            preprocess: Apply preprocessing
            region: Region of interest (x, y, w, h)
            psm: Page segmentation mode
            language: OCR language
            
        Returns:
            List[OCRResult]: List of OCR results
        """
        if image is None or image.size == 0:
            raise VisionError("Input image is empty or None", "OCR Processing")
        
        try:
            # Extract region of interest if specified
            if region:
                x, y, w, h = region
                image = image[y:y+h, x:x+w]
            
            # Apply preprocessing if enabled
            processed_image = image
            if preprocess:
                for preprocessor in self.preprocessors:
                    processed_image = preprocessor(processed_image)
            
            # Configure Tesseract parameters
            custom_config = f'--oem 3 --psm {psm or self.psm} -l {language or self.language}'
            
            # Perform OCR
            try:
                data = pytesseract.image_to_data(
                    processed_image, 
                    config=custom_config,
                    output_type=pytesseract.Output.DICT
                )
            except Exception as e:
                # Fallback to basic OCR
                vision_logger.warning(f"Advanced OCR failed, trying basic: {e}")
                data = pytesseract.image_to_data(
                    processed_image, 
                    config=custom_config,
                    output_type=pytesseract.Output.DICT
                )
            
            # Process OCR results
            results = []
            if data and 'text' in data:
                for i in range(len(data['text'])):
                    if data['text'][i].strip():
                        text = data['text'][i].strip()
                        confidence = data['conf'][i] / 100.0 if i < len(data['conf']) else 0.0
                        
                        x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                        
                        result = OCRResult(
                            text=text,
                            confidence=confidence,
                            bounding_box=(x, y, w, h),
                            page_num=data['page_num'][i] if i < len(data['page_num']) else 0,
                            line_num=data['line_num'][i] if i < len(data['line_num']) else 0,
                            word_num=data['word_num'][i] if i < len(data['word_num']) else 0
                        )
                        results.append(result)
            
            if self.debug_mode:
                self._debug_visualization(image, results)
            
            return results
            
        except Exception as e:
            raise VisionError(f"OCR processing failed: {e}", "OCR Processing", original_exception=e)
    
    def _debug_visualization(self, image: np.ndarray, results: List[OCRResult]):
        """Create debug visualization of OCR results"""
        if not self.debug_mode:
            return
        
        debug_image = image.copy()
        
        for result in results:
            if result.bounding_box:
                x, y, w, h = result.bounding_box
                cv2.rectangle(debug_image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(
                    debug_image, result.text,
                    (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
                )
        
        cv2.imwrite(f"debug_ocr_{int(time.time())}.png", debug_image)
        vision_logger.info("OCR debug visualization saved")

class TemplateMatcher:
    """Advanced template matching with multiple methods and visualization"""
    
    def __init__(self, debug_mode: bool = False):
        self.debug_mode = debug_mode
        self.templates = {}
        self.matching_methods = {
            'TM_CCOEFF': cv2.TM_CCOEFF,
            'TM_CCOEFF_NORMED': cv2.TM_CCOEFF_NORMED,
            'TM_CCORR': cv2.TM_CCORR,
            'TM_CCORR_NORMED': cv2.TM_CCORR_NORMED,
            'TM_SQDIFF': cv2.TM_SQDIFF,
            'TM_SQDIFF_NORMED': cv2.TM_SQDIFF_NORMED
        }
    
    def add_template(self, name: str, template: np.ndarray, method: str = 'TM_CCOEFF_NORMED'):
        """Add template for matching"""
        if template is None or template.size == 0:
            vision_logger.warning(f"Template {name} is empty or None")
            return
        
        self.templates[name] = {
            'template': template,
            'method': self.matching_methods.get(method, cv2.TM_CCOEFF_NORMED)
        }
        vision_logger.info(f"Added template: {name}")
    
    def add_template_from_file(self, name: str, file_path: str, method: str = 'TM_CCOEFF_NORMED'):
        """Add template from file"""
        try:
            template = cv2.imread(file_path, cv2.IMREAD_COLOR)
            if template is not None:
                self.add_template(name, template, method)
            else:
                vision_logger.error(f"Failed to load template from {file_path}")
        except Exception as e:
            vision_logger.error(f"Error loading template {name}: {e}")
    
    def match_template(
        self,
        image: np.ndarray,
        template_name: str,
        threshold: float = 0.8,
        scale_range: Tuple[float, float] = (0.8, 1.2),
        scale_steps: int = 5
    ) -> List[TemplateMatchResult]:
        """
        Match template in image with scaling and multiple methods.
        
        Args:
            image: Input image (BGR format)
            template_name: Name of template to match
            threshold: Confidence threshold
            scale_range: Range of scaling factors to try
            scale_steps: Number of scaling steps
            
        Returns:
            List[TemplateMatchResult]: List of match results
        """
        if image is None or image.size == 0:
            raise VisionError("Input image is empty or None", "Template Matching")
        
        if template_name not in self.templates:
            raise VisionError(f"Template {template_name} not found", "Template Matching")
        
        template_info = self.templates[template_name]
        template = template_info['template']
        method = template_info['method']
        
        results = []
        
        try:
            # Try different scales
            for scale in np.linspace(scale_range[0], scale_range[1], scale_steps):
                if scale < 0.1 or scale > 10:
                    continue
                
                # Scale template
                scaled_template = cv2.resize(template, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                
                if scaled_template.size == 0:
                    continue
                
                # Match template
                result = cv2.matchTemplate(image, scaled_template, method)
                
                # Find best matches
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                # Check different methods have different value ranges
                if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
                    # For SQDIFF methods, lower values are better
                    if min_val < threshold:
                        h, w = scaled_template.shape[:2]
                        top_left = min_loc
                        bottom_right = (top_left[0] + w, top_left[1] + h)
                        
                        match_result = TemplateMatchResult(
                            max_val=min_val,
                            max_loc=top_left,
                            result=result,
                            threshold=threshold
                        )
                        results.append(match_result)
                else:
                    # For other methods, higher values are better
                    if max_val > threshold:
                        h, w = scaled_template.shape[:2]
                        top_left = max_loc
                        bottom_right = (top_left[0] + w, top_left[1] + h)
                        
                        match_result = TemplateMatchResult(
                            max_val=max_val,
                            max_loc=top_left,
                            result=result,
                            threshold=threshold
                        )
                        results.append(match_result)
            
            # Sort by confidence (highest first)
            results.sort(key=lambda x: x.max_val, reverse=method not in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED])
            
            if self.debug_mode:
                self._debug_visualization(image, results, template_name)
            
            return results
            
        except Exception as e:
            raise VisionError(f"Template matching failed: {e}", "Template Matching", original_exception=e)
    
    def _debug_visualization(self, image: np.ndarray, results: List[TemplateMatchResult], template_name: str):
        """Create debug visualization of template matching"""
        if not self.debug_mode:
            return
        
        debug_image = image.copy()
        
        for i, result in enumerate(results[:5]):  # Show top 5 matches
            if result.max_loc:
                h, w = 0, 0
                if result.result is not None:
                    h, w = result.result.shape[:2]
                
                top_left = result.max_loc
                bottom_right = (top_left[0] + w, top_left[1] + h)
                
                # Draw rectangle
                color = (0, 255, 0)  # Green
                cv2.rectangle(debug_image, top_left, bottom_right, color, 2)
                
                # Draw confidence
                cv2.putText(
                    debug_image, f"{result.max_val:.2f}",
                    (top_left[0], top_left[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
                )
        
        cv2.imwrite(f"debug_template_{template_name}_{int(time.time())}.png", debug_image)
        vision_logger.info(f"Template matching debug visualization saved for {template_name}")

class ColorAnalyzer:
    """Advanced color analysis with histogram and dominant color extraction"""
    
    def __init__(self, debug_mode: bool = False):
        self.debug_mode = debug_mode
    
    def analyze_colors(
        self,
        image: np.ndarray,
        num_colors: int = 3,
        min_saturation: float = 30,
        min_value: float = 30
    ) -> ColorAnalysisResult:
        """
        Analyze colors in image and extract dominant colors.
        
        Args:
            image: Input image (BGR format)
            num_colors: Number of dominant colors to extract
            min_saturation: Minimum saturation threshold
            min_value: Minimum value threshold
            
        Returns:
            ColorAnalysisResult: Color analysis results
        """
        if image is None or image.size == 0:
            raise VisionError("Input image is empty or None", "Color Analysis")
        
        try:
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Create mask for saturated and bright colors
            h, s, v = cv2.split(hsv)
            mask = (s > min_saturation) & (v > min_value)
            
            # Calculate color histogram
            hist = cv2.calcHist([h], [0], mask, [180], [0, 180])
            cv2.normalize(hist, hist, 0, 255, cv2.NORM_MINMAX)
            
            # Find dominant colors
            dominant_colors = []
            for i in range(num_colors):
                max_val = np.max(hist)
                if max_val > 0:
                    idx = np.argmax(hist)
                    hue = idx * 2  # Each bin represents 2 degrees
                    
                    # Convert hue to RGB
                    rgb = self._hsv_to_rgb(hue, 255, 255)
                    dominant_colors.append(rgb)
                    
                    # Set this bin to zero to find next dominant color
                    hist[idx] = 0
            
            # Calculate average color
            avg_color = np.mean(image, axis=(0, 1))
            
            # Calculate color variance
            color_variance = np.var(image / 255.0)
            
            result = ColorAnalysisResult(
                dominant_colors=dominant_colors,
                average_color=tuple(avg_color.astype(int)),
                color_variance=color_variance
            )
            
            if self.debug_mode:
                self._debug_visualization(image, result)
            
            return result
            
        except Exception as e:
            raise VisionError(f"Color analysis failed: {e}", "Color Analysis", original_exception=e)
    
    def _hsv_to_rgb(self, h: int, s: int, v: int) -> Tuple[int, int, int]:
        """Convert HSV to RGB"""
        h = h / 2  # Convert to 0-180 range
        s = s / 255.0
        v = v / 255.0
        
        c = v * s
        x = c * (1 - abs((h / 60) % 2 - 1))
        m = v - c
        
        if h < 60:
            r, g, b = c, x, 0
        elif h < 120:
            r, g, b = x, c, 0
        elif h < 180:
            r, g, b = 0, c, x
        elif h < 240:
            r, g, b = 0, x, c
        elif h < 300:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
        
        r, g, b = (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
        return (r, g, b)
    
    def _debug_visualization(self, image: np.ndarray, result: ColorAnalysisResult):
        """Create debug visualization of color analysis"""
        if not self.debug_mode:
            return
        
        debug_image = image.copy()
        
        # Draw dominant colors
        color_size = 50
        for i, color in enumerate(result.dominant_colors):
            x = 10 + i * (color_size + 10)
            y = 10
            cv2.rectangle(debug_image, (x, y), (x + color_size, y + color_size), color, -1)
            cv2.putText(
                debug_image, f"Color {i+1}",
                (x, y + color_size + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
            )
        
        # Draw average color
        avg_color = result.average_color
        x = 10
        y = 10 + color_size + 30
        cv2.rectangle(debug_image, (x, y), (x + color_size, y + color_size), avg_color, -1)
        cv2.putText(
            debug_image, "Average",
            (x, y + color_size + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
        )
        
        cv2.imwrite(f"debug_colors_{int(time.time())}.png", debug_image)
        vision_logger.info("Color analysis debug visualization saved")

class VisionEngine:
    """
    Main computer vision engine that orchestrates all vision operations.
    
    This class provides a unified interface to all vision capabilities including:
    - Element detection with multiple methods
    - OCR text extraction
    - Template matching
    - Color analysis
    - Screen analysis
    - Visual state tracking
    - Performance optimization
    """
    
    def __init__(
        self,
        min_confidence: float = 0.7,
        debug_mode: bool = False,
        max_workers: int = 2
    ):
        self.min_confidence = min_confidence
        self.debug_mode = debug_mode
        self.max_workers = max_workers
        
        # Initialize component engines
        self.element_detector = ElementDetector(min_confidence, debug_mode)
        self.ocr_processor = OCRProcessor('eng', 6, debug_mode)
        self.template_matcher = TemplateMatcher(debug_mode)
        self.color_analyzer = ColorAnalyzer(debug_mode)
        
        # Performance optimization
        self._cache = {}
        self._cache_lock = threading.RLock()
        
        # Task execution
        self.task_executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
    
    def detect_elements(
        self,
        image: np.ndarray,
        method: DetectionMethod = DetectionMethod.CONTOUR_BASED,
        element_type: Optional[str] = None,
        min_area: int = 100,
        max_area: int = 10000,
        region: Optional[Tuple[int, int, int, int]] = None,
        preprocess: bool = True
    ) -> List[DetectionResult]:
        """
        Detect interactive elements in image.
        
        Args:
            image: Input image (BGR format)
            method: Detection method to use
            element_type: Specific element type to detect
            min_area: Minimum area threshold
            max_area: Maximum area threshold
            region: Region of interest (x, y, w, h)
            preprocess: Apply preprocessing
            
        Returns:
            List[DetectionResult]: List of detected elements
        """
        cache_key = self._generate_cache_key(
            "detect_elements", image.shape, method, element_type, min_area, max_area, region, preprocess
        )
        
        with self._cache_lock:
            if cache_key in self._cache:
                return self._cache[cache_key]
        
        try:
            # Extract region of interest if specified
            if region:
                x, y, w, h = region
                image = image[y:y+h, x:x+w]
            
            results = self.element_detector.detect_elements(
                image, method, element_type, min_area, max_area
            )
            
            # Filter by confidence
            results = [r for r in results if r.confidence >= self.min_confidence]
            
            with self._cache_lock:
                if len(self._cache) < 100:  # Cache size limit
                    self._cache[cache_key] = results
            
            return results
            
        except Exception as e:
            raise VisionError(f"Element detection failed: {e}", "Vision Engine", original_exception=e)
    
    def extract_text(
        self,
        image: np.ndarray,
        preprocess: bool = True,
        region: Optional[Tuple[int, int, int, int]] = None,
        psm: Optional[int] = None,
        language: Optional[str] = None
    ) -> List[OCRResult]:
        """
        Extract text from image using OCR.
        
        Args:
            image: Input image (BGR format)
            preprocess: Apply preprocessing
            region: Region of interest (x, y, w, h)
            psm: Page segmentation mode
            language: OCR language
            
        Returns:
            List[OCRResult]: List of OCR results
        """
        cache_key = self._generate_cache_key(
            "extract_text", image.shape, preprocess, region, psm, language
        )
        
        with self._cache_lock:
            if cache_key in self._cache:
                return self._cache[cache_key]
        
        try:
            results = self.ocr_processor.extract_text(
                image, preprocess, region, psm, language
            )
            
            with self._cache_lock:
                if len(self._cache) < 100:  # Cache size limit
                    self._cache[cache_key] = results
            
            return results
            
        except Exception as e:
            raise VisionError(f"Text extraction failed: {e}", "Vision Engine", original_exception=e)
    
    def match_template(
        self,
        image: np.ndarray,
        template_name: str,
        threshold: float = 0.8,
        region: Optional[Tuple[int, int, int, int]] = None
    ) -> List[TemplateMatchResult]:
        """
        Match template in image.
        
        Args:
            image: Input image (BGR format)
            template_name: Name of template to match
            threshold: Confidence threshold
            region: Region of interest (x, y, w, h)
            
        Returns:
            List[TemplateMatchResult]: List of match results
        """
        cache_key = self._generate_cache_key(
            "match_template", image.shape, template_name, threshold, region
        )
        
        with self._cache_lock:
            if cache_key in self._cache:
                return self._cache[cache_key]
        
        try:
            # Extract region of interest if specified
            if region:
                x, y, w, h = region
                image = image[y:y+h, x:x+w]
            
            results = self.template_matcher.match_template(
                image, template_name, threshold
            )
            
            with self._cache_lock:
                if len(self._cache) < 100:  # Cache size limit
                    self._cache[cache_key] = results
            
            return results
            
        except Exception as e:
            raise VisionError(f"Template matching failed: {e}", "Vision Engine", original_exception=e)
    
    def analyze_colors(
        self,
        image: np.ndarray,
        region: Optional[Tuple[int, int, int, int]] = None,
        num_colors: int = 3
    ) -> ColorAnalysisResult:
        """
        Analyze colors in image.
        
        Args:
            image: Input image (BGR format)
            region: Region of interest (x, y, w, h)
            num_colors: Number of dominant colors to extract
            
        Returns:
            ColorAnalysisResult: Color analysis results
        """
        cache_key = self._generate_cache_key(
            "analyze_colors", image.shape, region, num_colors
        )
        
        with self._cache_lock:
            if cache_key in self._cache:
                return self._cache[cache_key]
        
        try:
            # Extract region of interest if specified
            if region:
                x, y, w, h = region
                image = image[y:y+h, x:x+w]
            
            result = self.color_analyzer.analyze_colors(image, num_colors)
            
            with self._cache_lock:
                if len(self._cache) < 100:  # Cache size limit
                    self._cache[cache_key] = result
            
            return result
            
        except Exception as e:
            raise VisionError(f"Color analysis failed: {e}", "Vision Engine", original_exception=e)
    
    def add_template(self, name: str, template: np.ndarray, method: str = 'TM_CCOEFF_NORMED'):
        """Add template for matching"""
        self.template_matcher.add_template(name, template, method)
    
    def add_color_range(self, name: str, lower: Tuple[int, int, int], upper: Tuple[int, int, int]):
        """Add color range for detection"""
        self.element_detector.add_color_range(name, lower, upper)
    
    def add_cascade_classifier(self, name: str, cascade_path: str):
        """Add Haar cascade classifier"""
        self.element_detector.add_cascade_classifier(name, cascade_path)
    
    def _generate_cache_key(self, operation: str, *args) -> str:
        """Generate cache key for vision operations"""
        import hashlib
        key_data = f"{operation}:{':'.join(str(arg) for arg in args)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def clear_cache(self):
        """Clear vision cache"""
        with self._cache_lock:
            self._cache.clear()
        vision_logger.info("Vision cache cleared")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get vision engine performance metrics"""
        return {
            "cache_size": len(self._cache),
            "cache_hits": sum(1 for result in self._cache.values() if result),
            "cache_misses": 0,  # Not tracked in this implementation
            "operations_executed": 0,  # Not tracked in this implementation
            "last_operation": None  # Not tracked in this implementation
        }
    
    def shutdown(self):
        """Shutdown vision engine"""
        self.task_executor.shutdown()
        vision_logger.info("Vision engine shutdown complete")

# Global vision engine instance
global_vision_engine = VisionEngine()

def get_vision_engine() -> VisionEngine:
    """Get the global vision engine instance"""
    return global_vision_engine

def create_vision_engine(**kwargs) -> VisionEngine:
    """Create a new vision engine instance"""
    return VisionEngine(**kwargs)