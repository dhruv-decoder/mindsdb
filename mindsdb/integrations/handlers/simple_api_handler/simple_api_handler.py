import requests
import pandas as pd
from typing import Any, Dict
from mindsdb.integrations.libs.api_handler import APIHandler
from mindsdb.integrations.libs.response import (
    HandlerStatusResponse as StatusResponse,
    HandlerResponse as Response,
    RESPONSE_TYPE
)
from mindsdb.utilities import log
from .simple_api_table import FilesTable

logger = log.getLogger(__name__)

class XYZAPIHandler(APIHandler):
    """Handler for XYZ API file system"""
    
    def __init__(self, name: str, **kwargs):
        super().__init__(name)
        self.connection_args = kwargs.get('connection_data', {})
        self.integration_id = kwargs.get('integration_id')
        self.is_connected = False
        self._tables = {}
        
        # Register tables
        self._register_table('files', FilesTable)
        
    def connect(self) -> StatusResponse:
        """Set up connection to the API"""
        if self.is_connected:
            return StatusResponse(True)
            
        try:
            # Test connection with a simple API call
            api_url = self.connection_args.get('api_url', '')
            auth_token = self.connection_args.get('auth_token', '')
            
            if not api_url or not auth_token:
                return StatusResponse(False, "API URL and auth token are required")
            
            # Test with a simple call to root directory
            result = self._make_api_call(location='/', max_objects=1)
            
            if result == -1:
                return StatusResponse(False, "Authentication failed")
            elif result == -2:
                return StatusResponse(False, "Permission denied")
            elif isinstance(result, dict) and 'error' in result:
                return StatusResponse(False, f"Connection error: {result['error']}")
            else:
                self.is_connected = True
                return StatusResponse(True)
                
        except Exception as e:
            return StatusResponse(False, f"Connection error: {str(e)}")
    
    def check_connection(self) -> StatusResponse:
        """Check if connection is alive"""
        try:
            result = self._make_api_call(location='/', max_objects=1)
            if result == -1:
                return StatusResponse(False, "Authentication failed")
            elif result == -2:
                return StatusResponse(False, "Permission denied")
            else:
                return StatusResponse(True)
        except Exception as e:
            return StatusResponse(False, f"Connection check failed: {str(e)}")
    
    def native_query(self, query: Any) -> Response:
        """Execute native query"""
        try:
            return Response(
                RESPONSE_TYPE.OK,
                data_frame=pd.DataFrame([{'query': str(query), 'status': 'executed'}])
            )
        except Exception as e:
            logger.error(f"Native query error: {e}")
            return Response(RESPONSE_TYPE.ERROR, error_message=str(e))
    
    def call_application_api(self, method_name: str = None, params: dict = None) -> pd.DataFrame:
        """Make API call and return DataFrame"""
        try:
            if method_name == 'get_files':
                location = params.get('location', '/')
                max_objects = params.get('max_objects', 10)
                
                # Make API call with pagination handling
                all_files = []
                offset = 0
                
                while True:
                    result = self._make_api_call(location, max_objects, offset)
                    
                    if result == -1:
                        return pd.DataFrame([{'error': 'Authentication failed'}])
                    elif result == -2:
                        return pd.DataFrame([{'error': 'Permission denied on folder'}])
                    elif isinstance(result, dict) and 'error' in result:
                        return pd.DataFrame([{'error': result['error']}])
                    elif isinstance(result, dict):
                        # Add files to our collection
                        files = result.get('files', [])
                        all_files.extend(files)
                        
                        # Check if there are more files
                        next_offset = result.get('next_offset', -1)
                        if next_offset == -1:
                            break
                        offset = next_offset
                    else:
                        break
                
                # Convert to DataFrame
                if all_files:
                    return pd.DataFrame(all_files)
                else:
                    return pd.DataFrame([{'message': 'No files found'}])
                    
            else:
                return pd.DataFrame([{'error': f'Unknown method: {method_name}'}])
                
        except Exception as e:
            logger.error(f"API call error: {e}")
            return pd.DataFrame([{'error': str(e)}])
    
    def _make_api_call(self, location: str, max_objects: int, offset: int = 0) -> Any:
        """Make the actual API call to /getfiles endpoint"""
        try:
            api_url = self.connection_args.get('api_url', '').rstrip('/')
            auth_token = self.connection_args.get('auth_token', '')
            
            # Prepare request
            url = f"{api_url}/getfiles"
            
            # You can adjust this based on whether the API expects GET or POST
            params = {
                'auth_token': auth_token,
                'location': location,
                'max_objects': max_objects,
                'offset': offset  # Add offset for pagination
            }
            
            # Make the request (adjust method as needed)
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse the response based on the API documentation
                if isinstance(data, dict):
                    # If the API returns a structured response
                    return data
                elif isinstance(data, int):
                    # If the API returns just a number (-1, -2, or count)
                    return data
                else:
                    # Parse based on your API's actual response format
                    return self._parse_api_response(data)
            else:
                return {'error': f'HTTP {response.status_code}: {response.text}'}
                
        except Exception as e:
            return {'error': str(e)}
    
    def _parse_api_response(self, data: Any) -> Dict:
        """Parse the API response into a structured format"""
        # This method should be customized based on the actual API response format
        # For now, this is a placeholder implementation
        
        if isinstance(data, list):
            files = []
            for item in data:
                if isinstance(item, dict):
                    files.append({
                        'filename': item.get('name', ''),
                        'size': item.get('size', 0),
                        'modified_date': item.get('modified', ''),
                        'location': item.get('path', ''),
                        'file_type': item.get('type', ''),
                        'permissions': item.get('permissions', ''),
                    })
                else:
                    files.append({
                        'filename': str(item),
                        'size': 0,
                        'modified_date': '',
                        'location': '',
                        'file_type': '',
                        'permissions': '',
                    })
            
            return {
                'files': files,
                'next_offset': -1  # This should be extracted from actual API response
            }
        else:
            return {'files': [], 'next_offset': -1}
    
    def _register_table(self, table_name: str, table_class):
        """Register a table"""
        self._tables[table_name] = table_class(self)
    
    def get_tables(self) -> Response:
        """Return list of available tables"""
        tables = [{'table_name': name} for name in self._tables.keys()]
        return Response(RESPONSE_TYPE.OK, data_frame=pd.DataFrame(tables))
    
    def get_columns(self, table_name: str) -> Response:
        """Return columns for a specific table"""
        if table_name in self._tables:
            columns = self._tables[table_name].get_columns()
            return Response(RESPONSE_TYPE.OK, data_frame=pd.DataFrame(columns))
        else:
            return Response(RESPONSE_TYPE.ERROR, error_message=f"Table '{table_name}' not found")

