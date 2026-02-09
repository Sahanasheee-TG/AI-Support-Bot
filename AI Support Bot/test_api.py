#!/usr/bin/env python3
"""
Simple test script to verify API endpoints are working
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_endpoints():
    print("Testing AI Customer Support Bot API...")
    print("=" * 50)
    
    # Test home endpoint
    try:
        response = requests.get("http://localhost:5000/")
        print(f"✓ Home endpoint: {response.status_code}")
    except:
        print("✗ Server not running. Start with: python backend/run.py")
        return
    
    # Test registration
    try:
        data = {"email": "test@example.com", "password": "test123"}
        response = requests.post(f"{BASE_URL}/auth/register", json=data)
        print(f"✓ Registration: {response.status_code}")
    except Exception as e:
        print(f"✗ Registration failed: {e}")
    
    # Test login
    try:
        data = {"email": "test@example.com", "password": "test123"}
        response = requests.post(f"{BASE_URL}/auth/login", json=data)
        print(f"✓ Login: {response.status_code}")
    except Exception as e:
        print(f"✗ Login failed: {e}")
    
    # Test ticket creation
    try:
        data = {
            "user_email": "test@example.com",
            "subject": "Test Ticket",
            "description": "This is a test ticket"
        }
        response = requests.post(f"{BASE_URL}/ticket/create", json=data)
        print(f"✓ Ticket creation: {response.status_code}")
    except Exception as e:
        print(f"✗ Ticket creation failed: {e}")
    
    # Test chat (requires API key)
    try:
        data = {"message": "Hello, how are you?"}
        response = requests.post(f"{BASE_URL}/chat/message", json=data)
        print(f"✓ Chat: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  AI Response: {result.get('response', 'No response')[:50]}...")
    except Exception as e:
        print(f"✗ Chat failed: {e}")
    
    print("=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    test_endpoints()