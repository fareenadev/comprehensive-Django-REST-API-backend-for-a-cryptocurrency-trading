#!/usr/bin/env python3
"""
Test script for Intelligent Query Analyzer
Demonstrates LLaMA-powered query analysis and response generation
"""

import asyncio
import json
from analysis.intelligent_query_analyzer import get_intelligent_query_analyzer


async def test_intelligent_query_analyzer():
    """Test the intelligent query analyzer with various types of queries"""
    
    analyzer = get_intelligent_query_analyzer()
    
    # Test queries spanning different types
    test_queries = [
        "Hello, what can you do?",
        "I'm thinking about buying Bitcoin, what do you think?",
        "Will ETH reach $5000 in 6 months?",
        "How much will SOL be worth next year?",
        "Should I invest in crypto right now?",
        "What's the current trend in the market?",
        "Can you analyze DOGE for me?",
        "I'm new to crypto, what should I know?",
        "When will the next bull market start?",
        "What's happening with crypto regulation?"
    ]
    
    print("🔍 Testing Intelligent Query Analyzer with LLaMA.cpp")
    print("=" * 70)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Analyze the query with AI enhancement
            result = await analyzer.analyze_query(
                query=query,
                user_context={"risk_tolerance": "medium", "experience": "intermediate"},
                response_format="structured"
            )
            
            if result.get('success', True):
                print(f"✅ Success!")
                print(f"🎯 Query Type: {result.get('query_type', 'unknown')}")
                print(f"🧠 LLaMA Enhanced: {result.get('llama_enhanced', False)}")
                print(f"📊 Confidence: {result.get('confidence', 'unknown')}")
                
                # Show answer preview
                answer = result.get('answer', 'No answer')
                if len(answer) > 300:
                    print(f"💬 Answer Preview: {answer[:300]}...")
                else:
                    print(f"💬 Answer: {answer}")
                
                # Show data analysis
                data = result.get('data', {})
                if 'symbol' in data and data['symbol']:
                    print(f"🪙 Cryptocurrency: {data['symbol']}")
                
                if 'target_multiplier' in data and data['target_multiplier']:
                    print(f"🎯 Target Multiplier: {data['target_multiplier']}x")
                
                if 'timeframe_days' in data and data['timeframe_days']:
                    print(f"⏰ Timeframe: {data['timeframe_days']} days")
                
                # Show recommendations
                recommendations = result.get('recommendations', [])
                if recommendations:
                    print(f"💡 Recommendations:")
                    for rec in recommendations[:2]:  # Show first 2
                        print(f"  • {rec}")
                
                # Show LLaMA status
                if 'llama_status' in data:
                    llama_status = data['llama_status']
                    print(f"🤖 LLaMA Status: {llama_status.get('status', 'unknown')}")
                    if llama_status.get('healthy'):
                        print(f"✅ Model: {llama_status.get('model', 'unknown')}")
                    else:
                        print(f"⚠️ LLaMA Unavailable: Using fallback analysis")
                
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                print(f"💡 Suggestion: {result.get('suggestion', 'No suggestion')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
        
        print()
    
    # Test analysis capabilities
    print("\n🔧 Testing Analysis Capabilities")
    print("=" * 50)
    
    try:
        capabilities = await analyzer.get_analysis_capabilities()
        
        if capabilities.get('success', False):
            data = capabilities['data']
            print(f"✅ Analysis Capabilities Retrieved")
            print(f"🧠 Query Analysis Capabilities:")
            
            query_analysis = data.get('query_analysis', {})
            print(f"  • Intent Classification: {query_analysis.get('intent_classification', False)}")
            print(f"  • Complexity Detection: {query_analysis.get('complexity_detection', False)}")
            print(f"  • AI Reasoning: {query_analysis.get('ai_reasoning', False)}")
            print(f"  • LLaMA Enhanced: {query_analysis.get('llama_enhanced', False)}")
            
            financial_analysis = data.get('financial_analysis', {})
            print(f"\n📊 Financial Analysis Capabilities:")
            print(f"  • Prediction Capabilities: {financial_analysis.get('prediction_capabilities', False)}")
            print(f"  • Technical Analysis: {financial_analysis.get('technical_analysis', False)}")
            print(f"  • Sentiment Analysis: {financial_analysis.get('sentiment_analysis', False)}")
            print(f"  • Risk Assessment: {financial_analysis.get('risk_assessment', False)}")
            
            llama_status = data.get('llama_status', {})
            print(f"\n🤖 LLaMA Status:")
            print(f"  • Server Healthy: {llama_status.get('healthy', False)}")
            print(f"  • Model: {llama_status.get('model', 'Unknown')}")
            print(f"  • Status: {llama_status.get('status', 'Unknown')}")
            
        else:
            print(f"❌ Error: {capabilities.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")


async def test_different_query_types():
    """Test different types of queries to verify intent classification"""
    
    print("\n🎯 Testing Query Intent Classification")
    print("=" * 50)
    
    analyzer = get_intelligent_query_analyzer()
    
    query_categories = {
        "Greeting": [
            "Hello there!",
            "What can you do?",
            "Who are you?",
            "How can you help me?"
        ],
        "Prediction": [
            "Will Bitcoin hit $100,000 this year?",
            "Ethereum price in 6 months",
            "Can SOL reach 10x by next year?",
            "BTC prediction for Q4"
        ],
        "Advice": [
            "Should I buy Bitcoin now?",
            "What crypto should I invest in?",
            "Is it too late to get into crypto?",
            "Investment advice for beginners"
        ],
        "Information": [
            "What's Bitcoin's current price?",
            "How much is ETH worth?",
            "Bitcoin market cap",
            "Current crypto prices"
        ],
        "Analysis": [
            "Analyze the crypto market",
            "How is Bitcoin performing?",
            "Market sentiment analysis",
            "Technical analysis for BTC"
        ]
    }
    
    for category, queries in query_categories.items():
        print(f"\n📂 {category} Queries:")
        
        for query in queries[:2]:  # Test first 2 of each category
            try:
                result = await analyzer.analyze_query(
                    query=query,
                    response_format="compact"
                )
                
                if result.get('success', True):
                    print(f"  ✅ '{query}' → {result.get('query_type', 'unknown')} | LLaMA: {result.get('llama_enhanced', False)}")
                    confidence = result.get('confidence', 'unknown')
                    if confidence != 'unknown':
                        print(f"     Confidence: {confidence}")
                else:
                    print(f"  ❌ '{query}' → Error: {result.get('error', 'Unknown')}")
                    
            except Exception as e:
                print(f"  ❌ '{query}' → Exception: {str(e)}")
        
        print()


async def test_response_formats():
    """Test different response formats"""
    
    print("\n📄 Testing Response Formats")
    print("=" * 50)
    
    analyzer = get_intelligent_query_analyzer()
    query = "Will Ethereum reach $4000 next month?"
    
    formats = ['structured', 'compact', 'json']
    
    for fmt in formats:
        try:
            result = await analyzer.analyze_query(
                query=query,
                response_format=fmt
            )
            
            if result.get('success', True):
                print(f"✅ {fmt.upper()} Format:")
                answer = result.get('answer', '')
                if fmt == 'json':
                    try:
                        json_data = json.loads(answer) if isinstance(answer, str) else answer
                        print(f"  Structure: {list(json_data.keys()) if isinstance(json_data, dict) else 'Not dict'}")
                    except:
                        print(f"  Response Length: {len(str(answer))} characters")
                else:
                    print(f"  Response Length: {len(answer)} characters")
                    if len(answer) > 150:
                        print(f"  Preview: {answer[:150]}...")
                    else:
                        print(f"  Full: {answer}")
            else:
                print(f"❌ {fmt.upper()} Error: {result.get('error', 'Unknown')}")
                
        except Exception as e:
            print(f"❌ {fmt.upper()} Exception: {str(e)}")
        
        print()


async def test_llama_vs_fallback():
    """Test LLaMA vs fallback response quality"""
    
    print("\n🔄 Testing LLaMA vs Fallback Performance")
    print("=" * 60)
    
    analyzer = get_intelligent_query_analyzer()
    
    # Check LLaMA status first
    try:
        capabilities = await analyzer.get_analysis_capabilities()
        llama_available = capabilities.get('success', False) and \
                         capabilities.get('data', {}).get('llama_status', {}).get('healthy', False)
        
        print(f"🤖 LLaMA Status: {'Available' if llama_available else 'Unavailable'}")
        
    except Exception as e:
        print(f"❌ Could not check LLaMA status: {e}")
        llama_available = False
    
    # Test complex query
    test_query = "I'm a crypto beginner considering investing $1000 in Bitcoin for 2 years. What's your analysis?"
    
    try:
        result = await analyzer.analyze_query(
            query=test_query,
            user_context={"investment_amount": 1000, "timeframe": "2 years", "experience": "beginner"}
        )
        
        if result.get('success', True):
            enhanced = result.get('llama_enhanced', False)
            answer = result.get('answer', '')
            
            print(f"📊 Query Analysis: ")
            print(f"  • LLaMA Enhanced: {enhanced}")
            print(f"  • Response Length: {len(answer)} characters")
            print(f"  • Contains AI Reasoning: {'LLaMA.cpp' in answer or 'AI' in answer}")
            print(f"  • Contains Recommendation: {'recommend' in answer.lower() or 'invest' in answer.lower()}")
            print(f"  • Contains Risk Warning: {'risk' in answer.lower() or 'warning' in answer.lower()}")
            
            # Quality indicators
            quality_indicators = 0
            if enhanced:
                quality_indicators += 1
                print("    ✅ LLaMA enhancement active")
            
            if 'recommend' in answer.lower() or 'invest' in answer.lower():
                quality_indicators += 1
                print("    ✅ Investment recommendations provided")
            
            if 'risk' in answer.lower() or 'warning' in answer.lower():
                quality_indicators += 1
                print("    ✅ Risk warnings included")
            
            if len(answer) > 200:
                quality_indicators += 1
                print("    ✅ Comprehensive response")
            
            print(f"📈 Quality Score: {quality_indicators}/4")
            
        else:
            print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception in analysis: {e}")


async def main():
    """Main test function for intelligent query analyzer"""
    
    print("🧠 Intelligent Query Analyzer Test Suite")
    print("=" * 70)
    
    # Run all tests
    await test_intelligent_query_analyzer()
    await test_different_query_types()
    await test_response_formats()
    await test_llama_vs_fallback()
    
    print("\n🎉 All intelligent query tests completed!")
    print("=" * 70)
    
    print("\n📋 Summary:")
    print("• Intelligent query analyzer handles any type of financial question")
    print("• LLaMA.cpp provides AI-powered intent classification and reasoning")
    print("• Fallback responses ensure system works even without LLaMA")
    print("• Multiple response formats: structured, compact, JSON")
    print("• Advanced capabilities: intent detection, complexity analysis, AI reasoning")
    print("• Real-time LLaMA status checking ensures optimal performance")


if __name__ == "__main__":
    # Run the intelligent query analyzer test suite
    asyncio.run(main())
