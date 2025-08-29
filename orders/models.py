from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class PurchaseOrder(models.Model):
    """Purchase order model"""
    ORDER_STATUS = [
        ('draft', 'Draft'),
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('ordered', 'Ordered'),
        ('partial_received', 'Partially Received'),
        ('received', 'Fully Received'),
        ('cancelled', 'Cancelled'),
        ('closed', 'Closed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    po_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey('inventory.Supplier', on_delete=models.CASCADE, related_name='purchase_orders')
    
    # Order details
    order_date = models.DateField()
    expected_delivery_date = models.DateField()
    actual_delivery_date = models.DateField(null=True, blank=True)
    
    # Status and workflow
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='draft')
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], default='normal')
    
    # Financial information
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Payment information
    payment_terms = models.IntegerField(default=30)  # days
    payment_status = models.CharField(max_length=20, choices=[
        ('unpaid', 'Unpaid'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
    ], default='unpaid')
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_purchase_orders')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_purchase_orders')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Additional information
    notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'purchase_order'
        indexes = [
            models.Index(fields=['po_number']),
            models.Index(fields=['supplier', 'order_date']),
            models.Index(fields=['status']),
            models.Index(fields=['expected_delivery_date']),
            models.Index(fields=['payment_status']),
        ]

    def __str__(self):
        return f"PO-{self.po_number} - {self.supplier.name}"

    def save(self, *args, **kwargs):
        """Override save to calculate total amount"""
        self.total_amount = self.subtotal + self.tax_amount + self.shipping_cost - self.discount_amount
        super().save(*args, **kwargs)

    @property
    def total_items(self):
        """Get total number of items in the order"""
        return sum(item.quantity for item in self.items.all())

    @property
    def received_items(self):
        """Get total number of received items"""
        return sum(item.received_quantity for item in self.items.all())

    @property
    def completion_percentage(self):
        """Calculate order completion percentage"""
        if self.total_items == 0:
            return 0
        return (self.received_items / self.total_items) * 100

    @property
    def is_overdue(self):
        """Check if order is overdue"""
        return self.expected_delivery_date < timezone.now().date() and self.status not in ['received', 'cancelled', 'closed']


class PurchaseOrderItem(models.Model):
    """Purchase order item model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='purchase_order_items')
    variant = models.ForeignKey('inventory.ProductVariant', on_delete=models.CASCADE, null=True, blank=True, related_name='purchase_order_items')
    
    # Item details
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    received_quantity = models.IntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Delivery tracking
    expected_delivery_date = models.DateField(null=True, blank=True)
    actual_delivery_date = models.DateField(null=True, blank=True)
    
    # Quality control
    quality_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('partial', 'Partially Accepted'),
    ], default='pending')
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'purchase_order_item'
        unique_together = ['purchase_order', 'product', 'variant']
        indexes = [
            models.Index(fields=['purchase_order', 'product']),
            models.Index(fields=['quality_status']),
            models.Index(fields=['expected_delivery_date']),
        ]

    def __str__(self):
        return f"{self.purchase_order.po_number} - {self.product.name}"

    def save(self, *args, **kwargs):
        """Override save to calculate total cost"""
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)

    @property
    def remaining_quantity(self):
        """Calculate remaining quantity to be received"""
        return self.quantity - self.received_quantity

    @property
    def is_fully_received(self):
        """Check if item is fully received"""
        return self.received_quantity >= self.quantity


class SalesOrder(models.Model):
    """Sales order model"""
    ORDER_STATUS = [
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('ready_for_shipment', 'Ready for Shipment'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('returned', 'Returned'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=50, unique=True)
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20, blank=True)
    
    # Order details
    order_date = models.DateField()
    required_date = models.DateField()
    shipped_date = models.DateField(null=True, blank=True)
    delivered_date = models.DateField(null=True, blank=True)
    
    # Status and priority
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='draft')
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], default='normal')
    
    # Financial information
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Payment information
    payment_method = models.CharField(max_length=50, blank=True)
    payment_status = models.CharField(max_length=20, choices=[
        ('unpaid', 'Unpaid'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded'),
    ], default='unpaid')
    
    # Shipping information
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_country = models.CharField(max_length=100)
    shipping_postal_code = models.CharField(max_length=20)
    tracking_number = models.CharField(max_length=100, blank=True)
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_sales_orders')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_sales_orders')
    
    # Additional information
    notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sales_order'
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['customer_name', 'order_date']),
            models.Index(fields=['status']),
            models.Index(fields=['required_date']),
            models.Index(fields=['payment_status']),
        ]

    def __str__(self):
        return f"SO-{self.order_number} - {self.customer_name}"

    def save(self, *args, **kwargs):
        """Override save to calculate total amount"""
        self.total_amount = self.subtotal + self.tax_amount + self.shipping_cost - self.discount_amount
        super().save(*args, **kwargs)

    @property
    def total_items(self):
        """Get total number of items in the order"""
        return sum(item.quantity for item in self.items.all())

    @property
    def shipped_items(self):
        """Get total number of shipped items"""
        return sum(item.shipped_quantity for item in self.items.all())

    @property
    def fulfillment_percentage(self):
        """Calculate order fulfillment percentage"""
        if self.total_items == 0:
            return 0
        return (self.shipped_items / self.total_items) * 100

    @property
    def is_overdue(self):
        """Check if order is overdue"""
        return self.required_date < timezone.now().date() and self.status not in ['delivered', 'cancelled', 'returned']


class SalesOrderItem(models.Model):
    """Sales order item model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='sales_order_items')
    variant = models.ForeignKey('inventory.ProductVariant', on_delete=models.CASCADE, null=True, blank=True, related_name='sales_order_items')
    
    # Item details
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    shipped_quantity = models.IntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Inventory allocation
    allocated_quantity = models.IntegerField(default=0)
    available_quantity = models.IntegerField(default=0)
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sales_order_item'
        unique_together = ['sales_order', 'product', 'variant']
        indexes = [
            models.Index(fields=['sales_order', 'product']),
            models.Index(fields=['allocated_quantity']),
        ]

    def __str__(self):
        return f"{self.sales_order.order_number} - {self.product.name}"

    def save(self, *args, **kwargs):
        """Override save to calculate total price"""
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    @property
    def remaining_quantity(self):
        """Calculate remaining quantity to be shipped"""
        return self.quantity - self.shipped_quantity

    @property
    def is_fully_shipped(self):
        """Check if item is fully shipped"""
        return self.shipped_quantity >= self.quantity


class TransferOrder(models.Model):
    """Internal transfer order model"""
    TRANSFER_STATUS = [
        ('draft', 'Draft'),
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('in_transit', 'In Transit'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transfer_number = models.CharField(max_length=50, unique=True)
    
    # Transfer details
    from_warehouse = models.ForeignKey('inventory.Warehouse', on_delete=models.CASCADE, related_name='outgoing_transfers')
    to_warehouse = models.ForeignKey('inventory.Warehouse', on_delete=models.CASCADE, related_name='incoming_transfers')
    
    # Dates
    transfer_date = models.DateField()
    expected_delivery_date = models.DateField()
    actual_delivery_date = models.DateField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=TRANSFER_STATUS, default='draft')
    priority = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], default='normal')
    
    # Cost tracking
    transfer_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # User tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_transfers')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_transfers')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Additional information
    reason = models.TextField()
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transfer_order'
        indexes = [
            models.Index(fields=['transfer_number']),
            models.Index(fields=['from_warehouse', 'to_warehouse']),
            models.Index(fields=['status']),
            models.Index(fields=['transfer_date']),
        ]

    def __str__(self):
        return f"TO-{self.transfer_number} - {self.from_warehouse.name} to {self.to_warehouse.name}"

    @property
    def total_items(self):
        """Get total number of items in the transfer"""
        return sum(item.quantity for item in self.items.all())

    @property
    def transferred_items(self):
        """Get total number of transferred items"""
        return sum(item.transferred_quantity for item in self.items.all())

    @property
    def completion_percentage(self):
        """Calculate transfer completion percentage"""
        if self.total_items == 0:
            return 0
        return (self.transferred_items / self.total_items) * 100

    @property
    def is_overdue(self):
        """Check if transfer is overdue"""
        return self.expected_delivery_date < timezone.now().date() and self.status not in ['completed', 'cancelled']


class TransferOrderItem(models.Model):
    """Transfer order item model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transfer_order = models.ForeignKey(TransferOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.CASCADE, related_name='transfer_order_items')
    variant = models.ForeignKey('inventory.ProductVariant', on_delete=models.CASCADE, null=True, blank=True, related_name='transfer_order_items')
    
    # Item details
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    transferred_quantity = models.IntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transfer_order_item'
        unique_together = ['transfer_order', 'product', 'variant']
        indexes = [
            models.Index(fields=['transfer_order', 'product']),
        ]

    def __str__(self):
        return f"{self.transfer_order.transfer_number} - {self.product.name}"

    def save(self, *args, **kwargs):
        """Override save to calculate total cost"""
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)

    @property
    def remaining_quantity(self):
        """Calculate remaining quantity to be transferred"""
        return self.quantity - self.transferred_quantity

    @property
    def is_fully_transferred(self):
        """Check if item is fully transferred"""
        return self.transferred_quantity >= self.quantity


class OrderTracking(models.Model):
    """Order tracking and history model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Order reference
    order_type = models.CharField(max_length=20, choices=[
        ('purchase', 'Purchase Order'),
        ('sales', 'Sales Order'),
        ('transfer', 'Transfer Order'),
    ])
    order_id = models.UUIDField()
    
    # Tracking details
    status = models.CharField(max_length=50)
    previous_status = models.CharField(max_length=50, blank=True)
    status_change_date = models.DateTimeField()
    
    # User tracking
    changed_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='order_status_changes')
    
    # Additional information
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'order_tracking'
        indexes = [
            models.Index(fields=['order_type', 'order_id']),
            models.Index(fields=['status_change_date']),
            models.Index(fields=['changed_by']),
        ]

    def __str__(self):
        return f"{self.order_type} - {self.order_id} - {self.status}"


class OrderNotification(models.Model):
    """Order notification model for alerts and reminders"""
    NOTIFICATION_TYPES = [
        ('order_created', 'Order Created'),
        ('order_approved', 'Order Approved'),
        ('order_shipped', 'Order Shipped'),
        ('order_delivered', 'Order Delivered'),
        ('order_overdue', 'Order Overdue'),
        ('payment_received', 'Payment Received'),
        ('stock_alert', 'Stock Alert'),
        ('delivery_reminder', 'Delivery Reminder'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Notification details
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Order reference
    order_type = models.CharField(max_length=20, choices=[
        ('purchase', 'Purchase Order'),
        ('sales', 'Sales Order'),
        ('transfer', 'Transfer Order'),
    ])
    order_id = models.UUIDField()
    
    # Recipient
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='order_notifications')
    
    # Status
    is_read = models.BooleanField(default=False)
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Additional data
    data = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'order_notification'
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['notification_type']),
            models.Index(fields=['order_type', 'order_id']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.notification_type} - {self.recipient.username}"

    @property
    def is_overdue(self):
        """Check if notification is overdue (older than 7 days)"""
        return (timezone.now() - self.created_at).days > 7
