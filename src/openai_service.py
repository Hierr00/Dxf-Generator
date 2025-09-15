"""
OpenAI Service for intelligent prompt interpretation
Servicio de OpenAI para interpretación inteligente de prompts
"""

import openai
import os
import json
import logging
from typing import Dict, Optional, Any
from dataclasses import dataclass

@dataclass
class PromptAnalysis:
    """Resultado del análisis de prompt por OpenAI"""
    object_type: str
    dimensions: Dict[str, float]
    material: Optional[str]
    features: list
    complexity: str
    description_enhanced: str

class OpenAIService:
    """Servicio para interactuar con OpenAI GPT-4"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = None
        self.logger = logging.getLogger(__name__)

        if self.api_key:
            try:
                self.client = openai.OpenAI(api_key=self.api_key)
                self.logger.info("OpenAI client initialized successfully")
            except Exception as e:
                self.logger.warning(f"Could not initialize OpenAI client: {e}")
                self.client = None
        else:
            self.logger.info("No OpenAI API key provided, running in fallback mode")

    def analyze_prompt(self, user_prompt: str) -> PromptAnalysis:
        """
        Analizar prompt del usuario usando GPT-4o para mejorar la interpretación
        """
        # Si no hay cliente OpenAI disponible, usar fallback
        if not self.client:
            return self._create_fallback_analysis(user_prompt)

        try:
            system_prompt = """
            Eres un experto en diseño para corte láser y fabricación digital.
            Tu tarea es analizar prompts de usuarios y extraer información estructurada para generar archivos DXF.

            Debes responder ÚNICAMENTE en formato JSON válido con esta estructura:
            {
                "object_type": "tipo de objeto (caja, organizador, soporte, marco, engranaje, mandala, etc.)",
                "dimensions": {
                    "width": número_en_mm,
                    "height": número_en_mm,
                    "depth": número_en_mm_opcional
                },
                "material": "wood|acrylic|mdf|cardboard|metal|paper|null",
                "features": ["lista", "de", "características", "especiales"],
                "complexity": "simple|medium|complex",
                "description_enhanced": "descripción mejorada y detallada del objeto a crear"
            }

            Reglas importantes:
            - Si no se especifican dimensiones, usar valores por defecto razonables (100x100mm típicamente)
            - Convertir todas las medidas a milímetros
            - Identificar el tipo de objeto más apropiado basado en el contexto
            - Sugerir un material apropiado para el tipo de objeto
            - Detectar características especiales como compartimentos, grabados, bisagras, etc.
            - Mejorar la descripción para ser más técnica y precisa

            Ejemplos de object_type válidos:
            - caja, organizador, soporte, marco, estuche, bandeja
            - engranaje, gear, polea, leva
            - mandala, patron, fractal, geometrico
            - rectangulo, circulo, cuadrado, triangulo
            """

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            # Parsear respuesta JSON
            content = response.choices[0].message.content.strip()

            # Limpiar la respuesta por si tiene texto extra
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]

            analysis_data = json.loads(content)

            return PromptAnalysis(
                object_type=analysis_data.get('object_type', 'rectangulo'),
                dimensions=analysis_data.get('dimensions', {'width': 100, 'height': 100}),
                material=analysis_data.get('material'),
                features=analysis_data.get('features', []),
                complexity=analysis_data.get('complexity', 'simple'),
                description_enhanced=analysis_data.get('description_enhanced', user_prompt)
            )

        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing OpenAI JSON response: {e}")
            return self._create_fallback_analysis(user_prompt)
        except Exception as e:
            self.logger.error(f"Error with OpenAI API: {e}")
            return self._create_fallback_analysis(user_prompt)

    def _create_fallback_analysis(self, user_prompt: str) -> PromptAnalysis:
        """Crear análisis de respaldo si OpenAI falla"""
        return PromptAnalysis(
            object_type='rectangulo',
            dimensions={'width': 100, 'height': 100},
            material='wood',
            features=[],
            complexity='simple',
            description_enhanced=user_prompt
        )

    def enhance_design_description(self, object_type: str, features: list) -> str:
        """
        Generar descripción técnica mejorada del diseño
        """
        try:
            prompt = f"""
            Genera una descripción técnica breve (máximo 2 líneas) para un objeto de corte láser:
            Tipo: {object_type}
            Características: {', '.join(features) if features else 'básico'}

            La descripción debe ser profesional y técnica, mencionando aspectos relevantes para fabricación.
            """

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "Eres un experto en diseño para fabricación digital. Responde de forma concisa y técnica."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            self.logger.error(f"Error generating enhanced description: {e}")
            return f"Diseño de {object_type} para corte láser con características personalizadas"

    def is_available(self) -> bool:
        """Verificar si el servicio de OpenAI está disponible"""
        return self.client is not None