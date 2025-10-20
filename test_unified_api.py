#!/usr/bin/env python3
"""
Test script for the Unified Financial API
Demonstrates how to use the API endpoints
"""

import asyncio
import json
from analysis.unified_financial_api import get_unified_financial_api


async def test_unified_api():
    """Test the unified financial API with various question types"""
    
    # Get API instance
    api = get_unified_financial_api()
    
    # Test questions
    test_questions = [
        "Hello, what can you do?",
        "What are your capabilities?",
        "Who are you and what do you do?",
        "Will BTC be 10x in 1 year?",
        "How much will ETH be worth in 6 months?",
        "When will ADA reach 5x?",
        "What is the current price of SOL?",
        "What crypto should I buy for 10x returns?",
        "Is BTC a good investment?",
        "Should I invest in ETH?"
    ]
    
    print("🚀 Testing Unified Financial API")
    print("=" * 50)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Test {i}: {question}")
        print("-" * 30)
        
        try:
            # Process the question
            result = await api.process_question(
                question=question,
                user_context={"risk_tolerance": "medium", "portfolio_size": 5000},
                response_format="structured"
            )
            
            if result.get('success', True):
                print(f"✅ Success!")
                print(f"📊 Question Type: {result.get('question_type', 'unknown')}")
                print(f"🎯 Confidence: {result.get('confidence', 'unknown')}")
                print(f"💬 Answer: {result.get('answer', 'No answer')[:200]}...")
                
                if result.get('recommendations'):
                    print(f"💡 Recommendations: {len(result['recommendations'])} items")
                
                if result.get('data'):
                    data = result['data']
                    if 'symbol' in data:
                        print(f"🪙 Symbol: {data['symbol']}")
                    if 'probability' in data:
                        print(f"📈 Probability: {data['probability']:.1%}")
                    if 'current_price' in data:
                        print(f"💰 Current Price: ${data['current_price']:,.2f}")
                    if 'llama_enhanced' in data:
                        print(f"🧠 LLaMA Enhanced: {data['llama_enhanced']}")
                    if 'llama_status' in data:
                        llama_status = data['llama_status']
                        print(f"🤖 LLaMA Status: {llama_status.get('status', 'unknown')}")
                        if llama_status.get('healthy'):
                            print(f"✅ LLaMA Model: {llama_status.get('model', 'unknown')}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                print(f"💡 Suggestion: {result.get('suggestion', 'No suggestion')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()
    
    # Test supported questions
    print("\n📋 Testing Supported Questions")
    print("=" * 50)
    
    try:
        supported = await api.get_supported_questions()
        print(f"✅ Found {len(supported['supported_question_types'])} question types")
        
        for qtype in supported['supported_question_types']:
            print(f"  • {qtype['type']}: {qtype['description']}")
            print(f"    Examples: {', '.join(qtype['examples'][:2])}")
        
        print(f"\n🪙 Supported Cryptocurrencies: {len(supported['supported_cryptocurrencies'])}")
        print(f"📝 Response Formats: {', '.join(supported['response_formats'])}")
        
    except Exception as e:
        print(f"❌ Error getting supported questions: {e}")
    
    # Test question validation
    print("\n🔍 Testing Question Validation")
    print("=" * 50)
    
    validation_tests = [
        "Will BTC be 10x in 1 year?",
        "Hello",
        "Invalid question",
        "How much will ETH be worth in 6 months?"
    ]
    
    for question in validation_tests:
        try:
            validation = await api.validate_question(question)
            status = "✅ Valid" if validation.get('valid') else "❌ Invalid"
            print(f"{status}: {question}")
            if not validation.get('valid'):
                print(f"  Reason: {validation.get('reason')}")
                print(f"  Suggestion: {validation.get('suggestion')}")
        except Exception as e:
            print(f"❌ Validation error for '{question}': {e}")


async def test_batch_processing():
    """Test batch question processing"""
    
    print("\n🔄 Testing Batch Processing")
    print("=" * 50)
    
    api = get_unified_financial_api()
    
    batch_questions = [
        "Will BTC be 2x in 6 months?",
        "How much will ETH be worth in 1 year?",
        "Is ADA a good investment?",
        "What is the price of SOL?"
    ]
    
    try:
        # Process questions in parallel
        tasks = []
        for question in batch_questions:
            task = api.process_question(
                question=question,
                user_context={"risk_tolerance": "high"},
                response_format="compact"
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        print(f"✅ Processed {len(batch_questions)} questions in batch")
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"❌ Question {i+1}: {str(result)}")
            else:
                success = result.get('success', True)
                status = "✅" if success else "❌"
                print(f"{status} Question {i+1}: {batch_questions[i]}")
                if success:
                    print(f"  Type: {result.get('question_type', 'unknown')}")
                    print(f"  Answer: {result.get('answer', 'No answer')[:100]}...")
        
    except Exception as e:
        print(f"❌ Batch processing error: {e}")


async def test_different_formats():
    """Test different response formats"""
    
    print("\n📄 Testing Response Formats")
    print("=" * 50)
    
    api = get_unified_financial_api()
    question = "Will BTC be 5x in 1 year?"
    
    formats = ['structured', 'compact', 'json']
    
    for fmt in formats:
        try:
            result = await api.process_question(
                question=question,
                response_format=fmt
            )
            
            if result.get('success', True):
                print(f"✅ {fmt.upper()} Format:")
                answer = result.get('answer', 'No answer')
                if fmt == 'json':
                    try:
                        json_data = json.loads(answer) if isinstance(answer, str) else answer
                        print(f"  Keys: {list(json_data.keys()) if isinstance(json_data, dict) else 'Not a dict'}")
                    except:
                        print(f"  Response: {str(answer)[:100]}...")
                else:
                    print(f"  Response: {answer[:100]}...")
            else:
                print(f"❌ {fmt.upper()} Format: {result.get('error')}")
                
        except Exception as e:
            print(f"❌ {fmt.upper()} Format Error: {e}")
        
        print()


async def test_system_capabilities():
    """Test system capabilities endpoint"""
    
    print("\n🔬 Testing System Capabilities")
    print("=" * 50)
    
    api = get_unified_financial_api()
    
    try:
        capabilities = await api.llama_capability_service.get_system_capabilities()
        
        if capabilities.get('success', False):
            data = capabilities['data']
            print(f"✅ System Capabilities Retrieved")
            print(f"📊 System: {data['system_info']['name']} v{data['system_info']['version']}")
            print(f"🧠 LLaMA Enhanced: {data['system_info']['llama_enhanced']}")
            print(f"🪙 Supported Cryptos: {len(data['supported_cryptocurrencies'])}")
            print(f"🔧 Backend Components: {len(data['backend_components'])}")
            print(f"📡 Data Sources: {len(data['data_sources'])}")
            print(f"🎯 Analysis Types: {len(data['analysis_types'])}")
            
            if 'llama_status' in data:
                llama_status = data['llama_status']
                print(f"🤖 LLaMA Status: {llama_status.get('status', 'unknown')}")
                if llama_status.get('healthy'):
                    print(f"✅ LLaMA Model: {llama_status.get('model', 'unknown')}")
                    print(f"🌐 Server URL: {llama_status.get('server_url', 'unknown')}")
                else:
                    print(f"❌ LLaMA Error: {llama_status.get('error', 'Unknown error')}")
        else:
            print(f"❌ Error: {capabilities.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


async def main():
    """Main test function"""
    
    print("🧪 Unified Financial API Test Suite")
    print("=" * 60)
    
    # Run all tests
    await test_unified_api()
    await test_batch_processing()
    await test_different_formats()
    await test_system_capabilities()
    
    print("\n🎉 All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    # Run the test suite
    asyncio.run(main())
