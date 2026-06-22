#!/usr/bin/env python
import os
import sys
import subprocess

def fix_postgresql():
    print("=== FINAL POSTGRESQL FIX ===")
    
    # Step 1: Test direct connection
    print("1. Testing PostgreSQL connection...")
    try:
        import psycopg2
        conn = psycopg2.connect(
            dbname='rendezvous_db',
            user='postgres', 
            password='101500NI',
            host='localhost',
            port='5432'
        )
        conn.close()
        print("   OK: PostgreSQL connection successful")
    except Exception as e:
        print(f"   ERROR: {e}")
        print("   Please ensure:")
        print("   - PostgreSQL is running")
        print("   - Database 'rendezvous_db' exists")
        print("   - Password is correct")
        return False
    
    # Step 2: Run migrations
    print("2. Running migrations...")
    try:
        result = subprocess.run([sys.executable, 'manage.py', 'migrate'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("   OK: Migrations completed")
        else:
            print(f"   ERROR: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ERROR: {e}")
        return False
    
    # Step 3: Create admin user
    print("3. Creating admin user...")
    try:
        result = subprocess.run([
            sys.executable, 'manage.py', 'shell', '-c',
            "from rendezvous_hopital.models import CustomUser; admin = CustomUser.objects.create_user('admin@test.com', 'admin123', first_name='Admin', last_name='Test', is_staff=True, is_superuser=True, role='admin'); print(f'Admin created: {admin.email} (ID: {admin.id})')"
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   OK: {result.stdout.strip()}")
        else:
            print(f"   ERROR: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ERROR: {e}")
        return False
    
    # Step 4: Create sample data
    print("4. Creating sample data...")
    try:
        result = subprocess.run([sys.executable, 'create_sample_data.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("   OK: Sample data created")
        else:
            print(f"   ERROR: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ERROR: {e}")
        return False
    
    print("\n=== SETUP COMPLETE ===")
    print("PostgreSQL is now ready!")
    print("Login: admin@test.com / admin123")
    print("Run: python manage.py runserver")
    return True

if __name__ == "__main__":
    if fix_postgresql():
        print("\nSUCCESS: Ready for production!")
    else:
        print("\nFAILED: Check errors above")
        sys.exit(1)
