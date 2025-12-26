import os
import cv2
import numpy as np
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QFileDialog, QMessageBox, 
                             QGroupBox, QApplication)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# from report_engine import predict_image, generate_report

# --- Dummy functions to bypass AI model for now ---
def predict_image(image_path):
    """Simulate a prediction without loading a model."""
    import random
    classes = ["Normal", "Pneumonia", "COVID-19", "Tuberculosis"]
    class_name = random.choice(classes)
    confidence = round(random.uniform(0.75, 0.99), 4)
    return class_name, confidence

def generate_report(patient_id, diagnosis, confidence, findings, recommendations, filename):
    """Simulate report generation without using reportlab."""
    with open(filename, 'w') as f:
        f.write(f"Simulated report for {patient_id}\n")
        f.write(f"Diagnosis: {diagnosis}\nConfidence: {confidence:.2%}\n")
        f.write(f"Findings: {findings}\nRecommendations: {recommendations}\n")


class MainWindow(QMainWindow):
    """
    The main application window for the Chest X-Ray Analysis system.
    Provides a professional interface for uploading, analyzing, and
    generating reports for chest X-ray images.
    """
    
    def __init__(self):
        super().__init__()  # runs the constructor of QMainWindow
        self.current_image_path = None  # Path to the currently loaded image
        self.prediction_result = None   # Will store (class_name, confidence)
        self.init_ui()  # Initialize the user interface
        self.load_styles()  # Apply professional styling

    def init_ui(self):
        """Sets up all the UI components of the main window."""
        self.setWindowTitle("AI-Powered Chest X-Ray Analysis System")
        self.setMinimumSize(1000, 700)  # Set a minimum window size

        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)  # Space between widgets
        main_layout.setContentsMargins(20, 20, 20, 20)  # Margins around the layout

        # --- Title Label ---
        title_label = QLabel("Chest X-Ray Analysis System")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin: 10px;")
        main_layout.addWidget(title_label)

        # --- Image Upload Section ---
        upload_group = QGroupBox("Image Upload")
        upload_layout = QVBoxLayout()
        
        self.upload_btn = QPushButton("Select Chest X-Ray Image")
        self.upload_btn.clicked.connect(self.upload_image)
        self.upload_btn.setObjectName("upload_btn")  # For CSS styling
        upload_layout.addWidget(self.upload_btn)

        upload_group.setLayout(upload_layout)
        main_layout.addWidget(upload_group)

        # --- Image Display Section ---
        display_group = QGroupBox("X-Ray Preview")
        display_layout = QVBoxLayout()
        
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(400, 300)
        self.image_label.setStyleSheet("""
            border: 2px dashed #bdc3c7; 
            background-color: #ffffff; 
            border-radius: 4px;
            color: #7f8c8d;
        """)
        self.image_label.setText("No image selected\n\nClick 'Select Image' to begin")
        self.image_label.setWordWrap(True)
        display_layout.addWidget(self.image_label)
        
        display_group.setLayout(display_layout)
        main_layout.addWidget(display_group)

        # --- Analysis Controls Section ---
        controls_group = QGroupBox("Analysis")
        controls_layout = QHBoxLayout()
        
        self.analyze_btn = QPushButton("Analyze Image")
        self.analyze_btn.clicked.connect(self.analyze_image)
        self.analyze_btn.setEnabled(False)  # Disabled until an image is loaded
        self.analyze_btn.setObjectName("analyze_btn")  # For CSS styling
        controls_layout.addWidget(self.analyze_btn)
        
        self.report_btn = QPushButton("Generate PDF Report")
        self.report_btn.clicked.connect(self.generate_report)
        self.report_btn.setEnabled(False)  # Disabled until an analysis is done
        self.report_btn.setObjectName("report_btn")  # For CSS styling
        controls_layout.addWidget(self.report_btn)
        
        controls_group.setLayout(controls_layout)
        main_layout.addWidget(controls_group)

        # --- Results Display Section ---
        results_group = QGroupBox("Analysis Results")
        results_layout = QVBoxLayout()
        
        self.result_label = QLabel("Result: Please upload and analyze an image.")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setStyleSheet("""
            background-color: #ecf0f1; 
            border-radius: 6px; 
            padding: 15px;
            font-size: 12pt;
        """)
        results_layout.addWidget(self.result_label)
        
        results_group.setLayout(results_layout)
        main_layout.addWidget(results_group)

        # --- Status Bar ---
        self.statusBar().showMessage("Ready to analyze chest X-ray images")

        # --- Add a stretchable space at the bottom to push everything up ---
        main_layout.addStretch(1)

    def load_styles(self):
        """Loads and applies the CSS stylesheet for a professional look."""
        try:
            style_path = os.path.join(os.path.dirname(__file__), 'resources', 'styles', 'style.qss')
            with open(style_path, 'r') as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            # Fallback to basic styling if the file is not found
            self.setStyleSheet("""
                QMainWindow { 
                    background-color: #f0f0f0; 
                    font-family: 'Segoe UI';
                }
                QGroupBox { 
                    font-weight: bold; 
                    font-size: 11pt;
                    border: 2px solid #cccccc;
                    border-radius: 6px;
                    margin-top: 1ex;
                    padding-top: 10px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top center;
                    padding: 0 5px;
                }
                QPushButton { 
                    padding: 10px; 
                    border-radius: 6px;
                    background-color: #007acc;
                    color: white;
                    font-weight: bold;
                    font-size: 11pt;
                    min-width: 120px;
                }
                QPushButton:hover { 
                    background-color: #005a9e; 
                }
                QPushButton:disabled { 
                    background-color: #cccccc; 
                    color: #666666;
                }
                QLabel {
                    font-size: 11pt;
                }
            """)

    def upload_image(self):
        """Opens a file dialog to select an image and displays it."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Chest X-Ray Image", 
            "", 
            "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            try:
                self.current_image_path = file_path
                # Load and display the image
                pixmap = QPixmap(file_path)
                if pixmap.isNull():
                    raise ValueError("Failed to load image file")
                
                # Scale the image to fit the label while keeping aspect ratio
                scaled_pixmap = pixmap.scaled(
                    self.image_label.width() - 20, 
                    self.image_label.height() - 20,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.image_label.setPixmap(scaled_pixmap)
                self.analyze_btn.setEnabled(True)  # Enable the analyze button
                self.reset_results()  # Clear previous results
                self.statusBar().showMessage(f"Loaded: {os.path.basename(file_path)}")
                
            except Exception as e:
                QMessageBox.warning(self, "Load Error", 
                                  f"Could not load the image:\n{str(e)}")
                self.current_image_path = None

    def analyze_image(self):
        if not self.current_image_path:
            QMessageBox.warning(self, "No Image", "Please select an image first.")
            return
        
        try:
            self.analyze_btn.setEnabled(False)
            self.analyze_btn.setText("Analyzing...")
            self.statusBar().showMessage("Analyzing image...")

            # --- Use real prediction ---
            class_name, confidence = predict_image(self.current_image_path)
            self.prediction_result = (class_name, confidence)
            self.display_results(class_name, confidence)

            self.report_btn.setEnabled(True)
            self.statusBar().showMessage("Analysis complete")
            
        except Exception as e:
            QMessageBox.critical(self, "Analysis Error", f"{str(e)}")
            self.statusBar().showMessage("Analysis failed")
        finally:
            self.analyze_btn.setEnabled(True)
            self.analyze_btn.setText("Analyze Image")


    def simulate_prediction(self):
        """Simulates prediction for testing - REMOVE WHEN TEAM FUNCTIONS ARE READY"""
        # Simulate some processing time
        import time
        time.sleep(2)
        
        # Simulate a prediction result
        import random
        classes = ["Normal", "Pneumonia", "COVID-19", "Tuberculosis"]
        class_name = random.choice(classes)
        confidence = round(random.uniform(0.75, 0.99), 4)
        
        return class_name, confidence

    def display_results(self, class_name, confidence):
        """Displays the analysis results in the UI."""
        color = "#27ae60" if class_name == "Normal" else "#e74c3c"
        
        result_text = f"""
        <div style='text-align: center;'>
            <h3 style='color: {color};'>Diagnosis: {class_name}</h3>
            <p><b>Confidence:</b> {confidence:.2%}</p>
            <p><b>Status:</b> {'No significant findings' if class_name == 'Normal' else 'Abnormality detected'}</p>
        </div>
        """
        self.result_label.setText(result_text)

    def generate_report(self):
        if not self.prediction_result:
            QMessageBox.warning(self, "No Analysis", "Please analyze an image first.")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save PDF Report",
            f"chest_xray_report_{os.path.basename(self.current_image_path)}.pdf",
            "PDF Files (*.pdf)"
        )

        if file_path:
            class_name, confidence = self.prediction_result
            findings = f"Chest X-ray classified as {class_name}."
            recommendations = "Recommend clinical correlation and further testing."
            
            # Call actual report function
            generate_report(
                patient_id=os.path.basename(self.current_image_path),
                diagnosis=class_name,
                confidence=confidence,
                findings=findings,
                recommendations=recommendations,
                filename=file_path
            )
            
            QMessageBox.information(self, "Success", f"Report saved:\n{file_path}")
            self.statusBar().showMessage("Report generated successfully")

    def simulate_report_generation(self, file_path):
        """Simulates report generation for testing - REMOVE WHEN TEAM FUNCTIONS ARE READY"""
        import time
        time.sleep(1)  # Simulate processing time
        # Create an empty file to simulate report creation
        with open(file_path, 'w') as f:
            f.write("PDF report would be generated here by team function")

    def preprocess_image(self, image_path):
        """
        Preprocesses the image for the model. 
        This is a placeholder - your AI team should provide the exact logic.
        """
        try:
            # Read and preprocess the image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Could not read image file")
            
            # Convert BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Resize to model's expected input size (adjust as needed)
            image = cv2.resize(image, (224, 224))
            
            # Normalize pixel values to [0, 1]
            image = image.astype('float32') / 255.0
            
            # Add batch dimension
            return np.expand_dims(image, axis=0)
            
        except Exception as e:
            raise Exception(f"Image preprocessing failed: {str(e)}")

    def reset_results(self):
        """Resets the results when a new image is loaded."""
        self.prediction_result = None
        self.result_label.setText("Result: Please analyze the image.")
        self.report_btn.setEnabled(False)
        self.statusBar().showMessage("Image loaded - ready for analysis")

    def resizeEvent(self, event):
        """Handles window resize events to properly scale the image."""
        super().resizeEvent(event)
        if self.current_image_path and hasattr(self, 'image_label'):
            pixmap = QPixmap(self.current_image_path)
            scaled_pixmap = pixmap.scaled(
                self.image_label.width() - 20,
                self.image_label.height() - 20,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)

if __name__ == "__main__":
    # For testing the window independently
    import sys
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())