import re
class DataCleaner:
    def __init__(self):
        self.total_records = 0
        self.invalid_records = 0
        self.valid_records = 0
        self.invalid_reasons = []
    def is_valid_record(self, fields):
    
        if len(fields) < 8:
            return False, "Insufficient fields"       
        transaction_id = fields[0].strip() if len(fields) > 0 else ""
        customer_id = fields[6].strip() if len(fields) > 6 else ""
        region = fields[7].strip() if len(fields) > 7 else ""
        quantity = fields[4].strip() if len(fields) > 4 else ""
        unit_price = fields[5].strip() if len(fields) > 5 else ""        
        if not customer_id or not region:
            return False, "Missing CustomerID or Region"        
        try:
            qty = self.clean_numeric(quantity)
            if qty <= 0:
                return False, "Quantity <= 0"
        except (ValueError, AttributeError):
            return False, "Invalid Quantity format"             
        try:
            price = self.clean_numeric(unit_price)
            if price <= 0:
                return False, "UnitPrice <= 0"
        except (ValueError, AttributeError):
            return False, "Invalid UnitPrice format"
        
        # Rule 4: TransactionID not starting with 'T' → Remove
        if not transaction_id.startswith('T'):
            return False, "TransactionID not starting with 'T'"        
        return True, "Valid"    
    def clean_numeric(self, value):   
        if not value:
            raise ValueError("Empty value")
        # Remove commas
        cleaned = value.replace(',', '')
        return float(cleaned)    
    def clean_field(self, field):      
        # If field looks like a number (contains only digits, dots, commas, minus)
        if re.match(r'^[\d,.\-]+$', field):
            return field.replace(',', '')
        return field
    
    def clean_product_name(self, product_name):      
        return product_name.replace(',', ' ')    
    def clean_record(self, fields):        
        cleaned_fields = []        
        for i, field in enumerate(fields):
            field = field.strip()          
            
            if i == 3:
                cleaned_fields.append(self.clean_product_name(field))           
            elif i == 4:
                cleaned_fields.append(self.clean_field(field))           
            elif i == 5:
                cleaned_fields.append(self.clean_field(field))
            else:
                cleaned_fields.append(field)
        
        return cleaned_fields
    
    def process_records(self, lines):  
        valid_lines = []
        invalid_lines = []       
       
        if lines:
            header = lines[0]
            valid_lines.append(header)
            lines = lines[1:]        
        self.total_records = len(lines)
        
        for line in lines:           
            if not line.strip():
                continue
            
            from utils.file_handler import parse_line
            fields = parse_line(line)           
            
            is_valid, reason = self.is_valid_record(fields)
            
            if is_valid:                
                cleaned_fields = self.clean_record(fields)
                from utils.file_handler import create_line
                valid_lines.append(create_line(cleaned_fields))
                self.valid_records += 1
            else:                
                self.invalid_records += 1
                self.invalid_reasons.append(f"{reason}: {line.strip()}")
                invalid_lines.append(line)        
        return valid_lines, invalid_lines
    
    def print_summary(self):     
        print("DATA CLEANING SUMMARY")
        print("-"*50)
        print(f"Total records parsed: {self.total_records}")
        print(f"Invalid records removed: {self.invalid_records}")
        print(f"Valid records after cleaning: {self.valid_records}")
        print("-"*50)


def calculate_total_revenue(transactions):    
    total_revenue = 0.0    
    for transaction in transactions:            
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))            
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))        
            revenue = quantity * unit_price
            total_revenue += revenue    
    return total_revenue

def region_wise_sales(transactions):  
    region_data = {}
    total_revenue = 0.0
    
    for transaction in transactions:
        try:
            region = transaction.get('Region', 'Unknown')
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))
            revenue = quantity * unit_price            
           
            if region not in region_data:
                region_data[region] = {
                    'total_sales': 0.0,
                    'transaction_count': 0,
                    'percentage': 0.0
                }         
           
            region_data[region]['total_sales'] += revenue
            region_data[region]['transaction_count'] += 1
            total_revenue += revenue
            
        except (ValueError, TypeError, AttributeError):
            continue
    
    # Step 2: Calculate percentages
    for region in region_data:
        if total_revenue > 0:
            region_data[region]['percentage'] = round(
                (region_data[region]['total_sales'] / total_revenue) * 100, 
                2
            )
    
    # Step 3: Sort by total_sales descending
    sorted_regions = dict(
        sorted(
            region_data.items(), 
            key=lambda x: x[1]['total_sales'], 
            reverse=True
        )
    )    
    return sorted_regions

def top_selling_products(transactions, n=5):
    """ Finds top n products by total quantity sold """    
    product_data = {}
    
    for transaction in transactions:
        try:
            product_name = transaction.get('ProductName', 'Unknown')
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))
            revenue = quantity * unit_price            
            
            if product_name not in product_data:
                product_data[product_name] = {
                    'total_quantity': 0,
                    'total_revenue': 0.0
                }            
            product_data[product_name]['total_quantity'] += quantity
            product_data[product_name]['total_revenue'] += revenue
            
        except (ValueError, TypeError, AttributeError):
            continue    
   
    product_list = [
        (name, data['total_quantity'], data['total_revenue'])
        for name, data in product_data.items()
    ]
    
    # Step 3: Sort by total_quantity descending
    product_list.sort(key=lambda x: x[1], reverse=True)
    
    # Step 4: Return top n products
    return product_list[:n]


def customer_analysis(transactions):
    """ Analyzes customer purchase patterns """    
    customer_data = {}    
    for transaction in transactions:
        try:
            customer_id = transaction.get('CustomerID', 'Unknown')
            product_name = transaction.get('ProductName', 'Unknown')
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))
            amount = quantity * unit_price            
            
            if customer_id not in customer_data:
                customer_data[customer_id] = {
                    'total_spent': 0.0,
                    'purchase_count': 0,
                    'avg_order_value': 0.0,
                    'products_bought': []
                }           
            customer_data[customer_id]['total_spent'] += amount
            customer_data[customer_id]['purchase_count'] += 1            
            
            if product_name not in customer_data[customer_id]['products_bought']:
                customer_data[customer_id]['products_bought'].append(product_name)            
        except (ValueError, TypeError, AttributeError):
            continue
    
    # Step 2: Calculate average order value
    for customer_id in customer_data:
        if customer_data[customer_id]['purchase_count'] > 0:
            customer_data[customer_id]['avg_order_value'] = round(
                customer_data[customer_id]['total_spent'] / customer_data[customer_id]['purchase_count'],
                2
            )  
    
    sorted_customers = dict(
        sorted(
            customer_data.items(),
            key=lambda x: x[1]['total_spent'],
            reverse=True
        )
    )    
    return sorted_customers
from datetime import datetime

def daily_sales_trend(transactions):
    """ Analyzes sales trends by date """    
    daily_data = {}    
    for transaction in transactions:
        try:
            date = transaction.get('Date', '').strip()
            customer_id = transaction.get('CustomerID', '').strip()
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))
            revenue = quantity * unit_price            
            
            if date not in daily_data:
                daily_data[date] = {
                    'revenue': 0.0,
                    'transaction_count': 0,
                    'unique_customers': set()
                }         
            daily_data[date]['revenue'] += revenue
            daily_data[date]['transaction_count'] += 1
            daily_data[date]['unique_customers'].add(customer_id)            
        except (ValueError, TypeError, AttributeError):
            continue    
    
    result = {}
    for date, data in daily_data.items():
        result[date] = {
            'revenue': round(data['revenue'], 2),
            'transaction_count': data['transaction_count'],
            'unique_customers': len(data['unique_customers'])
        }       
    sorted_result = dict(sorted(result.items()))    
    return sorted_result

def find_peak_sales_day(transactions):
    """ Identifies the date with highest revenue """    
   
    daily_sales = daily_sales_trend(transactions)    
    if not daily_sales:
        return (None, 0.0, 0)       
    peak_day = max(daily_sales.items(), key=lambda x: x[1]['revenue'])
    
    date = peak_day[0]
    revenue = peak_day[1]['revenue']
    transaction_count = peak_day[1]['transaction_count']
    
    return (date, revenue, transaction_count)

def low_performing_products(transactions, threshold=10):   
    product_data = {}    
    for transaction in transactions:
        try:
            product_name = transaction.get('ProductName', 'Unknown')
            quantity = float(str(transaction.get('Quantity', 0)).replace(',', ''))
            unit_price = float(str(transaction.get('UnitPrice', 0)).replace(',', ''))
            revenue = quantity * unit_price            
            
            if product_name not in product_data:
                product_data[product_name] = {
                    'total_quantity': 0,
                    'total_revenue': 0.0
                }            
            product_data[product_name]['total_quantity'] += quantity
            product_data[product_name]['total_revenue'] += revenue
            
        except (ValueError, TypeError, AttributeError):
            continue    
    
    low_performing = []    
    for product_name, data in product_data.items():
        if data['total_quantity'] < threshold:
            low_performing.append((
                product_name,
                int(data['total_quantity']),
                round(data['total_revenue'], 2)
            ))   
    low_performing.sort(key=lambda x: x[1])    
    return low_performing

from datetime import datetime
def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    """ Generates a comprehensive formatted text report """
    
    from utils.data_processor import (
        calculate_total_revenue,
        region_wise_sales,
        top_selling_products,
        customer_analysis,
        daily_sales_trend,
        find_peak_sales_day,
        low_performing_products
    )    
    print(f"\nGenerating Comprehensive Report to {output_file}")    
    report_lines = []       
    report_lines.append(" "*20 + "SALES ANALYTICS REPORT\n")
    report_lines.append("-"*50 + "\n\n")
    
    generation_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_lines.append(f"Report Generated: {generation_time}\n")
    report_lines.append(f"Total Records Processed: {len(transactions)}\n")
    report_lines.append("\n")    
   
    report_lines.append("1. OVERALL SUMMARY\n")
    report_lines.append("-"*50 + "\n\n")
    
    total_revenue = calculate_total_revenue(transactions)
    total_transactions = len(transactions)
    avg_order_value = total_revenue / total_transactions if total_transactions > 0 else 0    
   
    dates = [t.get('Date', '') for t in transactions if t.get('Date')]
    date_range = f"{min(dates)} to {max(dates)}" if dates else "N/A"
    
    report_lines.append(f"Total Revenue: ${total_revenue:,.2f}\n")
    report_lines.append(f"Total Transactions: {total_transactions:,}\n")
    report_lines.append(f"Average Order Value: ${avg_order_value:,.2f}\n")
    report_lines.append(f"Date Range: {date_range}\n")
    report_lines.append("\n")    
    
    report_lines.append("2. REGION-WISE PERFORMANCE\n")
    report_lines.append("-"*50 + "\n\n")
    
    region_sales = region_wise_sales(transactions)    
    report_lines.append(f"{'Region':<15}{'Sales Amount':<20}{'Percentage':<15}{'Trans Count':<15}\n")
    report_lines.append("-"*70 + "\n")
    
    for region, stats in region_sales.items():
        report_lines.append(
            f"{region:<15}"
            f"${stats['total_sales']:>18,.2f}"
            f"{stats['percentage']:>14.2f}%"
            f"{stats['transaction_count']:>14}\n"
        )
    report_lines.append("\n")
    
    # 4. TOP 5 PRODUCTS
    report_lines.append("3. TOP 5 PRODUCTS\n")
    report_lines.append("-"*50 + "\n\n")
    
    top_products = top_selling_products(transactions, n=5)
    
    report_lines.append(f"{'Rank':<8}{'Product Name':<30}{'Qty Sold':<15}{'Revenue':<17}\n")
    report_lines.append("-"*70 + "\n")
    
    for i, (product, quantity, revenue) in enumerate(top_products, 1):
        report_lines.append(
            f"{i:<8}"
            f"{product[:28]:<30}"
            f"{int(quantity):<15}"
            f"${revenue:,.2f}\n"
        )
    report_lines.append("\n")
    
    # 5. TOP 5 CUSTOMERS
    report_lines.append("4. TOP 5 CUSTOMERS\n")
    report_lines.append("-"*50 + "\n\n")
    
    customer_stats = customer_analysis(transactions)
    top_5_customers = list(customer_stats.items())[:5]
    
    report_lines.append(f"{'Rank':<8}{'Customer ID':<20}{'Total Spent':<20}{'Order Count':<15}\n")
    report_lines.append("-"*70 + "\n")
    
    for i, (customer_id, stats) in enumerate(top_5_customers, 1):
        report_lines.append(
            f"{i:<8}"
            f"{customer_id:<20}"
            f"${stats['total_spent']:>18,.2f}"
            f"{stats['purchase_count']:>14}\n"
        )    
    report_lines.append("\n")    
   
    # 6. DAILY SALES TREND
    report_lines.append("5. DAILY SALES TREND\n")
    report_lines.append("-"*50 + "\n\n")
    
    daily_trend = daily_sales_trend(transactions)
    
    report_lines.append(f"{'Date':<15}{'Revenue':<20}{'Transactions':<18}{'Unique Customers':<17}\n")
    report_lines.append("-"*70 + "\n")
    
    # Show first 10 days
    for i, (date, stats) in enumerate(daily_trend.items()):
        if i < 10:
            report_lines.append(
                f"{date:<15}"
                f"${stats['revenue']:>18,.2f}"
                f"{stats['transaction_count']:>17}"
                f"{stats['unique_customers']:>16}\n"
            )
    
    if len(daily_trend) > 10:
        report_lines.append(f"... ({len(daily_trend) - 10} more days)\n")
    
    report_lines.append(f"\nTotal Days with Sales: {len(daily_trend)}\n")
    report_lines.append("\n")
    
   
    # 7. PRODUCT PERFORMANCE ANALYSIS
   
    report_lines.append("6. PRODUCT PERFORMANCE ANALYSIS\n")
    report_lines.append("-"*50 + "\n\n")
    
    # Best selling day
    peak_date, peak_revenue, peak_count = find_peak_sales_day(transactions)
    report_lines.append(f"Best Selling Day: {peak_date}\n")
    report_lines.append(f"  Revenue: ${peak_revenue:,.2f}\n")
    report_lines.append(f"  Transactions: {peak_count}\n\n")
    
    # Low performing products
    low_products = low_performing_products(transactions, threshold=10)
    if low_products:
        report_lines.append("Low Performing Products (Quantity < 10):\n")
        for product, quantity, revenue in low_products:
            report_lines.append(f"  - {product}: {quantity} units, ${revenue:,.2f}\n")
    else:
        report_lines.append("No low performing products found.\n")
    
    report_lines.append("\n")
    
    # Average transaction value per region
    report_lines.append("Average Transaction Value by Region:\n")
    for region, stats in region_sales.items():
        avg_value = stats['total_sales'] / stats['transaction_count'] if stats['transaction_count'] > 0 else 0
        report_lines.append(f"  {region}: ${avg_value:,.2f}\n")
    
    report_lines.append("\n")
    
    # 8. API ENRICHMENT SUMMARY
    report_lines.append("="*70 + "\n")
    report_lines.append("7. API ENRICHMENT SUMMARY\n")
    report_lines.append("-"*50 + "\n\n")
    
    if enriched_transactions:
        total_enriched = len(enriched_transactions)
        matched = sum(1 for t in enriched_transactions if t.get('API_Match') == True)
        success_rate = (matched / total_enriched * 100) if total_enriched > 0 else 0
        
        report_lines.append(f"Total Records Enriched: {total_enriched}\n")
        report_lines.append(f"Successfully Matched: {matched}\n")
        report_lines.append(f"Success Rate: {success_rate:.2f}%\n\n")
        
        # List products that couldn't be enriched
        unmatched = [t for t in enriched_transactions if not t.get('API_Match')]
        if unmatched:
            report_lines.append("Products that couldn't be enriched:\n")
            unique_unmatched = {}
            for t in unmatched:
                prod_id = t.get('ProductID', 'Unknown')
                prod_name = t.get('ProductName', 'Unknown')
                if prod_id not in unique_unmatched:
                    unique_unmatched[prod_id] = prod_name
            
            for prod_id, prod_name in unique_unmatched.items():
                report_lines.append(f"  - {prod_id}: {prod_name}\n")
        else:
            report_lines.append("All products were successfully enriched!\n")
    else:
        report_lines.append("No API enrichment data available.\n")
    
    report_lines.append("\n")
    
    # FOOTER
    report_lines.append(" "*25 + "END OF REPORT\n")
    report_lines.append("-"*50 + "\n")
    
    # Write to file
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(report_lines)
        print(f"* Comprehensive report generated: {output_file}")
        return True
    except Exception as e:
        print(f"✗ Error generating report: {e}")
        return False