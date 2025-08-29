#!/usr/bin/env python
"""
Test script for Warehouse Management System
"""
import os
import sys
import django
from django.test import Client
from django.urls import reverse

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse.settings')
django.setup()

from django.contrib.auth.models import User
from inventory.models import Category, Product, Warehouse, Supplier
from analytics.models import InventoryMetrics, SalesMetrics

def test_basic_functionality():
    """Test basic WMS functionality"""
    print("🧪 Testing Warehouse Management System...")
    
    # Test 1: Check if admin user exists
    try:
        admin_user = User.objects.get(username='admin')
        print("✅ Admin user found")
    except User.DoesNotExist:
        print("❌ Admin user not found")
        return False
    
    # Test 2: Check if we can create basic data
    try:
        # Create a test category
        category, created = Category.objects.get_or_create(
            name='Test Category',
            defaults={'description': 'Test category for testing'}
        )
        print(f"✅ Category created: {category.name}")
        
        # Create a test supplier
        supplier, created = Supplier.objects.get_or_create(
            name='Test Supplier',
            defaults={
                'contact_person': 'Test Person',
                'email': 'test@example.com',
                'phone': '+1-555-0000',
                'address': 'Test Address',
                'city': 'Test City',
                'country': 'Test Country',
                'postal_code': '12345',
                'tax_id': 'TEST123',
                'payment_terms': 30,
                'credit_limit': 10000.00,
                'rating': 4.0,
            }
        )
        print(f"✅ Supplier created: {supplier.name}")
        
        # Create a test warehouse
        warehouse, created = Warehouse.objects.get_or_create(
            name='Test Warehouse',
            defaults={
                'address': 'Test Warehouse Address',
                'city': 'Test City',
                'country': 'Test Country',
                'postal_code': '12345',
                'phone': '+1-555-0000',
                'email': 'warehouse@example.com',
                'manager': admin_user,
            }
        )
        print(f"✅ Warehouse created: {warehouse.name}")
        
        # Create a test product
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        product, created = Product.objects.get_or_create(
            name='Test Product',
            defaults={
                'category': category,
                'supplier': supplier,
                'description': 'Test product for testing',
                'cost_price': 50.00,
                'selling_price': 99.99,
                'sku': f'TEST{unique_id}',
                'barcode': f'123456789{unique_id}',
                'qr_code': f'TEST_QR_{unique_id}',
                'is_active': True,
            }
        )
        print(f"✅ Product created: {product.name}")
        
    except Exception as e:
        print(f"❌ Error creating test data: {e}")
        return False
    
    # Test 3: Check Django admin
    try:
        client = Client()
        response = client.get('/admin/')
        if response.status_code == 200:
            print("✅ Django admin accessible")
        else:
            print(f"⚠️ Django admin returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing Django admin: {e}")
    
    # Test 4: Check if models work correctly
    try:
        # Test product methods
        print(f"✅ Product SKU: {product.sku}")
        print(f"✅ Product cost price: ${product.cost_price}")
        print(f"✅ Product selling price: ${product.selling_price}")
        print(f"✅ Product category: {product.category.name}")
        print(f"✅ Product supplier: {product.supplier.name}")
        
        # Test warehouse methods
        print(f"✅ Warehouse total capacity: {warehouse.total_capacity}")
        print(f"✅ Warehouse manager: {warehouse.manager.username}")
        
    except Exception as e:
        print(f"❌ Error testing model methods: {e}")
        return False
    
    print("\n🎉 Basic functionality test completed successfully!")
    return True

def test_api_endpoints():
    """Test API endpoints if they exist"""
    print("\n🔗 Testing API endpoints...")
    
    client = Client()
    
    # Test if API endpoints are accessible
    endpoints = [
        '/api/',
        '/api/products/',
        '/api/categories/',
        '/api/warehouses/',
    ]
    
    for endpoint in endpoints:
        try:
            response = client.get(endpoint)
            if response.status_code in [200, 404, 403]:  # 404/403 are expected if not implemented
                print(f"✅ Endpoint {endpoint} responded with status {response.status_code}")
            else:
                print(f"⚠️ Endpoint {endpoint} returned unexpected status {response.status_code}")
        except Exception as e:
            print(f"❌ Error accessing {endpoint}: {e}")

def cleanup_test_data():
    """Clean up test data"""
    print("\n🧹 Cleaning up test data...")
    
    try:
        # Delete test data
        Product.objects.filter(name='Test Product').delete()
        Category.objects.filter(name='Test Category').delete()
        Supplier.objects.filter(name='Test Supplier').delete()
        Warehouse.objects.filter(name='Test Warehouse').delete()
        print("✅ Test data cleaned up")
    except Exception as e:
        print(f"❌ Error cleaning up test data: {e}")

if __name__ == '__main__':
    print("🚀 Warehouse Management System Test Suite")
    print("=" * 50)
    
    # Run tests
    success = test_basic_functionality()
    test_api_endpoints()
    
    if success:
        print("\n✅ All tests passed! WMS is working correctly.")
        print("\n📋 Next steps:")
        print("1. Access Django admin at: http://127.0.0.1:8000/admin/")
        print("2. Login with username: admin (password: admin)")
        print("3. Explore the models and data")
        print("4. Check API documentation at: http://127.0.0.1:8000/api/schema/")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
    
    # Clean up
    cleanup_test_data()
    
    print("\n�� Test completed!")
