#!/usr/bin/env python3
"""Quick diagnostic script to test imports"""

import sys
import traceback

print("=" * 60)
print("BACKEND DIAGNOSTIC TEST")
print("=" * 60)

# Test 1: FastAPI
try:
    print("\n[1/7] Testing FastAPI import...", end=" ")
    from fastapi import FastAPI
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 2: App config
try:
    print("[2/7] Testing app.config import...", end=" ")
    from app.config import get_settings
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 3: Health route
try:
    print("[3/7] Testing app.routes.health import...", end=" ")
    from app.routes import health
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 4: Chat route
try:
    print("[4/7] Testing app.routes.chat import...", end=" ")
    from app.routes import chat
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 5: Weather route
try:
    print("[5/7] Testing app.routes.weather import...", end=" ")
    from app.routes import weather
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 6: Destinations route
try:
    print("[6/7] Testing app.routes.destinations import...", end=" ")
    from app.routes import destinations
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

# Test 7: Vector DB route
try:
    print("[7/7] Testing app.routes.vector_db_routes import...", end=" ")
    from app.routes import vector_db_routes
    print("✓")
except Exception as e:
    print(f"✗ FAILED: {e}")
    traceback.print_exc()

print("\n" + "=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
