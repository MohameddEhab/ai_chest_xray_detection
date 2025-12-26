from keras.models import load_model
from keras.preprocessing import image
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import numpy as np
from datetime import datetime
import os

# -------------------------
# Load the model once
# -------------------------
MODEL_PATH = os.path.join("model", "trained_models", "improved_cnn_model_fixed.keras")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")

# Load the Keras 3–compatible model
model = load_model(MODEL_PATH, compile=False)

# Define class names
class_names = ["Normal", "Pneumonia"]

# -------------------------
# Prediction Function
# -------------------------
def predict_image(img_path, img_size=224):
    if not os.path.exists(img_path):
        raise FileNotFoundError(f"Image file not found at: {img_path}")

    # Load and preprocess image
    img = image.load_img(img_path, target_size=(img_size, img_size), color_mode="rgb")
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    # Predict
    preds = model.predict(img_array)
    class_index = np.argmax(preds)
    confidence = float(np.max(preds))
    diagnosis = class_names[class_index]

    return diagnosis, confidence

# -------------------------
# PDF Report Generation
# -------------------------
def generate_report(patient_id, diagnosis, confidence, findings, recommendations=None, filename="report.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Automated Medical Report", styles['Title']))
    story.append(Spacer(1, 20))
    story.append(Paragraph(f"<b>Patient ID:</b> {patient_id}", styles['Normal']))
    story.append(Paragraph(f"<b>Date of Analysis:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Diagnosis:</b> {diagnosis}", styles['Normal']))
    story.append(Paragraph(f"<b>Confidence Score:</b> {confidence*100:.2f}%", styles['Normal']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>Findings:</b> {findings}", styles['Normal']))

    if recommendations:
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"<b>Recommendations:</b> {recommendations}", styles['Normal']))

    doc.build(story)
