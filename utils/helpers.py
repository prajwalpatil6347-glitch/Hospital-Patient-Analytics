import io
import qrcode
import barcode
from barcode.writer import ImageWriter
from PIL import Image

def generate_qr_code(text_data: str) -> bytes:
    """Generate QR code image bytes for patient summary card."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=8,
        border=2,
    )
    qr.add_data(text_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()

def generate_barcode(barcode_data: str) -> bytes:
    """Generate Code128 barcode image bytes for pharmacy inventory."""
    CODE128 = barcode.get_barcode_class('code128')
    rv = io.BytesIO()
    CODE128(barcode_data, writer=ImageWriter()).write(rv)
    rv.seek(0)
    return rv.getvalue()

def get_ai_chatbot_response(user_query: str) -> str:
    """Rule-based clinical & hospital assistant chatbot engine."""
    query = user_query.lower()

    if any(k in query for k in ["fever", "temperature", "cold", "flu"]):
        return "🤒 **Symptom Guidance (Fever/Flu):**\n- Rest and maintain hydration.\n- Monitor body temperature.\n- If fever exceeds 102°F (38.9°C) or lasts over 3 days, please schedule an appointment with General Medicine immediately."
    
    elif any(k in query for k in ["chest pain", "heart", "shortness of breath"]):
        return "🚨 **EMERGENCY WARNING:**\nChest pain or severe shortness of breath requires immediate emergency care! Please call Emergency Response (+1-555-0101) or visit our ER immediately."

    elif any(k in query for k in ["timing", "hours", "open", "visiting"]):
        return "⏰ **Hospital Operating Hours:**\n- **Emergency & ICU:** 24/7 Open\n- **OPD Consultations:** Mon - Sat, 08:00 AM - 08:00 PM\n- **Pharmacy & Lab:** 24/7 Open"

    elif any(k in query for k in ["insurance", "claim", "coverage"]):
        return "💳 **Insurance & Billing:**\nWe accept BlueCross, Aetna, UnitedHealth, Cigna, and Medicare. Please visit the Billing Desk on Floor 1 with your Policy Number."

    elif any(k in query for k in ["appointment", "book", "doctor"]):
        return "📅 **Booking Info:**\nYou can book appointments directly via the **Appointments** page in this dashboard or call our Reception at +1-555-0100."

    else:
        return "ℹ️ **AI Health Assistant:**\nI am your automated hospital guide. For specific medical diagnoses, please consult our registered doctors. You can ask me about symptoms, visiting hours, emergency services, or insurance coverage."
