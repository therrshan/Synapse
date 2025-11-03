#!/usr/bin/env python3
"""
Test script to verify all model adapters and registry work correctly.
Run this BEFORE starting vLLM servers to test API models first.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.registry import registry
from app.models.base import TaskCapability
from app.utils.logger import logger


async def test_registry():
    """Test that registry initialized correctly."""
    print("\n" + "="*60)
    print("🧪 TEST 1: Model Registry Initialization")
    print("="*60)
    
    all_models = registry.get_all_models()
    print(f"\n✅ Registry initialized with {len(all_models)} models:")
    for model in all_models:
        print(f"   - {model.name} ({model.config.model_type})")
        print(f"     Capabilities: {[c.value for c in model.capabilities]}")
        print(f"     Cost: ${model.config.cost_per_1k_tokens:.4f}/1K tokens")
        print(f"     Latency: ~{model.config.avg_latency_ms}ms\n")


async def test_capability_lookup():
    """Test finding models by capability."""
    print("\n" + "="*60)
    print("🧪 TEST 2: Capability-Based Model Lookup")
    print("="*60)
    
    tasks = [
        TaskCapability.CHAT,
        TaskCapability.CODE,
        TaskCapability.REASONING,
        TaskCapability.RAG
    ]
    
    for task in tasks:
        models = registry.get_models_by_capability(task)
        print(f"\n📋 Models supporting '{task.value}':")
        for model in models:
            print(f"   ✓ {model.name}")


async def test_smart_selectors():
    """Test smart model selection (cheapest, fastest)."""
    print("\n" + "="*60)
    print("🧪 TEST 3: Smart Model Selection")
    print("="*60)
    
    # Find cheapest model for code
    cheapest = registry.get_cheapest_model(TaskCapability.CODE)
    print(f"\n💰 Cheapest model for CODE: {cheapest.name if cheapest else 'None'}")
    if cheapest:
        print(f"   Cost: ${cheapest.config.cost_per_1k_tokens:.4f}/1K tokens")
    
    # Find fastest model for chat
    fastest = registry.get_fastest_model(TaskCapability.CHAT)
    print(f"\n⚡ Fastest model for CHAT: {fastest.name if fastest else 'None'}")
    if fastest:
        print(f"   Latency: ~{fastest.config.avg_latency_ms}ms")


async def test_health_checks():
    """Test health checks for API models only (skip vLLM for now)."""
    print("\n" + "="*60)
    print("🧪 TEST 4: API Model Health Checks")
    print("="*60)
    print("(Skipping vLLM models - start servers first)")
    
    api_models = [
        "gpt-4o-mini",
        "groq-llama-70b"
    ]
    
    for model_name in api_models:
        model = registry.get_model(model_name)
        if not model:
            print(f"\n⚠️  {model_name}: Not registered (check API key in .env)")
            continue
        
        print(f"\n🔍 Checking {model_name}...")
        try:
            is_healthy = await model.health_check()
            if is_healthy:
                print(f"   ✅ {model_name} is healthy!")
            else:
                print(f"   ❌ {model_name} health check failed")
        except Exception as e:
            print(f"   ❌ {model_name} error: {str(e)}")


async def test_openai_generation():
    """Test OpenAI model generation if available."""
    print("\n" + "="*60)
    print("🧪 TEST 5: OpenAI Generation Test")
    print("="*60)
    
    model = registry.get_model("gpt-4o-mini")
    if not model:
        print("\n⚠️  OpenAI model not available (check API key)")
        return
    
    print(f"\n📤 Sending test prompt to {model.name}...")
    try:
        response = await model.generate(
            prompt="Say 'Hello from Synapse!' and nothing else.",
            max_tokens=20
        )
        
        print(f"✅ Response received!")
        print(f"   Content: {response.content}")
        print(f"   Tokens: {response.total_tokens}")
        print(f"   Latency: {response.latency_ms:.2f}ms")
        print(f"   Cost: ${model.get_cost_estimate(response.total_tokens):.6f}")
        
    except Exception as e:
        print(f"❌ Generation failed: {str(e)}")


async def test_groq_generation():
    """Test Groq model generation if available."""
    print("\n" + "="*60)
    print("🧪 TEST 6: Groq Generation Test (Ultra-Fast)")
    print("="*60)
    
    model = registry.get_model("groq-llama-70b")
    if not model:
        print("\n⚠️  Groq model not available (check API key)")
        return
    
    print(f"\n📤 Sending test prompt to {model.name}...")
    try:
        response = await model.generate(
            prompt="Explain what an orchestrator is in one sentence.",
            max_tokens=50
        )
        
        print(f"✅ Response received!")
        print(f"   Content: {response.content}")
        print(f"   Tokens: {response.total_tokens}")
        print(f"   Latency: {response.latency_ms:.2f}ms ⚡")
        
    except Exception as e:
        print(f"❌ Generation failed: {str(e)}")


async def main():
    """Run all tests."""
    print("\n" + "🧠 "*20)
    print("SYNAPSE - Model Adapter Test Suite")
    print("🧠 "*20)
    
    try:
        await test_registry()
        await test_capability_lookup()
        await test_smart_selectors()
        await test_health_checks()
        await test_openai_generation()
        await test_groq_generation()
        
        print("\n" + "="*60)
        print("✅ All tests completed!")
        print("="*60)
        print("\n💡 Next steps:")
        print("   1. Start vLLM servers to test local models")
        print("   2. Run this script again to verify vLLM integration")
        print("   3. Continue building the orchestrator\n")
        
    except Exception as e:
        print(f"\n❌ Test suite failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())