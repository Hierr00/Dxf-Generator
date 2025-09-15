"""
Script de prueba para la API de DXF Generator
"""

import os
import json
import time
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# Verificar que la API key esté configurada
if not os.getenv('OPENAI_API_KEY'):
    print("⚠️ ADVERTENCIA: OPENAI_API_KEY no está configurada en las variables de entorno")
    print("📝 Configura tu API key en el archivo .env")
    print("💡 Copia .env.example a .env y completa los valores")

from src.main import app

def test_api():
    """Probar todos los endpoints de la API"""
    try:
        from fastapi.testclient import TestClient
        client = TestClient(app)
    except Exception as e:
        print(f"Error creating TestClient: {e}")
        print("Testing individual components instead...")
        test_components()
        return

    print("🚀 Iniciando pruebas de API...")

    # Test 1: Root endpoint
    print("\n1. Testing root endpoint...")
    response = client.get("/")
    print(f"   Status: {response.status_code}")
    print(f"   Message: {response.json()['message']}")

    # Test 2: Health check
    print("\n2. Testing health endpoint...")
    response = client.get("/health")
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   System status: {data['status']}")
    print(f"   OpenAI available: {data['openai_available']}")

    # Test 3: Capabilities
    print("\n3. Testing capabilities endpoint...")
    response = client.get("/api/v1/capabilities")
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Supported objects: {len(data['supported_objects'])} categories")
    print(f"   Supported materials: {len(data['supported_materials'])} types")

    # Test 4: Examples
    print("\n4. Testing examples endpoint...")
    response = client.get("/api/v1/examples")
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Available examples: {len(data['examples'])}")

    # Test 5: DXF Generation with AI
    print("\n5. Testing DXF generation with AI enhancement...")
    request_data = {
        "prompt": "Diseña una caja elegante para guardar joyas con compartimentos internos de 200x150x80mm",
        "dimensions": {
            "width": 200,
            "height": 150,
            "depth": 80
        },
        "material": "wood",
        "use_ai_enhancement": True
    }

    response = client.post("/api/v1/generate", json=request_data)
    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ SUCCESS: {data['message']}")
        print(f"   Filename: {data['filename']}")
        print(f"   Description: {data['metadata']['description'][:100]}...")

        # Test download
        file_id = data['download_url'].split('/')[-1]
        download_response = client.get(f"/api/v1/download/{file_id}")
        print(f"   Download status: {download_response.status_code}")
        if download_response.status_code == 200:
            print(f"   ✅ File downloaded: {len(download_response.content)} bytes")
        else:
            print(f"   ❌ Download failed")
    else:
        print(f"   ❌ FAILED: {response.json()}")

    # Test 6: DXF Generation without AI
    print("\n6. Testing DXF generation without AI enhancement...")
    request_data = {
        "prompt": "rectangulo de 100x50mm",
        "use_ai_enhancement": False
    }

    response = client.post("/api/v1/generate", json=request_data)
    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ SUCCESS: {data['message']}")
        print(f"   Filename: {data['filename']}")
    else:
        print(f"   ❌ FAILED: {response.json()}")

    # Test 7: Multiple object types
    print("\n7. Testing multiple object types...")
    test_prompts = [
        "circulo de 80mm",
        "engranaje de 15 dientes",
        "mandala decorativo de 120mm",
        "soporte para tablet"
    ]

    for i, prompt in enumerate(test_prompts):
        print(f"   7.{i+1} Testing: {prompt}")
        request_data = {
            "prompt": prompt,
            "use_ai_enhancement": True
        }
        response = client.post("/api/v1/generate", json=request_data)

        if response.status_code == 200:
            print(f"      ✅ SUCCESS")
        else:
            print(f"      ❌ FAILED: {response.status_code}")

    print("\n🎉 Pruebas de API completadas!")

def test_components():
    """Probar componentes individuales si TestClient no funciona"""
    print("\n🧪 Probando componentes individuales...")

    # Test OpenAI Service
    print("\n1. Testing OpenAI Service...")
    from src.openai_service import OpenAIService
    service = OpenAIService()
    print(f"   OpenAI available: {service.is_available()}")

    # Test DXF Generation
    print("\n2. Testing DXF Generation...")
    from src.dxf_generator import generate_dxf_from_prompt

    test_prompts = [
        "Caja elegante para joyas con compartimentos de 150x100x60mm",
        "Soporte moderno para tablet con ángulo ajustable",
        "Mandala decorativo de 180mm para arte de pared"
    ]

    for i, prompt in enumerate(test_prompts):
        print(f"   2.{i+1} Testing: {prompt[:50]}...")
        result = generate_dxf_from_prompt(prompt)
        if result['success']:
            print(f"      ✅ SUCCESS: {len(result['dxf_content'])} bytes")
        else:
            print(f"      ❌ FAILED: {result['error']}")

    # Test Models
    print("\n3. Testing API Models...")
    from src.models import GenerationRequest, DimensionsModel

    try:
        request = GenerationRequest(
            prompt="Test prompt",
            dimensions=DimensionsModel(width=100, height=100, depth=50),
            material="wood"
        )
        print("   ✅ Models working correctly")
    except Exception as e:
        print(f"   ❌ Models error: {e}")

    print("\n✅ Component testing completed!")

if __name__ == "__main__":
    test_api()