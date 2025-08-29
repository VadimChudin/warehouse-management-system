from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid


class SalesMetrics(models.Model):
    """Sales performance metrics model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    
    # Sales metrics
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_orders = models.IntegerField(default=0)
    average_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_products_sold = models.IntegerField(default=0)
    
    # Revenue metrics
    gross_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cost_of_goods_sold = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gross_profit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gross_profit_margin = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Customer metrics
    unique_customers = models.IntegerField(default=0)
    repeat_customers = models.IntegerField(default=0)
    customer_retention_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sales_metrics'
        unique_together = ['date']
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['total_sales']),
            models.Index(fields=['gross_profit_margin']),
        ]

    def __str__(self):
        return f"Sales Metrics - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate derived metrics"""
        if self.total_orders > 0:
            self.average_order_value = self.total_sales / self.total_orders
        
        if self.gross_revenue > 0:
            self.gross_profit_margin = (self.gross_profit / self.gross_revenue) * 100
        
        if self.unique_customers > 0:
            self.customer_retention_rate = (self.repeat_customers / self.unique_customers) * 100
        
        super().save(*args, **kwargs)


class InventoryMetrics(models.Model):
    """Inventory performance metrics model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    
    # Inventory levels
    total_products = models.IntegerField(default=0)
    total_sku_count = models.IntegerField(default=0)
    total_inventory_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    average_inventory_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Stock status
    in_stock_products = models.IntegerField(default=0)
    low_stock_products = models.IntegerField(default=0)
    out_of_stock_products = models.IntegerField(default=0)
    overstocked_products = models.IntegerField(default=0)
    
    # Inventory turnover
    inventory_turnover_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    days_of_inventory = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Warehouse utilization
    total_warehouse_capacity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    used_capacity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    utilization_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Quality metrics
    damaged_items = models.IntegerField(default=0)
    expired_items = models.IntegerField(default=0)
    quality_issues_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory_metrics'
        unique_together = ['date']
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['total_inventory_value']),
            models.Index(fields=['inventory_turnover_rate']),
            models.Index(fields=['utilization_percentage']),
        ]

    def __str__(self):
        return f"Inventory Metrics - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate derived metrics"""
        if self.total_warehouse_capacity > 0:
            self.utilization_percentage = (self.used_capacity / self.total_warehouse_capacity) * 100
        
        if self.total_products > 0:
            self.average_inventory_value = self.total_inventory_value / self.total_products
            self.quality_issues_percentage = ((self.damaged_items + self.expired_items) / self.total_products) * 100
        
        super().save(*args, **kwargs)


class SupplierMetrics(models.Model):
    """Supplier performance metrics model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    supplier_id = models.UUIDField()
    supplier_name = models.CharField(max_length=200)
    date = models.DateField()
    
    # Order metrics
    total_orders = models.IntegerField(default=0)
    total_order_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    average_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Delivery performance
    on_time_deliveries = models.IntegerField(default=0)
    late_deliveries = models.IntegerField(default=0)
    on_time_delivery_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    average_delivery_time = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Quality metrics
    total_items_received = models.IntegerField(default=0)
    defective_items = models.IntegerField(default=0)
    quality_acceptance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Cost metrics
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cost_savings = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cost_efficiency_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Overall rating
    overall_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'supplier_metrics'
        unique_together = ['supplier_id', 'date']
        indexes = [
            models.Index(fields=['supplier_id', 'date']),
            models.Index(fields=['overall_score']),
            models.Index(fields=['on_time_delivery_rate']),
            models.Index(fields=['quality_acceptance_rate']),
        ]

    def __str__(self):
        return f"{self.supplier_name} - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate derived metrics"""
        if self.total_orders > 0:
            self.average_order_value = self.total_order_value / self.total_orders
        
        total_deliveries = self.on_time_deliveries + self.late_deliveries
        if total_deliveries > 0:
            self.on_time_delivery_rate = (self.on_time_deliveries / total_deliveries) * 100
        
        if self.total_items_received > 0:
            self.quality_acceptance_rate = ((self.total_items_received - self.defective_items) / self.total_items_received) * 100
        
        # Calculate overall score (weighted average)
        delivery_weight = 0.3
        quality_weight = 0.3
        cost_weight = 0.4
        
        self.overall_score = (
            (self.on_time_delivery_rate * delivery_weight) +
            (self.quality_acceptance_rate * quality_weight) +
            (self.cost_efficiency_score * cost_weight)
        )
        
        super().save(*args, **kwargs)


class PerformanceIndicators(models.Model):
    """Key Performance Indicators (KPIs) model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    
    # Financial KPIs
    revenue_growth_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    profit_margin = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    return_on_investment = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Operational KPIs
    order_fulfillment_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    order_accuracy_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    average_order_processing_time = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Inventory KPIs
    inventory_turnover_ratio = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    stockout_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    carrying_cost_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Customer KPIs
    customer_satisfaction_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    customer_retention_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    average_customer_lifetime_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Supplier KPIs
    supplier_on_time_delivery_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    supplier_quality_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    average_supplier_lead_time = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Overall performance score
    overall_performance_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'performance_indicators'
        unique_together = ['date']
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['overall_performance_score']),
            models.Index(fields=['revenue_growth_rate']),
            models.Index(fields=['profit_margin']),
        ]

    def __str__(self):
        return f"KPIs - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate overall performance score"""
        # Weighted average of all KPIs
        weights = {
            'financial': 0.25,
            'operational': 0.25,
            'inventory': 0.20,
            'customer': 0.15,
            'supplier': 0.15,
        }
        
        financial_score = (self.revenue_growth_rate + self.profit_margin + self.return_on_investment) / 3
        operational_score = (self.order_fulfillment_rate + self.order_accuracy_rate + (100 - self.average_order_processing_time)) / 3
        inventory_score = (self.inventory_turnover_ratio + (100 - self.stockout_rate) + (100 - self.carrying_cost_percentage)) / 3
        customer_score = (self.customer_satisfaction_score + self.customer_retention_rate) / 2
        supplier_score = (self.supplier_on_time_delivery_rate + self.supplier_quality_rate + (100 - self.average_supplier_lead_time)) / 3
        
        self.overall_performance_score = (
            (financial_score * weights['financial']) +
            (operational_score * weights['operational']) +
            (inventory_score * weights['inventory']) +
            (customer_score * weights['customer']) +
            (supplier_score * weights['supplier'])
        )
        
        super().save(*args, **kwargs)


class ProductAnalytics(models.Model):
    """Product-specific analytics model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_id = models.UUIDField()
    product_name = models.CharField(max_length=200)
    product_sku = models.CharField(max_length=50)
    date = models.DateField()
    
    # Sales performance
    units_sold = models.IntegerField(default=0)
    revenue_generated = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    profit_generated = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    profit_margin = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Inventory performance
    average_stock_level = models.IntegerField(default=0)
    stockout_occurrences = models.IntegerField(default=0)
    overstock_occurrences = models.IntegerField(default=0)
    inventory_turnover_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Demand forecasting
    predicted_demand = models.IntegerField(default=0)
    actual_demand = models.IntegerField(default=0)
    forecast_accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Customer behavior
    unique_customers = models.IntegerField(default=0)
    repeat_purchases = models.IntegerField(default=0)
    average_customer_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    
    # Performance ranking
    performance_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    category_rank = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'product_analytics'
        unique_together = ['product_id', 'date']
        indexes = [
            models.Index(fields=['product_id', 'date']),
            models.Index(fields=['performance_score']),
            models.Index(fields=['revenue_generated']),
            models.Index(fields=['inventory_turnover_rate']),
        ]

    def __str__(self):
        return f"{self.product_name} - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate derived metrics"""
        if self.revenue_generated > 0:
            self.profit_margin = (self.profit_generated / self.revenue_generated) * 100
        
        if self.actual_demand > 0:
            self.forecast_accuracy = (1 - abs(self.predicted_demand - self.actual_demand) / self.actual_demand) * 100
        
        # Calculate performance score
        self.performance_score = (
            (self.profit_margin * 0.3) +
            (self.inventory_turnover_rate * 0.2) +
            (self.forecast_accuracy * 0.2) +
            (self.average_customer_rating * 20) +  # Scale 0-5 to 0-100
            ((100 - self.stockout_occurrences) * 0.1)
        )
        
        super().save(*args, **kwargs)


class WarehouseAnalytics(models.Model):
    """Warehouse-specific analytics model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    warehouse_id = models.UUIDField()
    warehouse_name = models.CharField(max_length=200)
    date = models.DateField()
    
    # Capacity utilization
    total_capacity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    used_capacity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    utilization_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Operational efficiency
    orders_processed = models.IntegerField(default=0)
    orders_per_hour = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    average_picking_time = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    order_accuracy_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Cost metrics
    operational_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cost_per_order = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cost_per_square_foot = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Quality metrics
    damaged_items = models.IntegerField(default=0)
    returns_processed = models.IntegerField(default=0)
    quality_issues_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Safety metrics
    safety_incidents = models.IntegerField(default=0)
    days_since_last_incident = models.IntegerField(default=0)
    safety_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Overall performance
    efficiency_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'warehouse_analytics'
        unique_together = ['warehouse_id', 'date']
        indexes = [
            models.Index(fields=['warehouse_id', 'date']),
            models.Index(fields=['efficiency_score']),
            models.Index(fields=['utilization_percentage']),
            models.Index(fields=['order_accuracy_rate']),
        ]

    def __str__(self):
        return f"{self.warehouse_name} - {self.date}"

    def save(self, *args, **kwargs):
        """Override save to calculate derived metrics"""
        if self.total_capacity > 0:
            self.utilization_percentage = (self.used_capacity / self.total_capacity) * 100
        
        if self.orders_processed > 0:
            self.cost_per_order = self.operational_cost / self.orders_processed
        
        if self.total_capacity > 0:
            self.cost_per_square_foot = self.operational_cost / self.total_capacity
        
        # Calculate efficiency score
        self.efficiency_score = (
            (self.utilization_percentage * 0.25) +
            (self.order_accuracy_rate * 0.25) +
            ((100 - self.quality_issues_percentage) * 0.2) +
            (self.safety_score * 0.2) +
            ((100 - self.average_picking_time) * 0.1)
        )
        
        super().save(*args, **kwargs)


class TrendAnalysis(models.Model):
    """Trend analysis model for historical data patterns"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    metric_name = models.CharField(max_length=100)
    metric_type = models.CharField(max_length=50)  # sales, inventory, supplier, etc.
    period_start = models.DateField()
    period_end = models.DateField()
    
    # Trend data
    current_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    previous_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    change_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    change_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Trend direction
    trend_direction = models.CharField(max_length=20, choices=[
        ('increasing', 'Increasing'),
        ('decreasing', 'Decreasing'),
        ('stable', 'Stable'),
        ('fluctuating', 'Fluctuating'),
    ])
    
    # Seasonality
    is_seasonal = models.BooleanField(default=False)
    seasonal_pattern = models.CharField(max_length=50, blank=True)
    
    # Forecast
    forecast_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    confidence_interval = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'trend_analysis'
        indexes = [
            models.Index(fields=['metric_name', 'period_start']),
            models.Index(fields=['trend_direction']),
            models.Index(fields=['change_percentage']),
        ]

    def __str__(self):
        return f"{self.metric_name} - {self.period_start} to {self.period_end}"

    def save(self, *args, **kwargs):
        """Override save to calculate change metrics"""
        self.change_amount = self.current_value - self.previous_value
        
        if self.previous_value != 0:
            self.change_percentage = (self.change_amount / self.previous_value) * 100
        
        # Determine trend direction
        if self.change_percentage > 5:
            self.trend_direction = 'increasing'
        elif self.change_percentage < -5:
            self.trend_direction = 'decreasing'
        elif abs(self.change_percentage) <= 5:
            self.trend_direction = 'stable'
        else:
            self.trend_direction = 'fluctuating'
        
        super().save(*args, **kwargs)
