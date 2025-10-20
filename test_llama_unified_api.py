#!/usr/bin/env python3
"""
Test script for LLaMA-Powered Unified Financial API
Demonstrates the single endpoint that can handle any type of financial query
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"  # Change to your server URL
API_ENDPOINT = f"{BASE_URL}/api/analysis/chat/"
AUTH_TOKEN = "your_jwt_token_here"  # Replace with actual token

# Test queries covering all supported types
TEST_QUERIES = [
    # Capabilities queries
    {
        "query": "What are your capabilities?",
        "expected_type": "capabilities",
        "description": "Test capabilities query"
    },
    {
        "query": "What can you do?",
        "expected_type": "capabilities", 
        "description": "Test alternative capabilities query"
    },
    
    # Price queries
    {
        "query": "What is the price of BTC?",
        "expected_type": "price",
        "description": "Test BTC price query"
    },
    {
        "query": "How much is ETH worth?",
        "expected_type": "price",
        "description": "Test ETH price query"
    },
    
    # Prediction queries
    {
        "query": "Will BTC be 10x in 1 year?",
        "expected_type": "prediction",
        "description": "Test BTC prediction query"
    },
    {
        "query": "How much will ETH be worth in 6 months?",
        "expected_type": "prediction",
        "description": "Test ETH prediction query"
    },
    
    # Recommendation queries
    {
        "query": "Give me 3 volatile crypto coins",
        "expected_type": "recommendation",
        "description": "Test volatile crypto recommendation"
    },
    {
        "query": "What crypto should I buy?",
        "expected_type": "recommendation",
        "description": "Test general recommendation query"
    },
    
    # Analysis queries
    {
        "query": "Analyze the crypto market",
        "expected_type": "analysis",
        "description": "Test market analysis query"
    },
    {
        "query": "How is Bitcoin performing?",
        "expected_type": "analysis",
        "description": "Test Bitcoin performance analysis"
    },
    
    # General queries
    {
        "query": "Is BTC a good investment?",
        "expected_type": "general",
        "description": "Test general investment question"
    },
    {
        "query": "Should I buy ETH now?",
        "expected_type": "general",
        "description": "Test general buying advice"
    }
]


def make_api_request(query: str, user_context: Dict = None) -> Dict[str, Any]:
    """
    Make a request to the unified financial chat API
    """
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {AUTH_TOKEN}'
    }
    
    payload = {
        'query': query,
        'user_context': user_context or {
            'risk_tolerance': 'medium',
            'portfolio_size': 5000,
            'investment_goals': 'long_term'
        },
        'conversation_history': [],
        'session_id': f'test_session_{int(time.time())}',
        'response_format': 'structured'
    }
    
    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'Request failed: {str(e)}',
            'query': query
        }


def test_llama_status():
    """
    Test LLaMA server status
    """
    print("🔍 Testing LLaMA Status...")
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/analysis/llama-status/",
            headers={'Authorization': f'Bearer {AUTH_TOKEN}'},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        
        if result.get('success'):
            llama_server = result['data'].get('llama_server', {})
            print(f"✅ LLaMA Server: {llama_server.get('status', 'unknown')}")
            print(f"   Model: {llama_server.get('model', 'unknown')}")
            print(f"   Healthy: {llama_server.get('healthy', False)}")
            return True
        else:
            print(f"❌ LLaMA Status Error: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ LLaMA Status Request Failed: {e}")
        return False


def test_supported_queries():
    """
    Test supported queries endpoint
    """
    print("\n📋 Testing Supported Queries...")
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/analysis/supported-queries/",
            headers={'Authorization': f'Bearer {AUTH_TOKEN}'},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        
        if result.get('success'):
            data = result['data']
            print(f"✅ Supported Query Types: {len(data.get('supported_query_types', {}))}")
            print(f"   LLaMA Enhanced: {data.get('llama_enhanced', False)}")
            print(f"   Features: {', '.join(data.get('features', []))}")
            return True
        else:
            print(f"❌ Supported Queries Error: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Supported Queries Request Failed: {e}")
        return False


def test_query_understanding(query: str):
    """
    Test query understanding endpoint
    """
    try:
        response = requests.post(
            f"{BASE_URL}/api/analysis/test-query/",
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {AUTH_TOKEN}'
            },
            json={'query': query},
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        
        if result.get('success'):
            analysis = result['data'].get('analysis', {})
            if analysis.get('success'):
                analysis_data = analysis.get('analysis', {})
                return {
                    'query_type': analysis_data.get('query_type', 'unknown'),
                    'confidence': analysis_data.get('confidence', 0.0),
                    'method': analysis.get('method', 'unknown')
                }
        
        return None
        
    except Exception as e:
        print(f"❌ Query Understanding Failed for '{query}': {e}")
        return None


def run_comprehensive_test():
    """
    Run comprehensive test of all query types
    """
    print("🚀 Starting LLaMA-Powered Unified Financial API Test")
    print("=" * 60)
    
    # Test LLaMA status
    llama_healthy = test_llama_status()
    
    # Test supported queries
    queries_available = test_supported_queries()
    
    if not llama_healthy:
        print("\n⚠️  Warning: LLaMA server may not be running. Some features may use fallback methods.")
    
    print(f"\n🧪 Testing {len(TEST_QUERIES)} Query Types...")
    print("=" * 60)
    
    results = {
        'total': len(TEST_QUERIES),
        'successful': 0,
        'failed': 0,
        'by_type': {}
    }
    
    for i, test_case in enumerate(TEST_QUERIES, 1):
        query = test_case['query']
        expected_type = test_case['expected_type']
        description = test_case['description']
        
        print(f"\n{i:2d}. {description}")
        print(f"    Query: '{query}'")
        print(f"    Expected Type: {expected_type}")
        
        # Test query understanding first
        understanding = test_query_understanding(query)
        if understanding:
            print(f"    Understanding: {understanding['query_type']} (confidence: {understanding['confidence']:.2f}, method: {understanding['method']})")
        
        # Test full API response
        response = make_api_request(query)
        
        if response.get('success'):
            data = response.get('data', {})
            actual_type = data.get('question_type', 'unknown')
            confidence = data.get('confidence', 'unknown')
            
            print(f"    ✅ Response: {actual_type} (confidence: {confidence})")
            
            # Check if type matches expectation
            if actual_type == expected_type:
                print(f"    ✅ Type Match: Expected {expected_type}, got {actual_type}")
            else:
                print(f"    ⚠️  Type Mismatch: Expected {expected_type}, got {actual_type}")
            
            # Track results
            results['successful'] += 1
            if actual_type not in results['by_type']:
                results['by_type'][actual_type] = 0
            results['by_type'][actual_type] += 1
            
            # Show answer preview
            answer = data.get('answer', '')
            if answer:
                preview = answer[:100] + "..." if len(answer) > 100 else answer
                print(f"    Answer Preview: {preview}")
            
        else:
            print(f"    ❌ Failed: {response.get('error', 'Unknown error')}")
            results['failed'] += 1
        
        # Small delay between requests
        time.sleep(1)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total Queries: {results['total']}")
    print(f"Successful: {results['successful']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {(results['successful']/results['total']*100):.1f}%")
    
    if results['by_type']:
        print(f"\nResponse Types:")
        for query_type, count in results['by_type'].items():
            print(f"  {query_type}: {count}")
    
    print(f"\n🎯 LLaMA-Powered Unified API Test Complete!")
    
    if results['successful'] == results['total']:
        print("🎉 All tests passed! The unified endpoint is working perfectly.")
    elif results['successful'] > results['total'] * 0.8:
        print("✅ Most tests passed! The unified endpoint is working well.")
    else:
        print("⚠️  Some tests failed. Check the server configuration and LLaMA setup.")


def test_specific_examples():
    """
    Test specific examples mentioned in the requirements
    """
    print("\n🎯 Testing Specific Examples from Requirements")
    print("=" * 50)
    
    specific_queries = [
        "What are your capabilities",
        "Give me 3 volatile crypto coins"
    ]
    
    for query in specific_queries:
        print(f"\nTesting: '{query}'")
        response = make_api_request(query)
        
        if response.get('success'):
            data = response.get('data', {})
            print(f"✅ Success: {data.get('question_type', 'unknown')} - {data.get('confidence', 'unknown')}")
            
            # Show answer
            answer = data.get('answer', '')
            if answer:
                lines = answer.split('\n')[:5]  # Show first 5 lines
                for line in lines:
                    print(f"   {line}")
                if len(answer.split('\n')) > 5:
                    print("   ...")
        else:
            print(f"❌ Failed: {response.get('error', 'Unknown error')}")


if __name__ == "__main__":
    print("🤖 LLaMA-Powered Unified Financial API Test Suite")
    print("This script tests the single endpoint that can handle any financial query")
    print("Make sure your Django server is running and LLaMA.cpp server is configured")
    print()
    
    # Check if we can connect to the server
    try:
        response = requests.get(f"{BASE_URL}/api/analysis/llama-status/", timeout=5)
        print("✅ Server connection successful")
    except Exception as e:
        print(f"❌ Cannot connect to server at {BASE_URL}")
        print(f"   Error: {e}")
        print("   Please make sure your Django server is running")
        exit(1)
    
    # Run tests
    run_comprehensive_test()
    test_specific_examples()
    
    print(f"\n🏁 Test completed! Check the results above.")
    print(f"   For more information, see: LLAMA_UNIFIED_API_README.md")

