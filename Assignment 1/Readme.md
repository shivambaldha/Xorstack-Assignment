# Assignment 1: Prompt Engineering – Invoice Data Extraction

## 📌 Overview

This assignment focuses on **prompt engineering** for extracting structured data from invoices using an **OpenAI model**. The goal is to design a robust prompt that accurately extracts invoice information and returns it in a **well-structured JSON format**, while gracefully handling edge cases such as missing fields or varying invoice layouts.

---

## 🎯 Objective

* Design a prompt that extracts key invoice data
* Return the extracted data strictly in **JSON format**
* Ensure reliability across different invoice templates (PDF / image)
* Handle edge cases such as:

  * Missing values
  * Different invoice formats
  * Optional fields

---

## 📂 Project Structure

```text
└── Assignment 1
    ├── app
    │   ├── main_v2.py        # Application entry point for invoice processing
    │   └── prompt.py         # Prompt definition for invoice data extraction
    ├── src
    │   ├── download-free-invoice-template-in-pdf.pdf
    │   ├── download-free-invoice-template-in-pdf.png
    │   └── invoice-airpod.pdf
    ├── .env                  # Environment variables (API keys, config)
    ├── main.ipynb            # Notebook for experimentation and testing
    └── requirements.txt      # Python dependencies
```

---

## 🧠 Prompt Engineering Approach

The prompt is designed to:

* Clearly define the **expected JSON schema**
* Instruct the model to **avoid hallucination**
* Normalize values (dates, currency, totals)
* Return `null` for missing or unavailable fields
* Ensure consistent key naming across invoices

### Example Fields Extracted

* Invoice number
* Invoice date
* Vendor name
* Customer name
* Line items (description, quantity, unit price, total)
* Subtotal
* Tax
* Total amount
* Currency

---

## 🛠️ Implementation Details

### `prompt.py`

* Contains the core prompt used for invoice data extraction
* Enforces strict JSON-only output
* Includes instructions for edge case handling

### `main_v2.py`

* Loads invoice files
* Sends invoice content to the OpenAI model
* Parses and validates the JSON response
* Handles model output errors gracefully

### `main.ipynb`

* Used for prompt testing and iteration
* Allows quick validation against multiple invoice samples

---

## ⚙️ Setup Instructions

1. **Clone the repository**

2. **Create a virtual environment (optional but recommended)**

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   * Create a `.env` file
   * Add your OpenAI API key:

     ```env
     APIKEY=your_api_key_here
     ```

---

## ✅ Evaluation Criteria Alignment

This solution is designed to meet the evaluation criteria as follows:

* **Accuracy**
  Extracts correct and relevant invoice data across multiple formats.

* **Output Format Correctness**
  Enforces valid, consistent JSON output with no extra text.

* **Edge Case Handling**

  * Missing fields return `null`
  * Unclear values are not guessed
  * Handles different invoice layouts and file types


