#!/usr/bin/env python3
"""
Test the full orchestration pipeline.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.orchestrator import orchestrator, OrchestrationRequest
from app.core.model_selector import RoutingStrategy


async def test_basic_orchestration():
    """Test basic orchestration with different query types."""
    print("\n" + "="*60)
    print("🧪 TEST 1: Basic Orchestration")
    print("="*60)
    
    queries = [
        ("Hello! How are you?", "Simple chat"),
        ("Write a Python function to calculate fibonacci numbers", "Code generation"),
        ("Explain why the sky is blue in simple terms", "Reasoning/explanation"),
    ]
    
    for query, description in queries:
        print(f"\n📝 {description}")
        print(f"Query: {query}")
        
        request = OrchestrationRequest(query=query)
        response = await orchestrator.process(request)
        
        print(f"\n✅ Response:")
        print(f"   Model: {response.model_used}")
        print(f"   Task Type: {response.task_type}")
        print(f"   Latency: {response.latency_ms:.2f}ms")
        print(f"   Tokens: {response.tokens_used}")
        print(f"   Cost: ${response.cost_estimate:.6f}")
        print(f"   Response: {response.response[:200]}...")


async def test_routing_strategies():
    """Test different routing strategies."""
    print("\n" + "="*60)
    print("🧪 TEST 2: Routing Strategies")
    print("="*60)
    
    query = "What is machine learning?"
    strategies = [
        RoutingStrategy.COST_OPTIMIZED,
        RoutingStrategy.SPEED_OPTIMIZED,
        RoutingStrategy.BALANCED,
    ]
    
    for strategy in strategies:
        orchestrator.set_routing_strategy(strategy)
        
        print(f"\n🎯 Strategy: {strategy.value}")
        request = OrchestrationRequest(query=query, max_tokens=50)
        response = await orchestrator.process(request)
        
        print(f"   Selected Model: {response.model_used}")
        print(f"   Latency: {response.latency_ms:.2f}ms")
        print(f"   Cost: ${response.cost_estimate:.6f}")


async def test_forced_model():
    """Test forcing a specific model."""
    print("\n" + "="*60)
    print("🧪 TEST 3: Forced Model Selection")
    print("="*60)
    
    query = "What is 2+2?"
    models_to_try = ["gpt-4o-mini", "groq-llama-70b"]
    
    for model_name in models_to_try:
        print(f"\n🔒 Forcing model: {model_name}")
        
        try:
            request = OrchestrationRequest(
                query=query,
                force_model=model_name,
                max_tokens=20
            )
            response = await orchestrator.process(request)
            
            print(f"   ✅ Model: {response.model_used}")
            print(f"   Response: {response.response}")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")


async def test_multi_model():
    """Test multi-model comparison."""
    print("\n" + "="*60)
    print("🧪 TEST 4: Multi-Model Comparison")
    print("="*60)
    
    query = "Explain what an API is in one sentence."
    
    print(f"\nQuery: {query}")
    print("Getting responses from multiple models...\n")
    
    request = OrchestrationRequest(query=query, max_tokens=50)
    responses = await orchestrator.process_multi_model(request, num_models=3)
    
    for i, response in enumerate(responses, 1):
        print(f"{'='*60}")
        print(f"Model {i}: {response.model_used}")
        print(f"Latency: {response.latency_ms:.2f}ms | Cost: ${response.cost_estimate:.6f}")
        print(f"\nResponse:\n{response.response}\n")


async def test_task_classification():
    """Test that task classification works correctly."""
    print("\n" + "="*60)
    print("🧪 TEST 5: Task Classification Accuracy")
    print("="*60)
    
    test_cases = [
        ("Write a function to reverse a string", "CODE"),
        ("Summarize this article for me", "SUMMARIZATION"),
        ("Why does gravity exist?", "REASONING"),
        ("Hi there!", "CHAT"),
    ]
    
    for query, expected_task in test_cases:
        print(f"\nQuery: {query}")
        print(f"Expected: {expected_task}")
        
        request = OrchestrationRequest(query=query, max_tokens=10)
        response = await orchestrator.process(request)
        
        match = "✅" if expected_task in response.task_type.upper() else "❌"
        print(f"Classified as: {response.task_type} {match}")
        print(f"Routed to: {response.model_used}")


async def main():
    print("\n" + "🧠 "*20)
    print("SYNAPSE - Orchestrator Test Suite")
    print("🧠 "*20)
    
    try:
        await test_basic_orchestration()
        await test_routing_strategies()
        await test_forced_model()
        await test_multi_model()
        await test_task_classification()
        
        print("\n" + "="*60)
        print("✅ All orchestrator tests completed!")
        print("="*60)
        print("\n💡 Next steps:")
        print("   1. Build FastAPI endpoints to expose orchestrator")
        print("   2. Add RAG integration")
        print("   3. Build the frontend UI\n")
        
    except Exception as e:
        print(f"\n❌ Test suite failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())