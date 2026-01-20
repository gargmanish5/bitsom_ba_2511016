The Sales Analytics System is a Python-driven solution designed to showcase a complete data analytics lifecycle on structured sales transactions. The application demonstrates how raw business data can be transformed into meaningful insights through systematic cleaning, validation, analysis, enrichment, and reporting.

The solution ingests unprocessed sales records, applies quality checks to ensure data integrity, performs multi-dimensional analytical calculations, enhances records with external product information, and finally produces a consolidated analytical report to support informed decision-making.


Project Goals

Apply business rules to validate and cleanse transactional sales data
Perform descriptive and exploratory analytics on sales datasets
Enhance sales records using data retrieved from an external API
Generate clear, structured analytical reports suitable for business review
Implement a modular, readable, and maintainable Python codebase

Project Structure:

sales-analytics-system/
data/
- sales_data.txt
output/
- sales_data_cleaned.txt
- invalid_records.txt
- enriched_sales_data.txt
- sales_report.txt
utils/
- file_handler.py
- data_processor.py
- api_handler.py
main.py
requirements.txt
README.md


Core Functional Modules
1. Data Validation and Cleansing
Incoming sales records are examined against predefined business validation rules. Entries containing missing mandatory values, invalid quantities or pricing, or incorrect transaction identifiers are filtered out. The system also resolves formatting inconsistencies such as misplaced delimiters, malformed numeric values, and encoding-related issues to ensure clean and standardized data.

2. Analytical Processing
Once validated, the dataset undergoes a range of analytical computations, including:
Calculation of overall sales revenue
Regional sales distribution with percentage contributions
Identification of top-performing products by volume and revenue
Analysis of customer purchasing patterns
Evaluation of daily sales trends and detection of peak sales days
Recognition of underperforming products

3. External API Enrichment
The system integrates with a public product information API to supplement sales records with additional attributes such as product category, brand details, and customer ratings. API responses are monitored to distinguish between successful and failed enrichments, with built-in error handling to ensure uninterrupted execution.

4. Report Compilation
All analytical findings are compiled into a structured, text-based report. The report includes a high-level summary along with detailed analytical sections and enrichment statistics, making it suitable for both academic assessment and business analysis.

Environment Setup and Execution
Python version: 3.7 or above
Dependencies: Listed in requirements.txt

To execute the complete workflow:
python main.py

This command performs data cleaning, analytics, API enrichment, and report generation in a single run.

Output Artifacts
sales_data_cleaned.txt: Validated and cleaned sales records
invalid_records.txt: Records excluded during validation
enriched_sales_data.txt: Cleaned data enhanced with API attributes
sales_report.txt: Comprehensive analytical report



