import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

from app.prompt import PROMPT

load_dotenv()  # Loads from .env file

key = os.getenv("APIKEY")

client = OpenAI(api_key=key)

def extract_invoice_key_values(invoice_file, custom_prompt=None):
    """
    Extract key-value pairs from invoice using OpenAI GPT-4o.

    Parameters:
    - invoice_file: Path to the invoice file
    - custom_prompt: Optional custom prompt to use instead of the default prompt

    Returns:
    - Extracted data in JSON format
    """
    # Upload the file
    file = client.files.create(file=open(invoice_file, "rb"), purpose="user_data")

    # Define the structured prompt - use custom prompt if provided
    structured_prompt = custom_prompt if custom_prompt else PROMPT

    # Run the model with the file and prompt
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "file",
                        "file": {
                            "file_id": file.id,
                        },
                    },
                    {
                        "type": "text",
                        "text": structured_prompt,
                    },
                ],
            }
        ],
    )

    # Extract the result
    extracted_data = completion.choices[0].message.content

    # Clean up - delete the file to free up space
    try:
        client.files.delete(file.id)
    except Exception as e:
        print(f"Warning: Could not delete temporary file {file.id}: {str(e)}")

    return extracted_data


def clean_json_content(content):
    """
    Cleans and processes JSON content that might be wrapped in code blocks or have other formatting.

    Args:
        content (str): The JSON string, potentially wrapped in markdown code blocks

    Returns:
        dict: The parsed JSON content as a Python dictionary

    Raises:
        json.JSONDecodeError: If the content cannot be parsed as valid JSON
        ValueError: If the content is empty after cleaning
    """
    if not content:
        raise ValueError("Empty content provided")

    # Strip whitespace
    content = content.strip()

    # Handle various code block formats
    if re.search(r"^```\s*(?:json)?\s*", content, re.IGNORECASE):
        # Extract content between code block markers
        pattern = r"```(?:\w*)?\s*([\s\S]*?)```"
        match = re.search(pattern, content)
        if match:
            content = match.group(1).strip()

    # Handle content with only backticks (no language specified)
    if content.startswith("`") and content.endswith("`"):
        content = content[1:-1].strip()

    # If empty after cleaning, raise error
    if not content:
        raise ValueError("No valid content found after cleaning")

    try:
        # Parse the JSON
        parsed_data = json.loads(content)
        return parsed_data
    except json.JSONDecodeError as e:
        # Provide more context with the error
        error_msg = f"Failed to parse JSON: {str(e)}"
        # Include a snippet of the problematic content in the error
        snippet_length = min(50, len(content))
        error_msg += f" (Content starts with: {content[:snippet_length]}...)"
        raise json.JSONDecodeError(error_msg, e.doc, e.pos)


def convert_image_to_pdf(image_path):
    try:
        # Load the image
        image = Image.open(image_path)

        # Convert to RGB if image is in mode that PDF doesn't support (like RGBA or P)
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # Generate output PDF path
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        pdf_path = os.path.join(os.path.dirname(image_path), base_name + ".pdf")

        # Save image as PDF
        image.save(pdf_path, "PDF", resolution=100.0)

        return pdf_path
    except Exception as e:
        print(f"Error converting image to PDF: {e}")
        return None


# Example usage:
# pdf_path = convert_image_to_pdf("path/to/your/image.png")
# print(f"PDF saved at: {pdf_path}")
