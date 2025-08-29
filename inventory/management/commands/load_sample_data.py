from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid
from datetime import date, timedelta
import random

from inventory.models import (
    Warehouse, Location, Category, Supplier, Product, 
    ProductVariant, InventoryItem, StockMovement
)
from orders.models import PurchaseOrder, PurchaseOrderItem, SalesOrder, SalesOrderItem
from analytics.models import (
    SalesMetrics, InventoryMetrics, SupplierMetrics, 
    PerformanceIndicators, ProductAnalytics, WarehouseAnalytics
)


class Command(BaseCommand):
    help = 'Load comprehensive sample data for Warehouse Management System'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before loading sample data',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            self.clear_data()

        self.stdout.write('Loading sample data...')
        
        # Create users
        users = self.create_users()
        
        # Create warehouses and locations
        warehouses = self.create_warehouses(users)
        
        # Create categories
        categories = self.create_categories()
        
        # Create suppliers
        suppliers = self.create_suppliers()
        
        # Create products
        products = self.create_products(categories, suppliers)
        
        # Create inventory items
        self.create_inventory_items(products, warehouses)
        
        # Create orders
        self.create_orders(products, suppliers, users)
        
        # Create analytics data
        self.create_analytics_data()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully loaded sample data!')
        )

    def clear_data(self):
        """Clear all existing data"""
        WarehouseAnalytics.objects.all().delete()
        ProductAnalytics.objects.all().delete()
        PerformanceIndicators.objects.all().delete()
        SupplierMetrics.objects.all().delete()
        InventoryMetrics.objects.all().delete()
        SalesMetrics.objects.all().delete()
        
        SalesOrderItem.objects.all().delete()
        SalesOrder.objects.all().delete()
        PurchaseOrderItem.objects.all().delete()
        PurchaseOrder.objects.all().delete()
        
        StockMovement.objects.all().delete()
        InventoryItem.objects.all().delete()
        ProductVariant.objects.all().delete()
        Product.objects.all().delete()
        Supplier.objects.all().delete()
        Category.objects.all().delete()
        Location.objects.all().delete()
        Warehouse.objects.all().delete()

    def create_users(self):
        """Create sample users"""
        users = []
        
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@warehouse.com',
                password='admin123'
            )
            users.append(admin)
        
        # Create regular users
        user_data = [
            {'username': 'manager1', 'email': 'manager1@warehouse.com', 'first_name': 'John', 'last_name': 'Manager'},
            {'username': 'operator1', 'email': 'operator1@warehouse.com', 'first_name': 'Jane', 'last_name': 'Operator'},
            {'username': 'analyst1', 'email': 'analyst1@warehouse.com', 'first_name': 'Bob', 'last_name': 'Analyst'},
        ]
        
        for data in user_data:
            if not User.objects.filter(username=data['username']).exists():
                user = User.objects.create_user(
                    username=data['username'],
                    email=data['email'],
                    password='password123',
                    first_name=data['first_name'],
                    last_name=data['last_name']
                )
                users.append(user)
        
        return users

    def create_warehouses(self, users):
        """Create sample warehouses and locations"""
        warehouses = []
        
        warehouse_data = [
            {
                'name': 'Main Distribution Center',
                'address': '123 Industrial Blvd, Business District',
                'city': 'New York',
                'country': 'USA',
                'postal_code': '10001',
                'phone': '+1-555-0101',
                'email': 'main@warehouse.com',
                'manager': users[0] if users else None,
            },
            {
                'name': 'West Coast Warehouse',
                'address': '456 Logistics Ave, Port Area',
                'city': 'Los Angeles',
                'country': 'USA',
                'postal_code': '90210',
                'phone': '+1-555-0102',
                'email': 'west@warehouse.com',
                'manager': users[1] if len(users) > 1 else None,
            },
            {
                'name': 'European Hub',
                'address': '789 Supply Chain St, Industrial Zone',
                'city': 'London',
                'country': 'UK',
                'postal_code': 'SW1A 1AA',
                'phone': '+44-20-7946-0958',
                'email': 'europe@warehouse.com',
                'manager': users[2] if len(users) > 2 else None,
            },
        ]
        
        for data in warehouse_data:
            warehouse = Warehouse.objects.create(**data)
            warehouses.append(warehouse)
            
            # Create locations for each warehouse
            self.create_locations_for_warehouse(warehouse)
        
        return warehouses

    def create_locations_for_warehouse(self, warehouse):
        """Create sample locations for a warehouse"""
        location_types = ['zone', 'aisle', 'shelf', 'bin']
        
        for zone_num in range(1, 4):
            zone = Location.objects.create(
                warehouse=warehouse,
                name=f'Zone {zone_num}',
                location_type='zone',
                capacity=1000.0,
                temperature_min=18.0,
                temperature_max=22.0,
            )
            
            for aisle_num in range(1, 6):
                aisle = Location.objects.create(
                    warehouse=warehouse,
                    parent_location=zone,
                    name=f'Aisle {zone_num}-{aisle_num}',
                    location_type='aisle',
                    capacity=200.0,
                )
                
                for shelf_num in range(1, 4):
                    shelf = Location.objects.create(
                        warehouse=warehouse,
                        parent_location=aisle,
                        name=f'Shelf {zone_num}-{aisle_num}-{shelf_num}',
                        location_type='shelf',
                        capacity=50.0,
                    )
                    
                    for bin_num in range(1, 6):
                        Location.objects.create(
                            warehouse=warehouse,
                            parent_location=shelf,
                            name=f'Bin {zone_num}-{aisle_num}-{shelf_num}-{bin_num}',
                            location_type='bin',
                            capacity=10.0,
                        )

    def create_categories(self):
        """Create sample product categories"""
        categories = []
        
        category_data = [
            {'name': 'Electronics', 'description': 'Electronic devices and accessories'},
            {'name': 'Clothing', 'description': 'Apparel and fashion items'},
            {'name': 'Home & Garden', 'description': 'Home improvement and garden supplies'},
            {'name': 'Sports & Outdoors', 'description': 'Sports equipment and outdoor gear'},
            {'name': 'Books & Media', 'description': 'Books, movies, and media'},
            {'name': 'Automotive', 'description': 'Automotive parts and accessories'},
            {'name': 'Health & Beauty', 'description': 'Health and beauty products'},
            {'name': 'Toys & Games', 'description': 'Toys and entertainment items'},
        ]
        
        for data in category_data:
            category, created = Category.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            categories.append(category)
            
            # Create subcategories
            subcategories = {
                'Electronics': ['Smartphones', 'Laptops', 'Audio Equipment', 'Gaming'],
                'Clothing': ['Men\'s Wear', 'Women\'s Wear', 'Children\'s Wear', 'Accessories'],
                'Home & Garden': ['Tools', 'Furniture', 'Decor', 'Plants'],
                'Sports & Outdoors': ['Fitness', 'Camping', 'Team Sports', 'Water Sports'],
                'Books & Media': ['Fiction', 'Non-Fiction', 'Educational', 'Entertainment'],
                'Automotive': ['Engine Parts', 'Exterior', 'Interior', 'Maintenance'],
                'Health & Beauty': ['Skincare', 'Haircare', 'Makeup', 'Supplements'],
                'Toys & Games': ['Board Games', 'Action Figures', 'Educational', 'Outdoor Toys'],
            }
            
            for subcategory_name in subcategories.get(category.name, []):
                Category.objects.get_or_create(
                    name=subcategory_name,
                    defaults={
                        'description': f'{subcategory_name} products',
                        'parent_category': category
                    }
                )
        
        return categories

    def create_suppliers(self):
        """Create sample suppliers"""
        suppliers = []
        
        supplier_data = [
            {
                'name': 'TechCorp Industries',
                'contact_person': 'Sarah Johnson',
                'email': 'sarah@techcorp.com',
                'phone': '+1-555-0201',
                'address': '100 Tech Street, Silicon Valley, CA 94025',
                'city': 'San Francisco',
                'country': 'USA',
                'postal_code': '94025',
                'tax_id': 'TAX123456',
                'payment_terms': 30,
                'credit_limit': 50000.00,
                'rating': 4.5,
            },
            {
                'name': 'Global Textiles Ltd',
                'contact_person': 'Michael Chen',
                'email': 'michael@globaltextiles.com',
                'phone': '+1-555-0202',
                'address': '200 Fashion Ave, Design District, NY 10001',
                'city': 'New York',
                'country': 'USA',
                'postal_code': '10001',
                'tax_id': 'TAX789012',
                'payment_terms': 45,
                'credit_limit': 75000.00,
                'rating': 4.2,
            },
            {
                'name': 'EuroHome Supplies',
                'contact_person': 'Emma Wilson',
                'email': 'emma@eurohome.com',
                'phone': '+44-20-7946-0959',
                'address': '300 Home Street, London, UK SW1A 1AB',
                'city': 'London',
                'country': 'UK',
                'postal_code': 'SW1A 1AB',
                'tax_id': 'VAT123456',
                'payment_terms': 60,
                'credit_limit': 100000.00,
                'rating': 4.8,
            },
            {
                'name': 'SportGear International',
                'contact_person': 'David Rodriguez',
                'email': 'david@sportgear.com',
                'phone': '+1-555-0203',
                'address': '400 Sports Blvd, Athletic District, CA 90210',
                'city': 'Los Angeles',
                'country': 'USA',
                'postal_code': '90210',
                'tax_id': 'TAX345678',
                'payment_terms': 30,
                'credit_limit': 60000.00,
                'rating': 4.6,
            },
            {
                'name': 'BookWorld Publishers',
                'contact_person': 'Lisa Thompson',
                'email': 'lisa@bookworld.com',
                'phone': '+1-555-0204',
                'address': '500 Literary Lane, Education District, MA 02101',
                'city': 'Boston',
                'country': 'USA',
                'postal_code': '02101',
                'tax_id': 'TAX901234',
                'payment_terms': 30,
                'credit_limit': 40000.00,
                'rating': 4.4,
            },
        ]
        
        for data in supplier_data:
            supplier = Supplier.objects.create(**data)
            suppliers.append(supplier)
        
        return suppliers

    def create_products(self, categories, suppliers):
        """Create sample products"""
        products = []
        
        product_data = [
            # Electronics
            {
                'sku': 'ELEC-001',
                'name': 'Smartphone Pro Max',
                'description': 'Latest smartphone with advanced features',
                'category': categories[0],
                'supplier': suppliers[0],
                'weight': 0.200,
                'dimensions': '15x8x1cm',
                'cost_price': 450.00,
                'selling_price': 699.99,
                'min_stock_level': 10,
                'max_stock_level': 100,
                'reorder_point': 15,
                'reorder_quantity': 25,
                'is_perishable': False,
                'barcode': '1234567890123',
            },
            {
                'sku': 'ELEC-002',
                'name': 'Laptop Ultra',
                'description': 'High-performance laptop for professionals',
                'category': categories[0],
                'supplier': suppliers[0],
                'weight': 2.500,
                'dimensions': '35x25x2cm',
                'cost_price': 800.00,
                'selling_price': 1299.99,
                'min_stock_level': 5,
                'max_stock_level': 50,
                'reorder_point': 8,
                'reorder_quantity': 15,
                'is_perishable': False,
                'barcode': '1234567890124',
            },
            # Clothing
            {
                'sku': 'CLOTH-001',
                'name': 'Premium Denim Jacket',
                'description': 'High-quality denim jacket for all seasons',
                'category': categories[1],
                'supplier': suppliers[1],
                'weight': 0.800,
                'dimensions': '60x50x5cm',
                'cost_price': 35.00,
                'selling_price': 89.99,
                'min_stock_level': 20,
                'max_stock_level': 200,
                'reorder_point': 30,
                'reorder_quantity': 50,
                'is_perishable': False,
                'barcode': '1234567890125',
            },
            {
                'sku': 'CLOTH-002',
                'name': 'Designer T-Shirt',
                'description': 'Comfortable designer t-shirt',
                'category': categories[1],
                'supplier': suppliers[1],
                'weight': 0.200,
                'dimensions': '30x25x2cm',
                'cost_price': 8.00,
                'selling_price': 24.99,
                'min_stock_level': 50,
                'max_stock_level': 500,
                'reorder_point': 75,
                'reorder_quantity': 100,
                'is_perishable': False,
                'barcode': '1234567890126',
            },
            # Home & Garden
            {
                'sku': 'HOME-001',
                'name': 'Garden Tool Set',
                'description': 'Complete set of essential garden tools',
                'category': categories[2],
                'supplier': suppliers[2],
                'weight': 3.500,
                'dimensions': '40x30x15cm',
                'cost_price': 45.00,
                'selling_price': 79.99,
                'min_stock_level': 15,
                'max_stock_level': 150,
                'reorder_point': 20,
                'reorder_quantity': 30,
                'is_perishable': False,
                'barcode': '1234567890127',
            },
            {
                'sku': 'HOME-002',
                'name': 'LED Desk Lamp',
                'description': 'Modern LED desk lamp with adjustable brightness',
                'category': categories[2],
                'supplier': suppliers[2],
                'weight': 1.200,
                'dimensions': '25x15x45cm',
                'cost_price': 25.00,
                'selling_price': 49.99,
                'min_stock_level': 25,
                'max_stock_level': 250,
                'reorder_point': 35,
                'reorder_quantity': 50,
                'is_perishable': False,
                'barcode': '1234567890128',
            },
            # Sports & Outdoors
            {
                'sku': 'SPORT-001',
                'name': 'Fitness Tracker',
                'description': 'Advanced fitness tracking device',
                'category': categories[3],
                'supplier': suppliers[3],
                'weight': 0.050,
                'dimensions': '5x3x1cm',
                'cost_price': 30.00,
                'selling_price': 79.99,
                'min_stock_level': 30,
                'max_stock_level': 300,
                'reorder_point': 40,
                'reorder_quantity': 60,
                'is_perishable': False,
                'barcode': '1234567890129',
            },
            {
                'sku': 'SPORT-002',
                'name': 'Camping Tent',
                'description': '4-person camping tent with weather protection',
                'category': categories[3],
                'supplier': suppliers[3],
                'weight': 4.500,
                'dimensions': '60x40x20cm',
                'cost_price': 120.00,
                'selling_price': 199.99,
                'min_stock_level': 8,
                'max_stock_level': 80,
                'reorder_point': 12,
                'reorder_quantity': 20,
                'is_perishable': False,
                'barcode': '1234567890130',
            },
        ]
        
        for data in product_data:
            product = Product.objects.create(**data)
            products.append(product)
            
            # Create variants for some products
            if 'Jacket' in product.name or 'T-Shirt' in product.name:
                sizes = ['S', 'M', 'L', 'XL']
                colors = ['Black', 'Blue', 'White', 'Red']
                
                for size in sizes:
                    for color in colors:
                        ProductVariant.objects.create(
                            product=product,
                            variant_name=f'{color} {size}',
                            sku=f'{product.sku}-{color[:3]}-{size}',
                            cost_price=product.cost_price,
                            selling_price=product.selling_price,
                            weight=product.weight,
                        )
        
        return products

    def create_inventory_items(self, products, warehouses):
        """Create sample inventory items"""
        locations = Location.objects.filter(location_type='bin')
        
        for product in products:
            # Create inventory items in different locations
            for warehouse in warehouses:
                warehouse_locations = locations.filter(warehouse=warehouse)[:3]
                
                for location in warehouse_locations:
                    quantity = random.randint(5, 50)
                    
                    InventoryItem.objects.create(
                        product=product,
                        location=location,
                        quantity=quantity,
                        reserved_quantity=random.randint(0, 5),
                        unit_cost=product.cost_price,
                        batch_number=f'BATCH-{product.sku}-{warehouse.id}',
                        lot_number=f'LOT-{product.sku}-{warehouse.id}',
                        expiry_date=date.today() + timedelta(days=random.randint(30, 365)),
                        manufacturing_date=date.today() - timedelta(days=random.randint(1, 30)),
                        quality_status='good',
                    )

    def create_orders(self, products, suppliers, users):
        """Create sample orders"""
        # Create purchase orders
        for supplier in suppliers:
            for _ in range(random.randint(2, 5)):
                po = PurchaseOrder.objects.create(
                    po_number=f'PO-{supplier.id}-{random.randint(1000, 9999)}',
                    supplier=supplier,
                    order_date=date.today() - timedelta(days=random.randint(1, 30)),
                    expected_delivery_date=date.today() + timedelta(days=random.randint(1, 14)),
                    status=random.choice(['ordered', 'partial_received', 'received']),
                    priority=random.choice(['low', 'normal', 'high']),
                    created_by=users[0] if users else None,
                )
                
                # Add items to purchase order
                for _ in range(random.randint(1, 5)):
                    product = random.choice(products)
                    quantity = random.randint(10, 100)
                    
                    PurchaseOrderItem.objects.create(
                        purchase_order=po,
                        product=product,
                        quantity=quantity,
                        unit_cost=product.cost_price,
                        expected_delivery_date=po.expected_delivery_date,
                    )
        
        # Create sales orders
        customers = ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Brown', 'Charlie Wilson']
        
        for _ in range(20):
            customer = random.choice(customers)
            so = SalesOrder.objects.create(
                order_number=f'SO-{random.randint(1000, 9999)}',
                customer_name=customer,
                customer_email=f'{customer.lower().replace(" ", ".")}@example.com',
                customer_phone=f'+1-555-{random.randint(1000, 9999)}',
                order_date=date.today() - timedelta(days=random.randint(1, 30)),
                required_date=date.today() + timedelta(days=random.randint(1, 7)),
                status=random.choice(['confirmed', 'processing', 'shipped', 'delivered']),
                priority=random.choice(['low', 'normal', 'high']),
                shipping_address=f'{random.randint(100, 999)} Main St',
                shipping_city=random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston']),
                shipping_country='USA',
                shipping_postal_code=f'{random.randint(10000, 99999)}',
                created_by=users[0] if users else None,
            )
            
            # Add items to sales order
            for _ in range(random.randint(1, 4)):
                product = random.choice(products)
                quantity = random.randint(1, 10)
                
                SalesOrderItem.objects.create(
                    sales_order=so,
                    product=product,
                    quantity=quantity,
                    unit_price=product.selling_price,
                )

    def create_analytics_data(self):
        """Create sample analytics data"""
        # Create metrics for the last 30 days
        for i in range(30):
            date = date.today() - timedelta(days=i)
            
            # Sales metrics
            SalesMetrics.objects.create(
                date=date,
                total_sales=Decimal(random.randint(5000, 50000)),
                total_orders=random.randint(10, 100),
                total_products_sold=random.randint(50, 500),
                gross_revenue=Decimal(random.randint(5000, 50000)),
                net_revenue=Decimal(random.randint(4500, 45000)),
                cost_of_goods_sold=Decimal(random.randint(3000, 30000)),
                gross_profit=Decimal(random.randint(1500, 15000)),
                unique_customers=random.randint(5, 50),
                repeat_customers=random.randint(1, 10),
            )
            
            # Inventory metrics
            InventoryMetrics.objects.create(
                date=date,
                total_products=random.randint(100, 1000),
                total_sku_count=random.randint(200, 2000),
                total_inventory_value=Decimal(random.randint(100000, 1000000)),
                in_stock_products=random.randint(80, 800),
                low_stock_products=random.randint(5, 50),
                out_of_stock_products=random.randint(1, 20),
                overstocked_products=random.randint(1, 30),
                inventory_turnover_rate=Decimal(random.uniform(8, 16)),
                total_warehouse_capacity=Decimal(random.randint(50000, 500000)),
                used_capacity=Decimal(random.randint(30000, 300000)),
                damaged_items=random.randint(0, 10),
                expired_items=random.randint(0, 5),
            )
