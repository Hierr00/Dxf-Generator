"""
Supabase Storage Service for DXF files
Servicio de almacenamiento de archivos DXF en Supabase
"""

import os
import logging
from typing import Optional, Dict, Any
import uuid
from datetime import datetime, timedelta
import tempfile

try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError as e:
    SUPABASE_AVAILABLE = False
    logging.warning(f"Supabase not available: {e}")
    Client = None

class SupabaseStorageService:
    """Servicio para manejar el almacenamiento de archivos DXF en Supabase"""

    def __init__(self):
        # Configuración de Supabase desde variables de entorno
        self.url = os.getenv("SUPABASE_URL", "https://lqvklucwcvjqvphqdodj.supabase.co")

        # Obtener keys desde variables de entorno
        self.service_key = os.getenv("SUPABASE_SERVICE_KEY")
        self.anon_key = os.getenv("SUPABASE_ANON_KEY")

        # Usar service_role key para evitar problemas RLS, fallback a anon_key
        self.api_key = self.service_key if self.service_key else self.anon_key

        if not self.api_key:
            logging.warning("⚠️ No Supabase API key configured. Set SUPABASE_SERVICE_KEY or SUPABASE_ANON_KEY")
        # Configuración de bucket desde variables de entorno
        self.bucket_name = os.getenv("SUPABASE_BUCKET", "dxf-files")
        self.folder_path = "DXF-GENERATOR-BACKEND"

        # Inicializar cliente
        self.client: Optional[Client] = None
        self.logger = logging.getLogger(__name__)

        try:
            if SUPABASE_AVAILABLE:
                # Usar la key apropiada (service_role evita RLS)
                self.client = create_client(self.url, self.api_key)
                key_type = "service_role" if self.service_key else "anon"
                self.logger.info(f"Supabase client initialized successfully with {key_type} key")
            else:
                self.client = None
                self.logger.warning("Supabase library not available")

        except Exception as e:
            self.logger.error(f"Failed to initialize Supabase client: {e}")
            self.client = None

    def is_available(self) -> bool:
        """Verificar si Supabase está disponible"""
        return self.client is not None

    def upload_dxf_file(self, dxf_content: bytes, filename: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Subir archivo DXF a Supabase Storage con detección inteligente

        Args:
            dxf_content: Contenido del archivo DXF en bytes
            filename: Nombre del archivo (se generará uno único si no se proporciona)
            metadata: Metadatos adicionales del archivo

        Returns:
            Dict con información del archivo subido o error
        """
        if not self.is_available():
            return {
                'success': False,
                'error': 'Supabase not available',
                'file_id': None,
                'public_url': None
            }

        try:
            # Generar nombre único si es necesario
            if not filename:
                filename = f"design_{uuid.uuid4().hex[:8]}.dxf"
            elif not filename.endswith('.dxf'):
                filename += '.dxf'

            # SUBIDA REAL A SUPABASE usando service_role key para bypass RLS
            file_id = uuid.uuid4().hex[:12]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            supabase_filename = f"{self.folder_path}_{timestamp}_{filename}"
            file_path = f"{self.folder_path}/{supabase_filename}"

            self.logger.info(f"Uploading to Supabase: {file_path}")

            # Subir archivo a Supabase Storage
            response = self.client.storage.from_(self.bucket_name).upload(
                path=file_path,
                file=dxf_content,
                file_options={
                    "content-type": "application/dxf",
                    "cache-control": "3600",
                    "upsert": "true"  # Sobrescribir si existe
                }
            )

            # Verificar respuesta
            if hasattr(response, 'error') and response.error:
                self.logger.error(f"Supabase upload error: {response.error}")
                raise Exception(f"Supabase upload failed: {response.error}")

            # Obtener URL pública
            public_url = self.client.storage.from_(self.bucket_name).get_public_url(file_path)

            self.logger.info(f"DXF file uploaded to Supabase successfully: {file_path}")

            return {
                'success': True,
                'file_id': file_id,
                'file_path': file_path,
                'public_url': public_url,
                'filename': supabase_filename,
                'size': len(dxf_content),
                'uploaded_at': datetime.now().isoformat(),
                'metadata': metadata or {},
                'storage_type': 'supabase'
            }

        except Exception as e:
            self.logger.error(f"Error storing DXF file: {e}")
            return {
                'success': False,
                'error': str(e),
                'file_id': None,
                'public_url': None
            }

    def get_signed_url(self, file_path: str, expires_in_seconds: int = 3600) -> Optional[str]:
        """
        Obtener URL firmada para descarga temporal

        Args:
            file_path: Ruta del archivo en Supabase
            expires_in_seconds: Tiempo de expiración en segundos

        Returns:
            URL firmada o None si hay error
        """
        if not self.is_available():
            return None

        try:
            response = self.client.storage.from_(self.bucket_name).create_signed_url(
                file_path,
                expires_in_seconds
            )

            if hasattr(response, 'error') and response.error:
                self.logger.error(f"Error creating signed URL: {response.error}")
                return None

            return response.get('signedURL') if hasattr(response, 'signedURL') else response

        except Exception as e:
            self.logger.error(f"Error creating signed URL: {e}")
            return None

    def delete_file(self, file_path: str) -> bool:
        """
        Eliminar archivo de Supabase Storage

        Args:
            file_path: Ruta del archivo a eliminar

        Returns:
            True si se eliminó correctamente, False en caso contrario
        """
        if not self.is_available():
            return False

        try:
            response = self.client.storage.from_(self.bucket_name).remove([file_path])

            if hasattr(response, 'error') and response.error:
                self.logger.error(f"Error deleting file: {response.error}")
                return False

            self.logger.info(f"Successfully deleted file: {file_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error deleting file: {e}")
            return False

    def list_files(self, folder: str = "", limit: int = 100) -> list:
        """
        Listar archivos en el bucket

        Args:
            folder: Carpeta a listar (opcional)
            limit: Límite de archivos a retornar

        Returns:
            Lista de archivos o lista vacía si hay error
        """
        if not self.is_available():
            return []

        try:
            response = self.client.storage.from_(self.bucket_name).list(
                folder,
                limit=limit,
                offset=0
            )

            if hasattr(response, 'error') and response.error:
                self.logger.error(f"Error listing files: {response.error}")
                return []

            return response if isinstance(response, list) else []

        except Exception as e:
            self.logger.error(f"Error listing files: {e}")
            return []

    def get_file_info(self, file_path: str) -> Optional[Dict]:
        """
        Obtener información de un archivo específico

        Args:
            file_path: Ruta del archivo

        Returns:
            Información del archivo o None si no existe
        """
        if not self.is_available():
            return None

        try:
            # Extraer folder y filename de file_path
            path_parts = file_path.split('/')
            folder = '/'.join(path_parts[:-1]) if len(path_parts) > 1 else ''
            filename = path_parts[-1]

            files = self.list_files(folder)

            for file_info in files:
                if file_info.get('name') == filename:
                    return {
                        'name': file_info.get('name'),
                        'size': file_info.get('metadata', {}).get('size', 0),
                        'created_at': file_info.get('created_at'),
                        'updated_at': file_info.get('updated_at'),
                        'public_url': self.client.storage.from_(self.bucket_name).get_public_url(file_path)
                    }

            return None

        except Exception as e:
            self.logger.error(f"Error getting file info: {e}")
            return None

    def cleanup_old_files(self, days_old: int = 30) -> int:
        """
        Limpiar archivos antiguos del bucket

        Args:
            days_old: Días de antigüedad para considerar archivos como viejos

        Returns:
            Número de archivos eliminados
        """
        if not self.is_available():
            return 0

        try:
            cutoff_date = datetime.now() - timedelta(days=days_old)
            files = self.list_files()
            deleted_count = 0

            for file_info in files:
                created_at = file_info.get('created_at')
                if created_at:
                    file_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    if file_date < cutoff_date:
                        file_path = file_info.get('name')
                        if file_path and self.delete_file(file_path):
                            deleted_count += 1

            self.logger.info(f"Cleaned up {deleted_count} old files")
            return deleted_count

        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return 0

# Instancia global del servicio
supabase_storage = SupabaseStorageService()