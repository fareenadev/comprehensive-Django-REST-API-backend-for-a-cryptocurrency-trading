#!/usr/bin/env python3
"""
Test script for LLaMA-powered capability descriptions
Demonstrates the enhanced greeting responses with AI reasoning
"""

import asyncio
import json
from analysis.llama_capability_service import get_llama_capability_service
from analysis.unified_financial_api import get_unified_financial_api


async def test_llama_capabilities():
    """Test LLaMA-powered capability descriptions"""
    
    print("🧠 Testing LLaMA-Powered Capability Descriptions")
    print("=" * 60)
    
    # Get services
    capability_service = get_llama_capability_service()
    unified_api = get_unified_financial_api()
    
    # Test greeting questions that should trigger LLaMA responses
    greeting_questions = [
        "Hello, what can you do?",
        "What are your capabilities?",
        "Who are you and what do you do?",
        "What is this system capable of?",
        "Tell me about your features",
        "How can you help me with crypto investments?"
    ]
    
    print("\n📝 Testing Greeting Questions with LLaMA Enhancement")
    print("-" * 50)
    
    for i, question in enumerate(greeting_questions, 1):
        print(f"\n🔍 Test {i}: {question}")
        print("-" * 30)
        
        try:
            # Process the question through unified API
            result = await unified_api.process_question(
                question=question,
                user_context={"risk_tolerance": "medium"},
                response_format="structured"
            )
            
            if result.get('success', True):
                print(f"✅ Success!")
                print(f"📊 Question Type: {result.get('question_type', 'unknown')}")
                print(f"🎯 Confidence: {result.get('confidence', 'unknown')}")
                
                # Check for LLaMA enhancement
                data = result.get('data', {})
                if 'llama_enhanced' in data:
                    print(f"🧠 LLaMA Enhanced: {data['llama_enhanced']}")
                    
                    if 'llama_status' in data:
                        llama_status = data['llama_status']
                        print(f"🤖 LLaMA Status: {llama_status.get('status', 'unknown')}")
                        if llama_status.get('healthy'):
                            print(f"✅ LLaMA Model: {llama_status.get('model', 'unknown')}")
                            print(f"🌐 Server URL: {llama_status.get('server_url', 'unknown')}")
                        else:
                            print(f"❌ LLaMA Error: {llama_status.get('error', 'Unknown error')}")
                
                # Show answer preview
                answer = result.get('answer', 'No answer')
                print(f"💬 Answer Preview: {answer[:200]}...")
                
                # Show recommendations
                recommendations = result.get('recommendations', [])
                if recommendations:
                    print(f"💡 Recommendations: {len(recommendations)} items")
                    for rec in recommendations[:3]:  # Show first 3
                        print(f"  • {rec}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                print(f"💡 Suggestion: {result.get('suggestion', 'No suggestion')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()
    
    # Test system capabilities endpoint
    print("\n🔬 Testing System Capabilities Endpoint")
    print("-" * 50)
    
    try:
        capabilities = await capability_service.get_system_capabilities()
        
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
    
    # Test direct capability description generation
    print("\n🎯 Testing Direct Capability Description Generation")
    print("-" * 50)
    
    try:
        capability_result = await capability_service.generate_capability_description('greeting')
        
        if capability_result.get('success', False):
            print(f"✅ Capability Description Generated")
            print(f"🧠 LLaMA Enhanced: {capability_result.get('llama_enhanced', False)}")
            
            if 'llama_status' in capability_result:
                llama_status = capability_result['llama_status']
                print(f"🤖 LLaMA Status: {llama_status.get('status', 'unknown')}")
                if llama_status.get('healthy'):
                    print(f"✅ LLaMA Model: {llama_status.get('model', 'unknown')}")
                else:
                    print(f"❌ LLaMA Error: {llama_status.get('error', 'Unknown error')}")
            
            # Show description preview
            description = capability_result.get('description', 'No description')
            print(f"📝 Description Preview: {description[:300]}...")
            
            # Show reasoning
            reasoning = capability_result.get('reasoning', {})
            if reasoning:
                print(f"🧠 AI Reasoning: {reasoning.get('reasoning', 'No reasoning')[:200]}...")
                print(f"🔑 Key Factors: {', '.join(reasoning.get('factors', [])[:3])}")
        else:
            print(f"❌ Error: {capability_result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


async def test_llama_vs_fallback():
    """Test LLaMA vs fallback responses"""
    
    print("\n🔄 Testing LLaMA vs Fallback Responses")
    print("=" * 60)
    
    capability_service = get_llama_capability_service()
    
    # Test with LLaMA (if available)
    print("\n🧠 Testing with LLaMA Enhancement")
    print("-" * 30)
    
    try:
        llama_result = await capability_service.generate_capability_description('greeting')
        
        if llama_result.get('success', False):
            print(f"✅ LLaMA Response Generated")
            print(f"🧠 Enhanced: {llama_result.get('llama_enhanced', False)}")
            
            if llama_result.get('llama_enhanced', False):
                print("🎉 LLaMA.cpp is working! Enhanced responses available.")
                description = llama_result.get('description', '')
                print(f"📝 Response Length: {len(description)} characters")
                print(f"🔍 Contains AI reasoning: {'🧠 AI REASONING' in description}")
                print(f"🔍 Contains LLaMA status: {'LLaMA.cpp' in description}")
            else:
                print("⚠️ LLaMA.cpp not available, using fallback")
        else:
            print(f"❌ LLaMA Error: {llama_result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ LLaMA Exception: {str(e)}")
    
    # Test fallback directly
    print("\n🔄 Testing Fallback Response")
    print("-" * 30)
    
    try:
        fallback_result = capability_service._generate_fallback_description('greeting')
        
        if fallback_result.get('success', False):
            print(f"✅ Fallback Response Generated")
            print(f"🧠 Enhanced: {fallback_result.get('llama_enhanced', False)}")
            
            description = fallback_result.get('description', '')
            print(f"📝 Response Length: {len(description)} characters")
            print(f"🔍 Contains fallback note: {'LLaMA.cpp reasoning engine is currently offline' in description}")
        else:
            print(f"❌ Fallback Error: {fallback_result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Fallback Exception: {str(e)}")


async def main():
    """Main test function"""
    
    print("🧪 LLaMA-Powered Capability Description Test Suite")
    print("=" * 70)
    
    # Run all tests
    await test_llama_capabilities()
    await test_llama_vs_fallback()
    
    print("\n🎉 All LLaMA capability tests completed!")
    print("=" * 70)
    
    print("\n📋 Summary:")
    print("• LLaMA.cpp integration provides enhanced capability descriptions")
    print("• Fallback responses ensure system works even without LLaMA")
    print("• Greeting questions now include comprehensive system overview")
    print("• AI reasoning adds context and depth to responses")
    print("• System capabilities endpoint shows LLaMA status")


if __name__ == "__main__":
    # Run the test suite
    asyncio.run(main())
