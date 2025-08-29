from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class Warehouse(models.Model):
    """Warehouse location model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'warehouse'
        verbose_name = 'Warehouse'
        verbose_name_plural = 'Warehouses'

    def __str__(self):
        return self.name

    @property
    def total_capacity(self):
        """Calculate total warehouse capacity"""
        return sum(location.capacity for location in self.locations.all())

    @property
    def current_utilization(self):
        """Calculate current warehouse utilization percentage"""
        if self.total_capacity == 0:
            return 0
        return (self.used_capacity / self.total_capacity) * 100

    @property
    def used_capacity(self):
        """Calculate used capacity"""
        return sum(location.used_capacity for location in self.locations.all())


class Location(models.Model):
    """Warehouse location/zones model"""
    LOCATION_TYPES = [
        ('zone', 'Zone'),
        ('aisle', 'Aisle'),
        ('shelf', 'Shelf'),
        ('bin', 'Bin'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='locations')
    parent_location = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='child_locations')
    name = models.CharField(max_length=100)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPES)
    capacity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    temperature_min = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temperature_max = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity_min = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity_max = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'location'
        unique_together = ['warehouse', 'name']
        indexes = [
            models.Index(fields=['warehouse', 'location_type']),
            models.Index(fields=['parent_location']),
        ]

    def __str__(self):
        return f"{self.warehouse.name} - {self.name}"

    @property
    def used_capacity(self):
        """Calculate used capacity in this location"""
        return sum(item.quantity for item in self.inventory_items.all())

    @property
    def available_capacity(self):
        """Calculate available capacity"""
        return self.capacity - self.used_capacity

    @property
    def utilization_percentage(self):
        """Calculate utilization percentage"""
        if self.capacity == 0:
            return 0
        return (self.used_capacity / self.capacity) * 100


class Category(models.Model):
    """Product category model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent_category = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subcategories')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'category'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        indexes = [
            models.Index(fields=['parent_category']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name

    @property
    def total_products(self):
        """Get total number of products in this category"""
        return self.products.count()

    @property
    def total_value(self):
        """Calculate total inventory value for this category"""
        return sum(product.total_value for product in self.products.all())


class Supplier(models.Model):
    """Supplier model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    tax_id = models.CharField(max_length=50, blank=True)
    payment_terms = models.IntegerField(default=30)  # days
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(5)], default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'supplier'
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['rating']),
        ]

    def __str__(self):
        return self.name

    @property
    def total_orders(self):
        """Get total number of orders from this supplier"""
        return self.purchase_orders.count()

    @property
    def total_spent(self):
        """Calculate total amount spent with this supplier"""
        return sum(order.total_amount for order in self.purchase_orders.filter(status='completed'))


class Product(models.Model):
    """Product model with advanced features"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='products')
    
    # Product specifications
    weight = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    dimensions = models.CharField(max_length=100, blank=True)  # LxWxH
    unit_of_measure = models.CharField(max_length=20, default='pcs')
    
    # Pricing
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Inventory control
    min_stock_level = models.IntegerField(default=0)
    max_stock_level = models.IntegerField(null=True, blank=True)
    reorder_point = models.IntegerField(default=0)
    reorder_quantity = models.IntegerField(default=1)
    
    # Product lifecycle
    is_active = models.BooleanField(default=True)
    is_perishable = models.BooleanField(default=False)
    shelf_life_days = models.IntegerField(null=True, blank=True)
    
    # Tracking
    barcode = models.CharField(max_length=100, blank=True, unique=True)
    qr_code = models.CharField(max_length=100, blank=True, unique=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'product'
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['barcode']),
            models.Index(fields=['category']),
            models.Index(fields=['supplier']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def total_quantity(self):
        """Get total quantity across all locations"""
        return sum(item.quantity for item in self.inventory_items.all())

    @property
    def total_value(self):
        """Calculate total inventory value"""
        return self.total_quantity * self.cost_price

    @property
    def profit_margin(self):
        """Calculate profit margin percentage"""
        if self.cost_price == 0:
            return 0
        return ((self.selling_price - self.cost_price) / self.cost_price) * 100

    @property
    def is_low_stock(self):
        """Check if product is low on stock"""
        return self.total_quantity <= self.min_stock_level

    @property
    def days_of_inventory(self):
        """Calculate days of inventory based on average daily usage"""
        # This would need to be calculated based on historical data
        return 30  # Placeholder


class ProductVariant(models.Model):
    """Product variant model for different sizes, colors, etc."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    variant_name = models.CharField(max_length=100)  # e.g., "Red", "Large", "XL"
    sku = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, blank=True, unique=True)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    weight = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'product_variant'
        unique_together = ['product', 'variant_name']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['barcode']),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.variant_name}"


class InventoryItem(models.Model):
    """Inventory item model for tracking stock in specific locations"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory_items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True, related_name='inventory_items')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='inventory_items')
    
    # Stock information
    quantity = models.IntegerField(default=0)
    reserved_quantity = models.IntegerField(default=0)
    available_quantity = models.IntegerField(default=0)
    
    # Batch/Lot tracking
    batch_number = models.CharField(max_length=100, blank=True)
    lot_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    manufacturing_date = models.DateField(null=True, blank=True)
    
    # Quality control
    quality_status = models.CharField(max_length=20, choices=[
        ('good', 'Good'),
        ('damaged', 'Damaged'),
        ('expired', 'Expired'),
        ('quarantine', 'Quarantine'),
    ], default='good')
    
    # Cost tracking
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory_item'
        unique_together = ['product', 'variant', 'location', 'batch_number', 'lot_number']
        indexes = [
            models.Index(fields=['product', 'location']),
            models.Index(fields=['expiry_date']),
            models.Index(fields=['quality_status']),
            models.Index(fields=['batch_number']),
            models.Index(fields=['lot_number']),
        ]

    def __str__(self):
        return f"{self.product.name} at {self.location.name} - Qty: {self.quantity}"

    def save(self, *args, **kwargs):
        """Override save to calculate available quantity and total cost"""
        self.available_quantity = self.quantity - self.reserved_quantity
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        """Check if item is expired"""
        if self.expiry_date:
            return self.expiry_date < timezone.now().date()
        return False

    @property
    def days_until_expiry(self):
        """Calculate days until expiry"""
        if self.expiry_date:
            delta = self.expiry_date - timezone.now().date()
            return delta.days
        return None


class StockMovement(models.Model):
    """Stock movement model for tracking all inventory transactions"""
    MOVEMENT_TYPES = [
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('transfer', 'Transfer'),
        ('adjustment', 'Adjustment'),
        ('return', 'Return'),
        ('damage', 'Damage'),
        ('expiry', 'Expiry'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True, related_name='stock_movements')
    
    # Location information
    from_location = models.ForeignKey(Location, on_delete=models.CASCADE, null=True, blank=True, related_name='outgoing_movements')
    to_location = models.ForeignKey(Location, on_delete=models.CASCADE, null=True, blank=True, related_name='incoming_movements')
    
    # Movement details
    quantity = models.IntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Reference information
    reference_number = models.CharField(max_length=100, blank=True)  # PO, SO, Transfer ID
    reference_type = models.CharField(max_length=50, blank=True)  # Purchase Order, Sales Order, etc.
    
    # Batch/Lot information
    batch_number = models.CharField(max_length=100, blank=True)
    lot_number = models.CharField(max_length=100, blank=True)
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stock_movements')
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movement'
        indexes = [
            models.Index(fields=['movement_type']),
            models.Index(fields=['product', 'created_at']),
            models.Index(fields=['from_location', 'to_location']),
            models.Index(fields=['reference_number']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.movement_type} - {self.product.name} - Qty: {self.quantity}"

    def save(self, *args, **kwargs):
        """Override save to calculate total cost"""
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)


class StockAdjustment(models.Model):
    """Stock adjustment model for inventory corrections"""
    ADJUSTMENT_TYPES = [
        ('correction', 'Correction'),
        ('damage', 'Damage'),
        ('theft', 'Theft'),
        ('expiry', 'Expiry'),
        ('quality', 'Quality Control'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    adjustment_type = models.CharField(max_length=20, choices=ADJUSTMENT_TYPES)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_adjustments')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True, related_name='stock_adjustments')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='stock_adjustments')
    
    # Adjustment details
    quantity_before = models.IntegerField()
    quantity_after = models.IntegerField()
    quantity_adjusted = models.IntegerField()  # Can be negative
    
    # Cost impact
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost_impact = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Approval workflow
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_adjustments')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_adjustments')
    reason = models.TextField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'stock_adjustment'
        indexes = [
            models.Index(fields=['adjustment_type']),
            models.Index(fields=['product', 'location']),
            models.Index(fields=['is_approved']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.adjustment_type} - {self.product.name} - {self.quantity_adjusted}"

    def save(self, *args, **kwargs):
        """Override save to calculate quantity adjusted and cost impact"""
        self.quantity_adjusted = self.quantity_after - self.quantity_before
        self.total_cost_impact = self.quantity_adjusted * self.unit_cost
        super().save(*args, **kwargs)


class InventoryCount(models.Model):
    """Physical inventory count model"""
    COUNT_STATUS = [
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='inventory_counts')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, null=True, blank=True, related_name='inventory_counts')
    
    # Count details
    count_date = models.DateField()
    status = models.CharField(max_length=20, choices=COUNT_STATUS, default='planned')
    
    # Count results
    expected_items = models.IntegerField(default=0)
    counted_items = models.IntegerField(default=0)
    variance_items = models.IntegerField(default=0)
    expected_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    counted_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    variance_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_counts')
    completed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='completed_counts')
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory_count'
        indexes = [
            models.Index(fields=['warehouse', 'count_date']),
            models.Index(fields=['status']),
            models.Index(fields=['count_date']),
        ]

    def __str__(self):
        return f"Count {self.id} - {self.warehouse.name} - {self.count_date}"

    @property
    def accuracy_percentage(self):
        """Calculate count accuracy percentage"""
        if self.expected_items == 0:
            return 100
        return ((self.counted_items / self.expected_items) * 100)

    @property
    def variance_percentage(self):
        """Calculate variance percentage"""
        if self.expected_value == 0:
            return 0
        return ((self.variance_value / self.expected_value) * 100)
