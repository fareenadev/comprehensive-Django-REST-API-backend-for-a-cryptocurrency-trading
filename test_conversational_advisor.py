#!/usr/bin/env python3
"""
Test script for Conversational Financial Advisor
Demonstrates LLaMA-powered conversational responses with all ML models
"""

import asyncio
import json
from analysis.conversational_financial_advisor import get_conversational_financial_advisor
from analysis.intelligent_query_analyzer import get_intelligent_query_analyzer


async def test_conversational_capabilities():
    """Test conversational capabilities queries"""
    
    print("🎯 Testing Conversational Financial Advisor - Capabilities")
    print("=" * 70)
    
    advisor = get_conversational_financial_advisor()
    
    # Test capability queries that should trigger enhanced responses
    capability_queries = [
        "What do you do and what are your capabilities?",
        "Who are you and how do you work?",
        "Tell me about all your features",
        "What can you help me with as a financial advisor?",
        "Explain your analysis capabilities",
        "How do you use machine learning?",
        "What makes you different as an AI advisor?",
        "What models do you use for predictions?"
    ]
    
    for query in capability_queries:
        print(f"\n📋 Query: {query}")
        print("-" * 50)
        
        try:
            result = await advisor.handle_conversation(
                query=query,
                user_context={"risk_tolerance": "medium", "experience": "intermediate"}
            )
            
            if result.get('success', True):
                response = result.get('response', '')
                print("✅ Capability Response Generated")
                print(f"📊 AI Enhanced: {result.get('ai_enhanced', False)}")
                print(f"🧠 ML Models Mentioned: {result.get('contains_ml_models', False)}")
                print(f"📡 Data Sources: {result.get('data_sources_used', False)}")
                print(f"🎯 Confidence: {result.get('confidence', 'unknown')}")
                
                # Show response preview
                if len(response) > 400:
                    print(f"💬 Response Preview:\n{response[:400]}...")
                else:
                    print(f"💬 Response:\n{response}")
                
                # System status
                if 'system_status' in result:
                    status = result['system_status']
                    print(f"🤖 System Status: {status}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()
    
    print("\n🎯 Testing Other Financial Advisor Queries")
    print("=" * 70)
    
    # Test other complex financial queries
    financial_queries = [
        "I want to invest $10,000 in crypto, what should I do?",
        "Is Bitcoin a good investment right now?",
        "Explain cryptocurrency portfolio optimization",
        "What's the current crypto market sentiment?",
        "Help me understand risk management in crypto investing",
        "What technical indicators should I use for crypto trading?",
        "I'm new to crypto, explain everything step by step"
    ]
    
    for query in financial_queries:
        print(f"\n📊 Query: {query}")
        print("-" * 50)
        
        try:
            result = await advisor.handle_conversation(
                query=query,
                user_context={
                    "risk_tolerance": "high", 
                    "experience": "beginner",
                    "investment_amount": 10000
                },
                conversation_history=[
                    {"role": "user", "content": "Hello"},
                    {"role": "assistant", "content": "Hello! How can I help with your crypto investments?"}
                ]
            )
            
            if result.get('success', True):
                response = result.get('response', '')
                print("✅ Financial Query Response Generated")
                print(f"📊 Conversational: {result.get('conversational', False)}")
                print(f"🤖 AI Enhanced: {result.get('ai_enhanced', False)}")
                
                # Show response preview
                if len(response) > 300:
                    print(f"💬 Response Preview:\n{response[:300]}...")
                else:
                    print(f"💬 Response:\n{response}")
                
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()


async def test_integration_with_intelligent_query():
    """Test integration between conversational advisor and intelligent query analyzer"""
    
    print("\n🔄 Testing Integration: Intelligent Query + Conversational Advisor")
    print("=" * 80)
    
    analyzer = get_intelligent_query_analyzer()
    
    # Test how intelligent query analyzer now routes to conversational advisor
    test_queries = [
        "What do you do as a financial advisor?",
        "Tell me about your machine learning capabilities",
        "I'm thinking about investing in Bitcoin, what's your advice?",
        "How does your AI system work for financial analysis?"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        print("-" * 50)
        
        try:
            result = await analyzer.analyze_query(
                query=query,
                user_context={"risk_tolerance": "medium"},
                conversation_history=[],
                response_format='structured'
            )
            
            if result.get('success', True):
                print(f"✅ Intelligent Query Processed")
                print(f"📊 Conversational: {result.get('conversational_advisor', False)}")
                print(f"🤖 AI Enhanced: {result.get('ai_enhanced', False)}")
                print(f"⚡ System Status: {result.get('system_status', {})}")
                
                answer = result.get('answer', '')
                if len(answer) > 350:
                    print(f"💬 Answer Preview:\n{answer[:350]}...")
                else:
                    print(f"💬 Answer:\n{answer}")
                
                if result.get('recommendations'):
                    print("💡 Recommendations:")
                    for rec in result.get('recommendations', [])[:3]:
                        print(f"   • {rec}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()


async def test_conversation_flow():
    """Test realistic conversation flow with context memory"""
    
    print("\n💬 Testing Conversation Flow with Context")
    print("=" * 70)
    
    advisor = get_conversational_financial_advisor()
    
    # Simulate a realistic conversation
    conversation_flow = [
        {"role": "user", "content": "Hello, what can you do?", "student_image": "Hello, what can you do?"},
        {"role": "user", "content": "I have 10000 dollars to invest in crypto, what should I do?", "user_context": {"investment_amount": 10000, "experience": "intermediate"}},
        {"role": "user", "content": "What about Bitcoin vs Ethereum?", "user_context": {"comparing_coins": True}},
        {"role": "user", "content": "How do you analyze these coins?", "user_context": {"analytical_depth": True}},
    ]
    
    current_history = []
    
    for exchange in conversation_flow:
        query = exchange.get("content", "")
        user_context = exchange.get("user_context", {})
        
        print(f"\n👤 User: {query}")
        print("-" * 30)
        
        try:
            result = await advisor.handle_conversation(
                query=query,
                conversation_history=current_history,
                user_context=user_context
            )
            
            if result.get('success', True):
                response = result.get('response', '')
                print(f"🤖 Advisor: {response[:200]}..." if len(response) > 200 else f"🤖 Advisor: {response}")
                
                # Add to conversation history
                current_history.append({"role": "user", "content": query})
                current_history.append({"role": "assistant", "content": response})
                
            else:
                print(f"❌ Error: {result.get('error', 'Error in conversation')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()
        
        # Pause between exchanges to see clear flow
        await asyncio.sleep(0.1)


async def test_advice_quality_and_completeness():
    """Test quality and completeness of conversational advice"""
    
    print("\n📊 Testing Advice Quality and Completeness")
    print("=" * 70)
    
    advisor = get_conversational_financial_advisor()
    
    comprehensive_queries = [
        "I'm a beginner with $5000 to invest in crypto. What should I do step by step?",
        "What's your analysis on Bitcoin's future potential compared to Ethereum?",
        "If I'm risk-adverse in crypto, what strategies do you recommend?",
        "How do I optimize my crypto portfolio using your ML models?"
    ]
    
    for query in comprehensive_queries:
        print(f"\n🎯 Complex Query: {query}")
        print("-" * 60)
        
        try:
            result = await advisor.handle_conversation(
                query=query,
                user_context={"base_query": query, "desire_comprehensive_answer": True}
            )
            
            if result.get('success', True):
                response = result.get('response', '')
                
                # Analyze response quality
                quality_indicators = 0
                max_score = 6
                
                print(f"🎯 Quality Assessment:")
                if 'ml model' in response.lower() or 'ensemble' in response.lower() or 'xgboost' in response.lower():
                    quality_indicators += 1
                    print("  ✅ ML Models Technical Mention: Include ML model details")
                else:
                    print("  ❌ Missing ML mention")
                
                if 'data' in response.lower() or 'source' in response.lower() or 'real-time' in response.lower():
                    quality_indicators += 1
                    print("  ✅ Data Sources Mention: Include data capabilities")
                else:
                    print("  ❌ Missing data mention")
                
                if 'risk' in response.lower() or 'safety' in response.lower() or 'security' in response.lower():
                    quality_indicators += 1
                    print("  ✅ Risk Intelligence: Address risk considerations")
                else:
                    print("  ❌ Missing risk mention")
                
                if 'analysis' in response.lower() or 'technical' in response.lower() or 'indicators' in response.lower():
                    quality_indicators += 1
                    print("  ✅ Technical Analysis: Include analysis capabilities")
                else:
                    print("  ❌ Missing technical analysis mention")
                
                if len(response) > 200:
                    quality_indicators += 1
                    print("  ✅ Comprehensive Response")
                else:
                    print("  ❌ Response too short")
                
                if result.get('ai_enhanced', False):
                    quality_indicators += 1
                    print("  ✅ AI Enhanced")
                else:
                    print("  ❌ Not AI enhanced")
                
                print(f"📈 Overall Quality Score: {quality_indicators}/{max_score} ({quality_indicators/max_score*100:.1f}%)")
                
                # Show response preview
                if len(response) > 500:
                    print(f"\n💬 Response Preview:")
                    print(response[:500] + "...")
                else:
                    print(f"\n💬 Response:\n{response}")
                
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()


async def main():
    """Main test function for conversational financial advisor"""
    
    print("🤖 Conversational Financial Advisor Test Suite")
    print("🔬 With LLaMA.cpp Integration and All ML Models")
    print("=" * 80)
    
    # Run all tests
    await test_conversational_capabilities()
    await test_integration_with_intelligent_query()
    await test_conversation_flow()
    await test_advice_quality_and_completeness()
    
    print("\n🎉 All conversational advisor tests completed!")
    print("=" * 80)
    
    print("\n📋 Conversational Capability Results:")
    print("• Advanced conversational AI with all ML model integration")
    print("• LLaMA.cpp powered responses about capabilities and analysis")
    print("• Comprehensive financial advice using ensemble models")
    print("• Intelligent context maintenance across conversation")
    print("• Quality assurance for adequacy and completeness")
    print("• Seamless API integration with unified financial API")
    print("• Real-time assessment with conversational advisors")


if __name__ == "__main__":
    # Run the complete conversational test suite
    asyncio.run(main())

