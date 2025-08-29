from celery import shared_task
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from decimal import Decimal

from .models import (
    SalesMetrics, InventoryMetrics, SupplierMetrics, 
    PerformanceIndicators, ProductAnalytics, WarehouseAnalytics
)
from inventory.models import Product, InventoryItem, StockMovement, Warehouse, Location
from orders.models import PurchaseOrder, SalesOrder, TransferOrder


@shared_task
def update_inventory_metrics():
    """Update inventory metrics for the current date"""
    today = timezone.now().date()
    
    # Get or create metrics for today
    metrics, created = InventoryMetrics.objects.get_or_create(date=today)
    
    # Calculate inventory levels
    total_products = Product.objects.filter(is_active=True).count()
    total_sku_count = Product.objects.filter(is_active=True).count()
    
    # Calculate inventory value
    inventory_items = InventoryItem.objects.select_related('product')
    total_inventory_value = sum(item.total_cost for item in inventory_items)
    average_inventory_value = total_inventory_value / total_products if total_products > 0 else 0
    
    # Stock status
    in_stock_products = Product.objects.filter(
        inventory_items__quantity__gt=0
    ).distinct().count()
    
    low_stock_products = Product.objects.filter(
        inventory_items__quantity__lte=models.F('min_stock_level')
    ).distinct().count()
    
    out_of_stock_products = Product.objects.filter(
        inventory_items__quantity=0
    ).distinct().count()
    
    overstocked_products = Product.objects.filter(
        inventory_items__quantity__gte=models.F('max_stock_level')
    ).distinct().count()
    
    # Calculate inventory turnover (simplified)
    # This would typically use historical sales data
    inventory_turnover_rate = 12.0  # Placeholder - would calculate from actual data
    days_of_inventory = 365 / inventory_turnover_rate if inventory_turnover_rate > 0 else 0
    
    # Warehouse utilization
    warehouses = Warehouse.objects.filter(is_active=True)
    total_warehouse_capacity = sum(warehouse.total_capacity for warehouse in warehouses)
    used_capacity = sum(warehouse.used_capacity for warehouse in warehouses)
    utilization_percentage = (used_capacity / total_warehouse_capacity * 100) if total_warehouse_capacity > 0 else 0
    
    # Quality metrics
    damaged_items = InventoryItem.objects.filter(quality_status='damaged').count()
    expired_items = InventoryItem.objects.filter(quality_status='expired').count()
    quality_issues_percentage = ((damaged_items + expired_items) / total_products * 100) if total_products > 0 else 0
    
    # Update metrics
    metrics.total_products = total_products
    metrics.total_sku_count = total_sku_count
    metrics.total_inventory_value = total_inventory_value
    metrics.average_inventory_value = average_inventory_value
    metrics.in_stock_products = in_stock_products
    metrics.low_stock_products = low_stock_products
    metrics.out_of_stock_products = out_of_stock_products
    metrics.overstocked_products = overstocked_products
    metrics.inventory_turnover_rate = inventory_turnover_rate
    metrics.days_of_inventory = days_of_inventory
    metrics.total_warehouse_capacity = total_warehouse_capacity
    metrics.used_capacity = used_capacity
    metrics.utilization_percentage = utilization_percentage
    metrics.damaged_items = damaged_items
    metrics.expired_items = expired_items
    metrics.quality_issues_percentage = quality_issues_percentage
    
    metrics.save()
    
    return f"Inventory metrics updated for {today}"


@shared_task
def update_sales_metrics():
    """Update sales metrics for the current date"""
    today = timezone.now().date()
    
    # Get or create metrics for today
    metrics, created = SalesMetrics.objects.get_or_create(date=today)
    
    # Get sales data for today
    today_orders = SalesOrder.objects.filter(
        order_date=today,
        status__in=['delivered', 'shipped']
    )
    
    # Calculate sales metrics
    total_sales = today_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    total_orders = today_orders.count()
    average_order_value = total_sales / total_orders if total_orders > 0 else 0
    
    # Calculate total products sold
    total_products_sold = sum(
        order.total_items for order in today_orders
    )
    
    # Revenue metrics (simplified)
    gross_revenue = total_sales
    cost_of_goods_sold = total_sales * Decimal('0.6')  # Placeholder - would calculate actual COGS
    gross_profit = gross_revenue - cost_of_goods_sold
    gross_profit_margin = (gross_profit / gross_revenue * 100) if gross_revenue > 0 else 0
    
    # Customer metrics (simplified)
    unique_customers = today_orders.values('customer_name').distinct().count()
    repeat_customers = 0  # Would calculate from historical data
    customer_retention_rate = (repeat_customers / unique_customers * 100) if unique_customers > 0 else 0
    
    # Update metrics
    metrics.total_sales = total_sales
    metrics.total_orders = total_orders
    metrics.average_order_value = average_order_value
    metrics.total_products_sold = total_products_sold
    metrics.gross_revenue = gross_revenue
    metrics.net_revenue = gross_revenue
    metrics.cost_of_goods_sold = cost_of_goods_sold
    metrics.gross_profit = gross_profit
    metrics.gross_profit_margin = gross_profit_margin
    metrics.unique_customers = unique_customers
    metrics.repeat_customers = repeat_customers
    metrics.customer_retention_rate = customer_retention_rate
    
    metrics.save()
    
    return f"Sales metrics updated for {today}"


@shared_task
def update_supplier_metrics():
    """Update supplier performance metrics"""
    today = timezone.now().date()
    
    # Get all active suppliers
    suppliers = Supplier.objects.filter(is_active=True)
    
    for supplier in suppliers:
        # Get or create metrics for this supplier
        metrics, created = SupplierMetrics.objects.get_or_create(
            supplier_id=supplier.id,
            supplier_name=supplier.name,
            date=today
        )
        
        # Get supplier orders
        supplier_orders = PurchaseOrder.objects.filter(
            supplier=supplier,
            order_date__gte=today - timedelta(days=30)  # Last 30 days
        )
        
        # Calculate order metrics
        total_orders = supplier_orders.count()
        total_order_value = supplier_orders.aggregate(total=Sum('total_amount'))['total'] or 0
        average_order_value = total_order_value / total_orders if total_orders > 0 else 0
        
        # Delivery performance (simplified)
        on_time_deliveries = supplier_orders.filter(
            actual_delivery_date__lte=models.F('expected_delivery_date')
        ).count()
        late_deliveries = total_orders - on_time_deliveries
        on_time_delivery_rate = (on_time_deliveries / total_orders * 100) if total_orders > 0 else 0
        
        # Quality metrics (simplified)
        total_items_received = sum(order.total_items for order in supplier_orders)
        defective_items = 0  # Would calculate from actual data
        quality_acceptance_rate = ((total_items_received - defective_items) / total_items_received * 100) if total_items_received > 0 else 0
        
        # Cost metrics
        total_cost = total_order_value
        cost_savings = 0  # Would calculate from historical data
        cost_efficiency_score = 85.0  # Placeholder
        
        # Calculate overall score
        overall_score = (
            (on_time_delivery_rate * 0.3) +
            (quality_acceptance_rate * 0.3) +
            (cost_efficiency_score * 0.4)
        )
        
        # Update metrics
        metrics.total_orders = total_orders
        metrics.total_order_value = total_order_value
        metrics.average_order_value = average_order_value
        metrics.on_time_deliveries = on_time_deliveries
        metrics.late_deliveries = late_deliveries
        metrics.on_time_delivery_rate = on_time_delivery_rate
        metrics.total_items_received = total_items_received
        metrics.defective_items = defective_items
        metrics.quality_acceptance_rate = quality_acceptance_rate
        metrics.total_cost = total_cost
        metrics.cost_savings = cost_savings
        metrics.cost_efficiency_score = cost_efficiency_score
        metrics.overall_score = overall_score
        
        metrics.save()
    
    return f"Supplier metrics updated for {today}"


@shared_task
def generate_daily_reports():
    """Generate daily reports and send notifications"""
    today = timezone.now().date()
    
    # Generate inventory report
    inventory_report = generate_inventory_report(today)
    
    # Generate sales report
    sales_report = generate_sales_report(today)
    
    # Generate supplier report
    supplier_report = generate_supplier_report(today)
    
    # Send email notifications (if configured)
    send_daily_reports_email(inventory_report, sales_report, supplier_report)
    
    return f"Daily reports generated for {today}"


@shared_task
def cleanup_old_data():
    """Clean up old analytics data based on retention policy"""
    retention_days = 365  # Get from settings
    
    cutoff_date = timezone.now().date() - timedelta(days=retention_days)
    
    # Clean up old metrics
    SalesMetrics.objects.filter(date__lt=cutoff_date).delete()
    InventoryMetrics.objects.filter(date__lt=cutoff_date).delete()
    SupplierMetrics.objects.filter(date__lt=cutoff_date).delete()
    ProductAnalytics.objects.filter(date__lt=cutoff_date).delete()
    WarehouseAnalytics.objects.filter(date__lt=cutoff_date).delete()
    
    return f"Cleaned up data older than {cutoff_date}"


@shared_task
def calculate_product_analytics():
    """Calculate analytics for individual products"""
    today = timezone.now().date()
    
    products = Product.objects.filter(is_active=True)
    
    for product in products:
        # Get or create analytics for this product
        analytics, created = ProductAnalytics.objects.get_or_create(
            product_id=product.id,
            product_name=product.name,
            product_sku=product.sku,
            date=today
        )
        
        # Calculate sales performance
        product_orders = SalesOrderItem.objects.filter(
            product=product,
            sales_order__order_date__gte=today - timedelta(days=30)
        )
        
        units_sold = product_orders.aggregate(total=Sum('quantity'))['total'] or 0
        revenue_generated = product_orders.aggregate(total=Sum('total_price'))['total'] or 0
        profit_generated = revenue_generated - (units_sold * product.cost_price)
        profit_margin = (profit_generated / revenue_generated * 100) if revenue_generated > 0 else 0
        
        # Calculate inventory performance
        inventory_items = product.inventory_items.all()
        average_stock_level = inventory_items.aggregate(avg=Avg('quantity'))['avg'] or 0
        stockout_occurrences = 1 if product.is_low_stock else 0
        overstock_occurrences = 1 if product.total_quantity > (product.max_stock_level or 0) else 0
        
        # Calculate performance score
        performance_score = (
            (profit_margin * 0.3) +
            (product.inventory_turnover_rate * 0.2) +
            (85.0 * 0.2) +  # Placeholder for forecast accuracy
            (4.5 * 20) +    # Placeholder for customer rating
            ((100 - stockout_occurrences) * 0.1)
        )
        
        # Update analytics
        analytics.units_sold = units_sold
        analytics.revenue_generated = revenue_generated
        analytics.profit_generated = profit_generated
        analytics.profit_margin = profit_margin
        analytics.average_stock_level = average_stock_level
        analytics.stockout_occurrences = stockout_occurrences
        analytics.overstock_occurrences = overstock_occurrences
        analytics.performance_score = performance_score
        
        analytics.save()
    
    return f"Product analytics calculated for {today}"


@shared_task
def calculate_warehouse_analytics():
    """Calculate analytics for individual warehouses"""
    today = timezone.now().date()
    
    warehouses = Warehouse.objects.filter(is_active=True)
    
    for warehouse in warehouses:
        # Get or create analytics for this warehouse
        analytics, created = WarehouseAnalytics.objects.get_or_create(
            warehouse_id=warehouse.id,
            warehouse_name=warehouse.name,
            date=today
        )
        
        # Calculate capacity utilization
        total_capacity = warehouse.total_capacity
        used_capacity = warehouse.used_capacity
        utilization_percentage = warehouse.current_utilization
        
        # Calculate operational efficiency
        orders_processed = SalesOrder.objects.filter(
            created_at__date=today
        ).count()
        
        orders_per_hour = orders_processed / 8  # Assuming 8-hour workday
        average_picking_time = 15.0  # Placeholder - would calculate from actual data
        order_accuracy_rate = 98.5  # Placeholder
        
        # Calculate cost metrics
        operational_cost = 1000.0  # Placeholder
        cost_per_order = operational_cost / orders_processed if orders_processed > 0 else 0
        cost_per_square_foot = operational_cost / total_capacity if total_capacity > 0 else 0
        
        # Calculate quality metrics
        damaged_items = InventoryItem.objects.filter(
            location__warehouse=warehouse,
            quality_status='damaged'
        ).count()
        
        returns_processed = 0  # Placeholder
        quality_issues_percentage = (damaged_items / warehouse.total_products * 100) if warehouse.total_products > 0 else 0
        
        # Calculate safety metrics
        safety_incidents = 0  # Placeholder
        days_since_last_incident = 365  # Placeholder
        safety_score = 95.0  # Placeholder
        
        # Calculate efficiency score
        efficiency_score = (
            (utilization_percentage * 0.25) +
            (order_accuracy_rate * 0.25) +
            ((100 - quality_issues_percentage) * 0.2) +
            (safety_score * 0.2) +
            ((100 - average_picking_time) * 0.1)
        )
        
        # Update analytics
        analytics.total_capacity = total_capacity
        analytics.used_capacity = used_capacity
        analytics.utilization_percentage = utilization_percentage
        analytics.orders_processed = orders_processed
        analytics.orders_per_hour = orders_per_hour
        analytics.average_picking_time = average_picking_time
        analytics.order_accuracy_rate = order_accuracy_rate
        analytics.operational_cost = operational_cost
        analytics.cost_per_order = cost_per_order
        analytics.cost_per_square_foot = cost_per_square_foot
        analytics.damaged_items = damaged_items
        analytics.returns_processed = returns_processed
        analytics.quality_issues_percentage = quality_issues_percentage
        analytics.safety_incidents = safety_incidents
        analytics.days_since_last_incident = days_since_last_incident
        analytics.safety_score = safety_score
        analytics.efficiency_score = efficiency_score
        
        analytics.save()
    
    return f"Warehouse analytics calculated for {today}"


def generate_inventory_report(date):
    """Generate inventory report for a specific date"""
    # This would generate a detailed inventory report
    return {
        'date': date,
        'total_products': Product.objects.filter(is_active=True).count(),
        'low_stock_items': Product.objects.filter(is_active=True, inventory_items__quantity__lte=models.F('min_stock_level')).distinct().count(),
        'out_of_stock_items': Product.objects.filter(inventory_items__quantity=0).distinct().count(),
        'total_value': InventoryItem.objects.aggregate(total=Sum('total_cost'))['total'] or 0,
    }


def generate_sales_report(date):
    """Generate sales report for a specific date"""
    # This would generate a detailed sales report
    return {
        'date': date,
        'total_orders': SalesOrder.objects.filter(order_date=date).count(),
        'total_revenue': SalesOrder.objects.filter(order_date=date).aggregate(total=Sum('total_amount'))['total'] or 0,
        'average_order_value': SalesOrder.objects.filter(order_date=date).aggregate(avg=Avg('total_amount'))['avg'] or 0,
    }


def generate_supplier_report(date):
    """Generate supplier report for a specific date"""
    # This would generate a detailed supplier report
    return {
        'date': date,
        'total_suppliers': Supplier.objects.filter(is_active=True).count(),
        'active_orders': PurchaseOrder.objects.filter(status__in=['ordered', 'partial_received']).count(),
        'overdue_orders': PurchaseOrder.objects.filter(expected_delivery_date__lt=date, status__in=['ordered', 'partial_received']).count(),
    }


def send_daily_reports_email(inventory_report, sales_report, supplier_report):
    """Send daily reports via email"""
    # This would send email notifications with the reports
    # Implementation would depend on email configuration
    pass
