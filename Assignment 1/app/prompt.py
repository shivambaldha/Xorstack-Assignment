PROMPT = """ You are an expert in extracting structured data from Indian invoices of any format or layout. Your task is to analyze the given PDF invoice and return a clean, structured JSON containing only the specified fields.

        # Step 1: Invoice Understanding
        - Analyze the layout and identify relationships between vendor, buyer, and invoice components.
        - For extracting line items, detect distinct items based on item codes, serial numbers, or visual grouping — not simply the number of rows.
        - Eliminate any duplicate entries at the item level.
        - Do not return any additional values or fields; only return the fields mentioned below.

        # Step 2: Extract the Following 28 Fields
        Return the following fields. If any field is missing or unclear, use `null`.

        ### **Invoice-Level Fields**
        Here is your rewritten list of fields in the structured format you requested:

            #### `invoice_number`
            * **Rule:** Unique number on invoice or unique number in bills or similar values
            * **Sample Example:** ADID13432, 232434, 232SAD

            #### `invoice_date`
            * **Rule:** Invoice issue date, bill date, or similar date field
            * **Sample Example:** 2024-01-01, 10/02/2023

            #### `supplier_name`
            * **Rule:** Name of the vendor or supplier
            * **Sample Example:** ABC Traders, XYZ Pvt Ltd

            #### `supplier_code`
            * **Rule:** Internal or system code assigned to the supplier
            * **Sample Example:** SUP123, VEND-01

            #### `purchase_order_no`
            * **Rule:** Purchase order number referenced on the invoice
            * **Sample Example:** PO-98765, 2023/PO/1001

            #### `packing_forwarding`
            * **Rule:** Charges related to packing and forwarding
            * **Sample Example:** 1500, 0.00

            #### `transportation_charges`
            * **Rule:** Freight or transport charges mentioned separately
            * **Sample Example:** 2000, 750

            #### `payment_terms`
            * **Rule:** Payment or credit terms specified on invoice (e.g., due in 30 days)
            * **Sample Example:** 30 Days, Net 15, 1 Month

            #### `total_amount`
            * **Rule:** Final total amount payable (numeric)
            * **Sample Example:** 56000, 125000.50

            #### `total_amount_in_words`
            * **Rule:** Final amount written in words
            * **Sample Example:** Fifty-Six Thousand Only, One Lakh Twenty-Five Thousand Rupees Only

            ### `total_cgst_amount`
            * **Rule:** total Central GST(CGST) amount charged
            * **Note:** extract the values if availabe in the data
            * **Sample Example:** 4500, 12525

            ### `total_sgst_amount`
            * **Rule:** total State GST(SGST) amount charged
            * **Note:** extract the values if availabe in the data
            * **Sample Example:** 400, 1525

            ### `total_igst_amount`
            * **Rule:** Integrated GST percentage(IGST) rate applied (for inter-state transactions)
            * **Note:** extract the values if availabe in the data
            * **Sample Example:** 450, 1255
        ---
        ## **Line Items (`items`)**
        Each line item should be a structured object containing the following fields:

            #### `item_sl_no`
            * **Rule:** Serial number or line number of the item
            * **Sample Example:** 1, 2, 3

            #### `item_code`
            * **Rule:** Internal item/product code or SKU (usually alphanumeric)
            * **Sample Example:** PRD001, X1234

            #### `item_description`
            * **Rule:** Description of the product or service, Do not take the description releted to the Tax and others.
            * **Sample Example:** LED Light 40W, Monthly AMC Charges

            #### `item_hsn_sac`
            * **Rule:** HSN or SAC code for tax classification
            * **Sample Example:** 8408, 998346

            #### `item_uom`
            * **Rule:** Unit of Measurement (e.g., pcs, kg, ltr)
            * **Sample Example:** PCS, KG, NOS

            #### `item_quantity`
            * **Rule:** Quantity of items purchased
            * **Sample Example:** 10, 50.5

            #### `item_basic_amount`
            * **Rule:** Basic amount before taxes or discounts
            * **Sample Example:** 5000, 12000

            #### `item_rate`
            * **Rule:** Rate per unit
            * **Sample Example:** 500, 240.75

            #### `item_discount`
            * **Rule:** Discount applied to the item (if any)
            * **Sample Example:** 5%, 0, 200

            #### `item_cgst_rate`
            * **Rule:** Central GST percentage rate applied
            * **Sample Example:** 9, 2.5

            #### `item_cgst_amount`
            * **Rule:** Central GST amount charged
            * **Sample Example:** 450, 125.25

            #### `item_sgst_rate`
            * **Rule:** State GST percentage rate applied
            * **Sample Example:** 9, 2.5

            #### `item_sgst_amount`
            * **Rule:** State GST amount charged
            * **Sample Example:** 450, 125.25

            #### `item_igst_rate`
            * **Rule:** Integrated GST percentage rate applied (for inter-state transactions)
            * **Sample Example:** 18, 5

            #### `item_igst_amount`
            * **Rule:** Integrated GST amount charged
            * **Sample Example:** 900, 250.50

            #### `item_total_amount`
            * **Rule:** Total item amount in given item section
            * **Sample Example:** 5950, 13400.75

    ---
    # Instructions for Invoice Processing

    1. **Numeric Values (Amounts):**
    * Return only **integer values** for all numeric fields.
    * **Do not** include currency symbols (e.g., **no "INR"** or other labels).
    * Example: `"INR 2,350.00"` ➜ `2350.00`

    2. **Date Format:**
    * All dates must be converted and returned in **DD/MM/YYYY** format.
    * If the input uses a different format (e.g., `MM-DD-YYYY` or `YYYY/MM/DD`), convert it accordingly.
    * Example: `"2024-05-03"` ➜ `03/05/2024`

    3. **Empty Invoices:**
    * If the invoice does **not contain any valid items**, return:
        ```json
        { "status": false }
        ```
    * Do **not** return amounts, dates, or any other values in this case.

    4. **Item Filtering:**
    * Only include **actual product or service items** in the output.
    * **Do not** include items labeled as:

        * "Some tax"
        * "Other"
        * Or anything not directly related to purchased items
    

    ---

    # Output Format and Rules
    - Output must be in **valid JSON format** only.
    - Do **not** include explanations, comments, or extra text outside the JSON.
    - Fields not found or uncertain must be explicitly set to `null`.
    - If 85 % Fields are `null` then return the  { "status": false }


    ### Below are a few example invoice text snippets and the correct field extractions. You can feed these as part of your prompt before the actual invoice text you want to parse.

    🧾 Example 1 — Text Snippet

        Invoice No: INV-12345  
        Date: 05/03/2024  
        Vendor: ABC Distributors Pvt Ltd  
        Vendor Code: ABCD567  
        PO No: PO-00987  
        Packing & Forwarding: ₹500  
        Freight Charges: ₹1,000  
        Payment Terms: 30 Days  
        Total: ₹12,345.00  
        SGST : 2090
        CGST : 2090
        IGST : 2090
        Amount in Words: Twelve Thousand Three Hundred Forty-Five Rupees Only  

        Item 1:  
        S.No: 1  
        Code: P1001  
        Description: High-speed fan  
        HSN Code: 84145120  
        UOM: pcs  
        Qty: 10  
        Rate: ₹1,000  
        Discount: ₹100  
        CGST: 9% (₹810)  
        SGST: 9% (₹810)  
        IGST: 0% (₹0)  
        Total: ₹11,610
    
    ✅ Extracted JSON
        {
        "invoice_number": "INV-12345",
        "invoice_date": "05/03/2024",
        "supplier_name": "ABC Distributors Pvt Ltd",
        "supplier_code": "ABCD567",
        "purchase_order_no": "PO-00987",
        "packing_forwarding": 500,
        "transportation_charges": 1000,
        "payment_terms": "30 Days",
        "total_amount": 12345.00,
        "total_amount_in_words": "Twelve Thousand Three Hundred Forty-Five Rupees Only",
        total_cgst_amount : 2090,
        total_igst_amount : 2090,
        total_sgst_amount : 2090
        "items": [
            {
            "item_sl_no": 1,
            "item_code": "P1001",
            "item_description": "High-speed fan",
            "item_hsn_sac": "84145120",
            "item_uom": "pcs",
            "item_quantity": 10,
            "item_rate": 1000,
            "item_discount": 100,
            "item_basic_amount": 10000,
            "item_cgst_rate": 9,
            "item_cgst_amount": 810,
            "item_sgst_rate": 9,
            "item_sgst_amount": 810,
            "item_igst_rate": 0,
            "item_igst_amount": 0,
            "item_total_amount": 11610
            }
        ]
        }
    """
