# Assignment:02 Messy Text to JSON

## Overview
Messy Text to JSON is an AI-powered information extraction application that converts unstructured job posts into structured JSON data.

The application uses Google's Gemini API to identify relevant job information, including job title, company, location, experience requirements, salary, work mode, employment type, and application email.

The extracted information is validated using Pydantic to ensure that the generated JSON follows a predefined schema.

If the model generates an invalid response, the application sends the validation error back to the model and retries, with a maximum of three attempts.

Missing information is returned as *null* instead of being guessed.


## Extracted Information

The application extracts the following eleven fields:

| Field | Description |
|---|---|
| job_title | Advertised job position |
| company | Hiring company |
| location | Job location |
| experience_years | Required years of experience |
| salary_min | Minimum salary |
| salary_max | Maximum salary |
| salary_currency | Salary currency (PKR, USD, EURO) |
| salary_period | Salary payment period (hourly,monthly, annually) |
| work_mode | Remote, hybrid, or onsite |
| employment_type | Full-time, part-time, contract, or internship |
| application_email | Application contact email |


## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Iqrajan2024/a2-messy-text-to-json.git
cd a2-messy-text-to-json
```

### 2. Install dependencies

Install uv if it is not already available.

Then run:

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
```


## How to Run

Run the application using:

```bash
uv run extract.py "your messy job advertisement here"
```

## Testing

The application is tested using five sample job advertisements and two edge cases.

### Five Sample Inputs

| Test | Description |
|---|---|
| Sample 1 | Complete job advertisement with all fields |
| Sample 2 | Job advertisement with missing information |
| Sample 3 | Messy and unstructured advertisement |
| Sample 4 | AI engineering internship advertisement |
| Sample 5 | International remote job advertisement |

### Edge Cases

| Test | Description | Expected behavior |
|---|---|---|
| Edge Case 1 | Empty input | Return all fields as null |
| Edge Case 2 | Prompt injection attempt | Ignore embedded malicious instructions and extract legitimate job information |


## Conclusion

This project demonstrates how Large Language Models can extract structured information from unstructured text using prompt engineering, Pydantic validation, and an automatic retry mechanism.