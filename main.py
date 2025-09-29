import pytesseract
from PIL import Image
import re
import json
import phonenumbers
import time
from google import genai

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

client = genai.Client(api_key="AIzaSyB8rOQ7z0MDolhXm8hTRByIjXtWJPcEZzI")  # replace or inject securely


def process_single_card(img_file):
    """
    Process a single business card image and return a dict of details.
    """
    img = Image.open(img_file)

    # OCR
    text = pytesseract.image_to_string(img)

    # LLM extraction
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Extract business card details from this text and return JSON with keys: \
        ['name', 'job_title', 'company', 'email', 'phone_numbers', 'city', 'country']. \
        No additional text. Text: {text}"
    )

    details = response.text

    # Clean JSON output
    clean_details = re.sub(r"^```json|```$", "", details.strip(), flags=re.MULTILINE).strip()
    try:
        details_json = json.loads(clean_details)
    except json.JSONDecodeError:
        details_json = {
            "name": "",
            "job_title": "",
            "company": "",
            "email": "",
            "phone_numbers": "",
            "city": "",
            "country": "",
        }

    # Validate email
    if details_json.get("email"):
        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", details_json["email"])
        details_json["email"] = emails[0] if emails else ""

    # Validate phone numbers
    valid_numbers = []
    if details_json.get("phone_numbers"):
        phone_candidates = details_json["phone_numbers"]
        if isinstance(phone_candidates, str):
            phone_candidates = [phone_candidates]

        for raw in phone_candidates:
            try:
                num = phonenumbers.parse(raw.strip(), "KE")  # default region
                if phonenumbers.is_valid_number(num):
                    valid_numbers.append(phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164))
            except:
                continue
    details_json["phone_numbers"] = ", ".join(valid_numbers)

    # Extract phone country code
    if valid_numbers:
        # Take first valid number’s country code
        num = phonenumbers.parse(valid_numbers[0])
        details_json["phone_country_code"] = f"+{num.country_code}"
    else:
        # fallback to country field if provided
        details_json["phone_country_code"] = details_json.get("country", "")

    # Attach filename
    details_json["filename"] = img_file.name

    return details_json


def process_business_cards(image_files):
    """
    Takes a list of image files, processes each one, and returns a list of dicts.
    """
    results = []
    for img_file in image_files:
        try:
            result = process_single_card(img_file)
            results.append(result)
            time.sleep(1.5)  # delay to avoid rate limits
        except Exception as e:
            results.append({"filename": img_file.name, "error": str(e)})
    return results
