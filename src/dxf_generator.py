"""
Advanced DXF Generator Service
Servicio avanzado de generación de archivos DXF usando IA
"""

import ezdxf
from ezdxf import colors, units
import math
import numpy as np
from typing import List, Tuple, Dict, Optional, Union, Any
import logging
import json
from dataclasses import dataclass, field
from enum import Enum
import re
from abc import ABC, abstractmethod
import os
import tempfile
import uuid

# ==================== CONFIGURACIÓN Y TIPOS ====================

class CutType(Enum):
    """Tipos de corte para optimización"""
    CUT = "cut"           # Línea de corte
    ENGRAVE = "engrave"   # Grabado
    MARK = "mark"         # Marcado ligero
    FOLD = "fold"         # Línea de plegado

class Material(Enum):
    """Materiales comunes para corte láser"""
    ACRYLIC = {"thickness": [3, 5, 10], "kerf": 0.15}
    WOOD = {"thickness": [3, 5, 6, 9, 12], "kerf": 0.2}
    MDF = {"thickness": [3, 5, 9], "kerf": 0.18}
    CARDBOARD = {"thickness": [1, 2, 3], "kerf": 0.1}
    METAL = {"thickness": [1, 2, 3], "kerf": 0.25}
    FABRIC = {"thickness": [1, 2], "kerf": 0.05}
    LEATHER = {"thickness": [2, 3, 5], "kerf": 0.15}
    PAPER = {"thickness": [0.2, 0.5], "kerf": 0.05}

@dataclass
class CutSettings:
    """Configuración de corte optimizada"""
    material: Material
    thickness: float
    kerf_compensation: float
    power: int = 100
    speed: int = 10
    passes: int = 1

@dataclass
class DesignMetadata:
    """Metadatos del diseño"""
    name: str
    description: str
    material: Optional[Material] = None
    dimensions: Tuple[float, float] = (0, 0)
    elements_count: int = 0
    cut_length: float = 0.0
    estimated_time: float = 0.0
    complexity: str = "simple"

# ==================== GENERADOR BASE MEJORADO ====================

class ProductionDXFGenerator:
    """
    Generador DXF optimizado para producción con corte láser
    """

    def __init__(self, units='mm', material: Optional[Material] = None):
        self.doc = ezdxf.new('R2018')  # Versión más moderna
        self.msp = self.doc.modelspace()
        self.units = units
        self.material = material or Material.WOOD
        self.kerf = 0.0
        self.metadata = DesignMetadata(name="", description="")
        self.logger = self._setup_logger()

        self._setup_document()
        self._setup_layers()
        self._setup_styles()

    def _setup_logger(self):
        """Configurar sistema de logging"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        return logger

    def _setup_document(self):
        """Configurar documento con unidades y precisión"""
        self.doc.units = units.MM if self.units == 'mm' else units.IN
        self.doc.header['$LUNITS'] = 2  # Decimal
        self.doc.header['$LUPREC'] = 4  # 4 decimales de precisión
        self.doc.header['$AUNITS'] = 0  # Grados decimales
        self.doc.header['$AUPREC'] = 2  # 2 decimales para ángulos

    def _setup_layers(self):
        """Configurar capas optimizadas para producción"""
        layers_config = {
            # Capas de corte (orden de procesamiento)
            'CUT_INTERNAL': {'color': colors.RED, 'lineweight': 10, 'description': 'Cortes internos primero'},
            'CUT_EXTERNAL': {'color': colors.BLUE, 'lineweight': 10, 'description': 'Cortes externos último'},

            # Capas de grabado
            'ENGRAVE_DEEP': {'color': colors.GREEN, 'lineweight': 20, 'description': 'Grabado profundo'},
            'ENGRAVE_LIGHT': {'color': colors.YELLOW, 'lineweight': 5, 'description': 'Grabado superficial'},

            # Capas especiales
            'FOLD_LINES': {'color': colors.MAGENTA, 'lineweight': 5, 'description': 'Líneas de plegado'},
            'ASSEMBLY_MARKS': {'color': colors.CYAN, 'lineweight': 5, 'description': 'Marcas de ensamblaje'},
            'TEXT': {'color': colors.WHITE, 'lineweight': 1, 'description': 'Texto y anotaciones'},
            'DIMENSIONS': {'color': 8, 'lineweight': 1, 'description': 'Cotas'},

            # Capas de construcción (no se cortan)
            'CONSTRUCTION': {'color': colors.GRAY, 'lineweight': 1, 'description': 'Líneas auxiliares'},
            'NESTING': {'color': 9, 'lineweight': 1, 'description': 'Optimización de material'}
        }

        for layer_name, config in layers_config.items():
            layer = self.doc.layers.new(layer_name)
            layer.color = config['color']
            layer.lineweight = config['lineweight']

    def _setup_styles(self):
        """Configurar estilos de texto y dimensiones"""
        # Estilo de texto para grabado
        try:
            self.doc.styles.new('ENGRAVE', dxfattribs={
                'font': 'Arial',
                'height': 5,
                'width': 0.8,
            })
        except:
            pass

        # Estilo para marcado
        try:
            self.doc.styles.new('MARKING', dxfattribs={
                'font': 'Arial',
                'height': 3,
                'width': 0.9,
            })
        except:
            pass

    def add_rectangle(self, x, y, width, height, layer='CUT_EXTERNAL'):
        """Helper method to create rectangles"""
        points = [
            (x, y),
            (x + width, y),
            (x + width, y + height),
            (x, y + height),
            (x, y)
        ]
        return self.msp.add_lwpolyline(
            points,
            close=True,
            dxfattribs={'layer': layer}
        )

# ==================== GENERADORES ESPECIALIZADOS ====================

class ParametricShapeGenerator:
    """Generador de formas paramétricas optimizadas"""

    def __init__(self, generator: ProductionDXFGenerator):
        self.gen = generator
        self.msp = generator.msp

    def create_optimized_box(self, width: float, height: float, depth: float,
                            material_thickness: float = 3.0,
                            joint_type: str = 'finger') -> List:
        """
        Crear caja optimizada con juntas para ensamblaje
        """
        elements = []
        kerf = self.gen.material.value['kerf']

        # Compensación de kerf
        w = width + kerf
        h = height + kerf
        d = depth + kerf
        t = material_thickness

        # Panel frontal/trasero
        front_panel = self._create_panel_with_joints(
            w, h, t, joint_type,
            position=(0, 0),
            label="FRONT"
        )
        back_panel = self._create_panel_with_joints(
            w, h, t, joint_type,
            position=(w + 10, 0),
            label="BACK"
        )

        elements.extend(front_panel + back_panel)

        return elements

    def _create_panel_with_joints(self, width: float, height: float,
                                 thickness: float, joint_type: str,
                                 position: Tuple[float, float],
                                 label: str = "") -> List:
        """Crear panel con juntas para ensamblaje"""
        x, y = position
        elements = []

        # Panel básico
        points = [
            (x, y),
            (x + width, y),
            (x + width, y + height),
            (x, y + height),
            (x, y)
        ]
        panel = self.msp.add_lwpolyline(
            points,
            close=True,
            dxfattribs={'layer': 'CUT_EXTERNAL'}
        )
        elements.append(panel)

        # Agregar etiqueta
        if label:
            text = self.msp.add_text(
                label,
                dxfattribs={
                    'layer': 'ENGRAVE_LIGHT',
                    'height': 5,
                    'insert': (x + width/2, y + height/2),
                    'halign': 1,  # CENTER
                    'valign': 1   # MIDDLE
                }
            )
            elements.append(text)

        return elements

    def create_living_hinge(self, width: float, height: float,
                           pattern: str = 'wave',
                           position: Tuple[float, float] = (0, 0)) -> List:
        """
        Crear patrón de bisagra viva para materiales flexibles
        """
        x, y = position
        elements = []

        # Patrón ondulado
        line_spacing = 2.0
        cut_length = width * 0.8
        num_lines = int(height / line_spacing)

        for i in range(num_lines):
            if i % 2 == 0:
                line_x = x + (width - cut_length) / 2
            else:
                line_x = x + width * 0.1

            line_y = y + i * line_spacing

            line = self.msp.add_line(
                (line_x, line_y),
                (line_x + cut_length, line_y),
                dxfattribs={'layer': 'CUT_INTERNAL'}
            )
            elements.append(line)

        return elements

class OrganicShapeGenerator:
    """Generador de formas orgánicas y naturales"""

    def __init__(self, generator: ProductionDXFGenerator):
        self.gen = generator
        self.msp = generator.msp

    def create_voronoi_pattern(self, width: float, height: float,
                              num_points: int = 50,
                              position: Tuple[float, float] = (0, 0)) -> List:
        """
        Crear patrón Voronoi simplificado
        """
        x, y = position
        elements = []

        # Patrón hexagonal simplificado como alternativa
        hex_size = width / 10

        for i in range(int(width / hex_size)):
            for j in range(int(height / hex_size)):
                cx = x + i * hex_size * 1.5
                cy = y + j * hex_size * math.sqrt(3)

                if i % 2 == 1:
                    cy += hex_size * math.sqrt(3) / 2

                hex_points = []
                for k in range(6):
                    angle = k * 60
                    angle_rad = math.radians(angle)
                    px = cx + math.cos(angle_rad) * hex_size
                    py = cy + math.sin(angle_rad) * hex_size
                    hex_points.append((px, py))

                hexagon = self.msp.add_lwpolyline(
                    hex_points,
                    close=True,
                    dxfattribs={'layer': 'CUT_INTERNAL'}
                )
                elements.append(hexagon)

        # Marco exterior
        frame_points = [
            (x, y),
            (x + width, y),
            (x + width, y + height),
            (x, y + height),
            (x, y)
        ]
        frame = self.msp.add_lwpolyline(
            frame_points,
            close=True,
            dxfattribs={'layer': 'CUT_EXTERNAL'}
        )
        elements.append(frame)

        return elements

    def create_tree_fractal(self, iterations: int = 5,
                           trunk_length: float = 100,
                           angle: float = 30,
                           position: Tuple[float, float] = (0, 0)) -> List:
        """
        Crear árbol fractal usando recursión
        """
        elements = []

        def draw_branch(x1, y1, angle_deg, length, iteration):
            if iteration == 0:
                return

            # Calcular punto final de la rama
            x2 = x1 + length * math.cos(math.radians(angle_deg))
            y2 = y1 + length * math.sin(math.radians(angle_deg))

            # Dibujar rama
            branch = self.msp.add_line(
                (x1, y1), (x2, y2),
                dxfattribs={
                    'layer': 'CUT_INTERNAL' if iteration > 2 else 'CUT_EXTERNAL'
                }
            )
            elements.append(branch)

            # Crear ramas hijas
            new_length = length * 0.7
            draw_branch(x2, y2, angle_deg + 30, new_length, iteration - 1)
            draw_branch(x2, y2, angle_deg - 30, new_length, iteration - 1)

        # Iniciar desde el tronco
        x, y = position
        draw_branch(x, y, 90, trunk_length, iterations)

        return elements

class MechanicalPartsGenerator:
    """Generador de piezas mecánicas y engranajes"""

    def __init__(self, generator: ProductionDXFGenerator):
        self.gen = generator
        self.msp = generator.msp

    def create_gear(self, module: float = 2.0, teeth: int = 20,
                   pressure_angle: float = 20.0,
                   center_hole: float = 10.0,
                   position: Tuple[float, float] = (0, 0)) -> List:
        """
        Crear engranaje con perfil involuta simplificado
        """
        elements = []
        x, y = position

        # Cálculos de engranaje
        pitch_diameter = module * teeth
        addendum = module
        dedendum = 1.25 * module
        outer_diameter = pitch_diameter + 2 * addendum
        root_diameter = pitch_diameter - 2 * dedendum

        # Generar perfil simplificado del diente
        gear_points = []
        angle_step = 360 / teeth

        for i in range(teeth):
            base_angle = i * angle_step

            # Diente simplificado con 3 puntos
            for j in range(3):
                angle = base_angle + j * angle_step / 6 - angle_step / 12

                if j == 1:
                    radius = outer_diameter / 2
                else:
                    radius = root_diameter / 2

                angle_rad = math.radians(angle)
                px = x + radius * math.cos(angle_rad)
                py = y + radius * math.sin(angle_rad)
                gear_points.append((px, py))

        # Crear contorno del engranaje
        gear_outline = self.msp.add_lwpolyline(
            gear_points,
            close=True,
            dxfattribs={'layer': 'CUT_EXTERNAL'}
        )
        elements.append(gear_outline)

        # Agujero central
        center = self.msp.add_circle(
            center=(x, y),
            radius=center_hole / 2,
            dxfattribs={'layer': 'CUT_INTERNAL'}
        )
        elements.append(center)

        return elements

# ==================== OPTIMIZADOR DE CORTE ====================

class CuttingOptimizer:
    """Optimizador de trayectorias de corte"""

    def __init__(self, generator: ProductionDXFGenerator):
        self.gen = generator
        self.msp = generator.msp

    def optimize_cutting_order(self, elements: List) -> List:
        """
        Optimizar orden de corte: internos primero, externos después
        """
        internal = []
        external = []
        engrave = []

        for element in elements:
            try:
                layer = element.dxf.layer
                if 'INTERNAL' in layer:
                    internal.append(element)
                elif 'EXTERNAL' in layer:
                    external.append(element)
                elif 'ENGRAVE' in layer:
                    engrave.append(element)
                else:
                    external.append(element)
            except:
                external.append(element)

        # Orden óptimo: grabado -> cortes internos -> cortes externos
        return engrave + internal + external

    def calculate_cutting_path(self, elements: List) -> float:
        """
        Calcular longitud total de corte (aproximado)
        """
        total_length = 0.0

        for element in elements:
            try:
                # Aproximación básica de longitud
                if hasattr(element, 'dxf') and hasattr(element.dxf, 'layer'):
                    if 'CUT' in element.dxf.layer:
                        total_length += 100  # Estimación
            except:
                pass

        return total_length

# ==================== AGENTE INTELIGENTE ====================

class IntelligentDXFAgent:
    """
    Agente inteligente para generación de DXF basado en prompts
    """

    def __init__(self):
        self.generator = ProductionDXFGenerator()
        self.parametric = ParametricShapeGenerator(self.generator)
        self.organic = OrganicShapeGenerator(self.generator)
        self.mechanical = MechanicalPartsGenerator(self.generator)
        self.optimizer = CuttingOptimizer(self.generator)
        self.logger = logging.getLogger(__name__)

        # Base de conocimiento
        self.knowledge_base = {
            'productos': {
                'caja': self._create_box,
                'organizador': self._create_organizer,
                'soporte': self._create_stand,
                'marco': self._create_frame,
                'estuche': self._create_case,
                'bandeja': self._create_tray
            },
            'mecanismos': {
                'engranaje': self._create_gear,
                'gear': self._create_gear
            },
            'decorativo': {
                'mandala': self._create_mandala,
                'patron': self._create_pattern,
                'fractal': self._create_fractal,
                'geometrico': self._create_geometric
            },
            'formas': {
                'rectangulo': self._create_rectangle,
                'rectangle': self._create_rectangle,
                'circulo': self._create_circle,
                'circle': self._create_circle,
                'cuadrado': self._create_square,
                'square': self._create_square,
                'triangulo': self._create_triangle,
                'triangle': self._create_triangle
            }
        }

    def interpret_request(self, description: str,
                         size: Optional[Dict] = None,
                         material: Optional[str] = None) -> Dict:
        """
        Interpretar solicitud del usuario con procesamiento de lenguaje natural
        """
        description = description.lower().strip()
        self.logger.info(f"🤖 Interpretando: '{description}'")

        # Análisis de contexto
        context = self._analyze_context(description)

        # Extraer parámetros
        params = self._extract_parameters(description, size)

        # Seleccionar material
        if material:
            try:
                self.generator.material = Material[material.upper()]
            except:
                self.generator.material = Material.WOOD
        else:
            self.generator.material = self._suggest_material(context)

        # Generar diseño
        elements = self._generate_design(context, params)

        # Optimizar para corte
        elements = self.optimizer.optimize_cutting_order(elements)

        # Calcular metadatos
        metadata = self._calculate_metadata(elements, description)

        return {
            'success': True,
            'elements': elements,
            'metadata': metadata,
            'context': context,
            'material': self.generator.material.name
        }

    def _analyze_context(self, description: str) -> Dict:
        """Análisis contextual del prompt"""
        context = {
            'category': None,
            'type': None,
            'features': [],
            'dimensions': {},
            'complexity': 'simple'
        }

        # Detectar categoría principal
        for category, keywords in self.knowledge_base.items():
            for keyword in keywords.keys():
                if keyword in description:
                    context['category'] = category
                    context['type'] = keyword
                    break

        # Si no se encuentra una categoría específica, usar formas básicas
        if not context['category']:
            context['category'] = 'formas'
            context['type'] = 'rectangulo'  # por defecto

        return context

    def _extract_parameters(self, description: str,
                           size: Optional[Dict] = None) -> Dict:
        """Extraer parámetros dimensionales"""
        params = {
            'width': 100,
            'height': 100,
            'depth': 50,
            'thickness': 3,
            'quantity': 1,
            'units': 'mm'
        }

        if size:
            params.update(size)

        # Buscar dimensiones en el texto
        dimension_patterns = [
            r'(\d+)\s*x\s*(\d+)',  # 100x50
            r'(\d+)\s*mm',  # 100mm
            r'(\d+)\s*cm',  # 10cm
        ]

        for pattern in dimension_patterns:
            matches = re.findall(pattern, description)
            if matches:
                if isinstance(matches[0], tuple) and len(matches[0]) >= 2:
                    params['width'] = float(matches[0][0])
                    params['height'] = float(matches[0][1])
                elif isinstance(matches[0], str):
                    params['width'] = float(matches[0])

        return params

    def _suggest_material(self, context: Dict) -> Material:
        """Sugerir material basado en contexto"""
        material_suggestions = {
            'decorativo': Material.ACRYLIC,
            'mecanismos': Material.MDF,
            'productos': Material.WOOD,
            'formas': Material.ACRYLIC
        }

        category = context.get('category', 'productos')
        return material_suggestions.get(category, Material.WOOD)

    def _generate_design(self, context: Dict, params: Dict) -> List:
        """Generar diseño basado en contexto"""
        elements = []

        category = context.get('category')
        design_type = context.get('type')

        if category and design_type and category in self.knowledge_base:
            if design_type in self.knowledge_base[category]:
                generator_func = self.knowledge_base[category][design_type]
                elements = generator_func(params)

        if not elements:
            # Diseño por defecto
            elements = self._create_rectangle(params)

        return elements

    def _calculate_metadata(self, elements: List, description: str) -> DesignMetadata:
        """Calcular metadatos del diseño"""
        metadata = DesignMetadata(
            name=description[:50],
            description=description,
            material=self.generator.material,
            elements_count=len(elements)
        )

        # Calcular longitud de corte
        metadata.cut_length = self.optimizer.calculate_cutting_path(elements)
        metadata.estimated_time = metadata.cut_length / 100

        return metadata

    # ========== FUNCIONES GENERADORAS ESPECÍFICAS ==========

    def _create_box(self, params: Dict) -> List:
        """Crear caja"""
        return self.parametric.create_optimized_box(
            params['width'], params['height'], params['depth'],
            params['thickness']
        )

    def _create_organizer(self, params: Dict) -> List:
        """Crear organizador"""
        elements = self._create_box(params)

        # Agregar divisiones
        divisions = 3
        division_width = params['width'] / divisions

        for i in range(1, divisions):
            x = i * division_width
            divider = self.generator.msp.add_line(
                (x, 0), (x, params['depth']),
                dxfattribs={'layer': 'CUT_INTERNAL'}
            )
            elements.append(divider)

        return elements

    def _create_stand(self, params: Dict) -> List:
        """Crear soporte"""
        elements = []

        # Base
        base = self.generator.add_rectangle(
            0, 0, params['width'], params['depth'], 'CUT_EXTERNAL'
        )
        elements.append(base)

        # Soporte vertical
        support = self.generator.add_rectangle(
            params['width'] + 10, 0,
            params['width']/2, params['height'], 'CUT_EXTERNAL'
        )
        elements.append(support)

        return elements

    def _create_frame(self, params: Dict) -> List:
        """Crear marco"""
        elements = []

        # Marco exterior
        outer = self.generator.add_rectangle(
            0, 0, params['width'], params['height'], 'CUT_EXTERNAL'
        )
        elements.append(outer)

        # Apertura interior
        border = 20
        inner = self.generator.add_rectangle(
            border, border,
            params['width'] - 2*border,
            params['height'] - 2*border, 'CUT_INTERNAL'
        )
        elements.append(inner)

        return elements

    def _create_case(self, params: Dict) -> List:
        """Crear estuche"""
        elements = []

        # Panel principal
        panel = self.generator.add_rectangle(
            0, 0, params['width'], params['height'], 'CUT_EXTERNAL'
        )
        elements.append(panel)

        return elements

    def _create_tray(self, params: Dict) -> List:
        """Crear bandeja"""
        elements = []

        # Base
        base = self.generator.add_rectangle(
            0, 0, params['width'], params['height'], 'CUT_EXTERNAL'
        )
        elements.append(base)

        return elements

    def _create_gear(self, params: Dict) -> List:
        """Crear engranaje"""
        teeth = params.get('teeth', 20)
        module = params.get('module', 2.0)

        return self.mechanical.create_gear(
            module=module,
            teeth=teeth,
            position=(params['width']/2, params['height']/2)
        )

    def _create_mandala(self, params: Dict) -> List:
        """Crear mandala"""
        elements = []
        center = (params['width']/2, params['height']/2)

        # Círculos concéntricos
        for i in range(1, 6):
            radius = i * min(params['width'], params['height']) / 12
            circle = self.generator.msp.add_circle(
                center=center,
                radius=radius,
                dxfattribs={'layer': 'CUT_INTERNAL'}
            )
            elements.append(circle)

        return elements

    def _create_pattern(self, params: Dict) -> List:
        """Crear patrón"""
        return self.organic.create_voronoi_pattern(
            params['width'], params['height']
        )

    def _create_fractal(self, params: Dict) -> List:
        """Crear fractal"""
        return self.organic.create_tree_fractal(
            iterations=4,
            trunk_length=params.get('height', 100) / 2
        )

    def _create_geometric(self, params: Dict) -> List:
        """Crear patrón geométrico"""
        return self.organic.create_voronoi_pattern(
            params['width'], params['height'], 20
        )

    def _create_rectangle(self, params: Dict) -> List:
        """Crear rectángulo básico"""
        elements = []

        rect = self.generator.add_rectangle(
            0, 0, params['width'], params['height'], 'CUT_EXTERNAL'
        )
        elements.append(rect)

        return elements

    def _create_circle(self, params: Dict) -> List:
        """Crear círculo básico"""
        elements = []

        radius = min(params['width'], params['height']) / 2
        circle = self.generator.msp.add_circle(
            center=(radius, radius),
            radius=radius,
            dxfattribs={'layer': 'CUT_EXTERNAL'}
        )
        elements.append(circle)

        return elements

    def _create_square(self, params: Dict) -> List:
        """Crear cuadrado"""
        size = min(params['width'], params['height'])
        params_square = params.copy()
        params_square['width'] = size
        params_square['height'] = size
        return self._create_rectangle(params_square)

    def _create_triangle(self, params: Dict) -> List:
        """Crear triángulo"""
        elements = []

        # Triángulo equilátero
        height = params['height']
        width = params['width']

        points = [
            (width/2, 0),
            (0, height),
            (width, height),
            (width/2, 0)
        ]

        triangle = self.generator.msp.add_lwpolyline(
            points,
            close=True,
            dxfattribs={'layer': 'CUT_EXTERNAL'}
        )
        elements.append(triangle)

        return elements

# ==================== EXPORTADOR ====================

class DXFExporter:
    """Exportador DXF con soporte para Supabase"""

    def __init__(self, generator: ProductionDXFGenerator):
        self.generator = generator
        self.doc = generator.doc

    def export_to_file(self, filename: str) -> bool:
        """Exportar a archivo"""
        try:
            self.doc.saveas(filename)
            return True
        except Exception as e:
            logging.error(f"Error exportando DXF: {e}")
            return False

    def export_to_bytes(self) -> bytes:
        """Exportar a bytes para descarga"""
        try:
            # Crear archivo temporal con nombre único
            temp_id = str(uuid.uuid4())[:8]
            temp_filename = f"dxf_export_{temp_id}.dxf"
            temp_path = os.path.join(tempfile.gettempdir(), temp_filename)

            # Guardar archivo
            self.doc.saveas(temp_path)

            # Leer contenido
            with open(temp_path, 'rb') as f:
                content = f.read()

            # Limpiar archivo temporal
            try:
                os.unlink(temp_path)
            except:
                pass  # Ignorar si no se puede eliminar

            return content
        except Exception as e:
            logging.error(f"Error exportando DXF a bytes: {e}")
            return b''

    def export_to_supabase(self, filename: str = None, metadata: dict = None) -> dict:
        """Exportar directamente a Supabase Storage"""
        try:
            # Obtener contenido en bytes
            dxf_content = self.export_to_bytes()

            if not dxf_content:
                return {
                    'success': False,
                    'error': 'Failed to generate DXF content',
                    'public_url': None,
                    'file_info': None
                }

            # Importar Supabase service
            from .supabase_service import supabase_storage

            # Generar filename si no se proporciona
            if not filename:
                filename = f"design_{uuid.uuid4().hex[:12]}.dxf"

            # Subir a Supabase
            upload_result = supabase_storage.upload_dxf_file(
                dxf_content=dxf_content,
                filename=filename,
                metadata=metadata
            )

            return upload_result

        except Exception as e:
            logging.error(f"Error exporting to Supabase: {e}")
            return {
                'success': False,
                'error': str(e),
                'public_url': None,
                'file_info': None
            }

# ==================== FUNCIÓN PRINCIPAL ====================

def generate_dxf_from_prompt(prompt: str,
                            size_params: Optional[Dict] = None,
                            material: Optional[str] = None,
                            use_supabase: bool = True) -> Dict:
    """
    Función principal para generar DXF desde un prompt
    """
    try:
        # Crear agente inteligente
        agent = IntelligentDXFAgent()

        # Interpretar solicitud
        result = agent.interpret_request(prompt, size_params, material)

        if result['success']:
            # Crear exportador
            exporter = DXFExporter(agent.generator)

            # Preparar metadatos
            metadata = {
                'description': prompt,
                'material': result['material'],
                'elements_count': result['metadata'].elements_count,
                'estimated_time': result['metadata'].estimated_time,
                'generated_at': uuid.uuid4().hex
            }

            if use_supabase:
                # Exportar directamente a Supabase
                supabase_result = exporter.export_to_supabase(
                    filename=None,  # Se generará automáticamente
                    metadata=metadata
                )

                if supabase_result['success']:
                    return {
                        'success': True,
                        'supabase_info': supabase_result,
                        'public_url': supabase_result['public_url'],
                        'file_path': supabase_result['file_path'],
                        'metadata': metadata
                    }
                else:
                    # Fallback a bytes si Supabase falla
                    dxf_content = exporter.export_to_bytes()
                    return {
                        'success': True,
                        'dxf_content': dxf_content,
                        'supabase_error': supabase_result['error'],
                        'metadata': metadata
                    }
            else:
                # Exportar a bytes (modo tradicional)
                dxf_content = exporter.export_to_bytes()
                return {
                    'success': True,
                    'dxf_content': dxf_content,
                    'metadata': metadata
                }
        else:
            return {
                'success': False,
                'error': 'No se pudo generar el diseño'
            }

    except Exception as e:
        return {
            'success': False,
            'error': f'Error generando DXF: {str(e)}'
        }