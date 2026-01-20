"""Sales Analytics System"""
import os
from utils.file_handler import read_file, write_file, parse_line
from utils.data_processor import (
    DataCleaner,
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products,
    generate_sales_report
)
from utils.api_handler import (
    fetch_all_products,
    create_product_mapping,
    enrich_sales_data,
    save_enriched_data,
    print_enrichment_summary
)
def convert_to_transactions(lines):   
    transactions = []
    for line in lines:
        if not line.strip():
            continue
        fields = parse_line(line)
        if len(fields) >= 8:
            transaction = {
                'TransactionID': fields[0],
                'Date': fields[1],
                'ProductID': fields[2],
                'ProductName': fields[3],
                'Quantity': fields[4],
                'UnitPrice': fields[5],
                'CustomerID': fields[6],
                'Region': fields[7]
            }
            transactions.append(transaction)    
    return transactions
def main():        
    print(" "*15 + "SALES ANALYTICS SYSTEM")
    print("-"*50 + "\n")
    
    # PART 1: DATA CLEANING
    print("PART 1: DATA CLEANING")
    print("-"*50 + "\n")
    
    input_file = 'data/sales_data.txt'
    output_file = 'output/sales_data_cleaned.txt'
    invalid_file = 'output/invalid_records.txt'
    
    # Step 1: File Reading
    print("Step 1: Reading input file")
    try:
        lines = read_file(input_file)
        print(f"* Read {len(lines)} lines from {input_file}")
    except Exception as e:
        print(f"✗ Error reading file: {e}")
        return
    
    # Step 2: Data Processing
    print("\nStep 2: Data processing & cleaning")
    cleaner = DataCleaner()
    valid_lines, invalid_lines = cleaner.process_records(lines)
    
    # Step 3: Write cleaned data
    print("\nStep 3: Writing cleaned data")
    write_file(output_file, valid_lines)
    
    if invalid_lines:
        write_file(invalid_file, invalid_lines)
    
    # Step 4: Print summary
    cleaner.print_summary()
    
    transactions = convert_to_transactions(valid_lines[1:])
    
    print("\n* Part 1: Data Cleaning Completed!")    
    
    # PART 2: DATA PROCESSING & ANALYTICS
    
    print("PART 2: DATA PROCESSING & ANALYTICS")
    print("-"*50 + "\n")    
    print("Running Analytics Functions---")    
    total_revenue = calculate_total_revenue(transactions)
    region_sales = region_wise_sales(transactions)
    top_products = top_selling_products(transactions, n=5)
    customer_stats = customer_analysis(transactions)
    daily_trend = daily_sales_trend(transactions)
    peak_date, peak_revenue, peak_count = find_peak_sales_day(transactions)
    low_products = low_performing_products(transactions, threshold=10)
    
    print(f"* Total Revenue: ${total_revenue:,.2f}")
    print(f"* Analyzed {len(region_sales)} regions")
    print(f"* Identified top {len(top_products)} products")
    print(f"* Analyzed {len(customer_stats)} customers")
    print(f"* Processed {len(daily_trend)} days of sales data")
    print(f"* Peak sales day: {peak_date}")
    
    print("\n* Part 2: Data Processing Completed!")    
    # PART 3: API INTEGRATION  
    print("PART 3: API INTEGRATION")
    print("-"*50 + "\n")    
    # Task 3.1: Fetch products from API
    print("Task 3.1(a): Fetching products Details")
    api_products = fetch_all_products()
    
    enriched_transactions = None    
    if api_products:
        # Create product mapping
        print("\nTask 3.1(b): Creating product mapping")
        product_mapping = create_product_mapping(api_products)
        print(f"* Created mapping for {len(product_mapping)} products")
        
        # Task 3.2: Enrich sales data
        print("\nTask 3.2: Enriching sales data")
        enriched_transactions = enrich_sales_data(transactions, product_mapping)
        
        save_enriched_data(enriched_transactions, 'data/enriched_sales_data.txt')
        save_enriched_data(enriched_transactions, 'output/enriched_sales_data.txt')
        
        print_enrichment_summary(enriched_transactions)
        
        print("\n* Part 3: API Integration Completed!")
    else:
        print("\nPart 3: API Integration Skipped (API not available)")
        print("Continuing with non-enriched data")    
   
    # PART 4: COMPREHENSIVE REPORT GENERATION
    print("PART 4: COMPREHENSIVE REPORT GENERATION")
    print("-"*50 + "\n")    
    print("Task 4.1: Generating comprehensive sales report")
    
    success = generate_sales_report(
        transactions, 
        enriched_transactions,
        output_file='output/sales_report.txt'
    )    
    if success:
        print("\n* Part 4: Report Generation Completed!")
    else:
        print("\n✗ Part 4: Report Generation Failed!")
        
    # SUMMARY
    print("EXECUTION SUMMARY")
    print("-"*50 + "\n")
    
    print("Files Generated::")
    print("Data Cleaning:")
    print("   * output/sales_data_cleaned.txt")
    print("   * output/invalid_records.txt")
    print("\nAPI Integration:")
    if api_products:
        print("   * data/enriched_sales_data.txt")
        print("   * output/enriched_sales_data.txt")
    else:
        print("  ⚠ Skipped (API unavailable)")
    print("\nFinal Report:")
    print("   * output/sales_report.txt")
    
    print(" "*20 + "End of Report")
    print("-"*50 + "\n")       
   
if __name__ == "__main__":
    main()