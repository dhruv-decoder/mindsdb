import requests
import pandas as pd
from typing import Dict, Any, Optional
from mindsdb.integrations.libs.api_handler import APIHandler
from mindsdb.integrations.libs.response import (
    HandlerStatusResponse as StatusResponse,
    HandlerResponse as Response,
    RESPONSE_TYPE
)
from mindsdb.utilities import log
from .crm_api_handler import CrmFilesTable

logger = log.getLogger(__name__)

class CrmApiHandler(APIHandler):
    """
    Handler for CRM API integration
    """
    
    def __init__(self, name: str, **kwargs):
        super().__init__(name)
        
        # Connection parameters
        self.connection_data = kwargs.get('connection_data', {})
        self.base_url = self.connection_data.get('base_url', '')
        self.auth_token = self.connection_data.get('auth_token', '')
        self.timeout = self.connection_data.get('timeout', 30)
        self.verify_ssl = self.connection_data.get('verify_ssl', True)
        
        # Initialize session
        self.session = requests.Session()
        
        # Initialize tables
        self._tables = {}
        
    def _register_table(self, table_name: str, table_class):
        """
        Register a table with the handler
        """
        self._tables[table_name] = table_class(self)
        
    def connect(self) -> StatusResponse:
        """
        Set up the connection to the CRM API
        """
        try:
            # Register available tables
            self._register_table('files', CrmFilesTable)
            
            # Test connection
            return self.check_connection()
            
        except Exception as e:
            logger.error(f"Error connecting to CRM API: {e}")
            return StatusResponse(
                success=False,
                error_message=f"Failed to connect: {str(e)}"
            )
    
    def check_connection(self) -> StatusResponse:
        """
        Check if the connection to the CRM API is healthy
        """
        try:
            # Try to make a simple request to test connectivity
            url = f"{self.base_url.rstrip('/')}/health"
            
            response = self.session.get(
                url,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                self.is_connected = True
                return StatusResponse(success=True)
            else:
                self.is_connected = False
                return StatusResponse(
                    success=False,
                    error_message=f"Health check failed with status {response.status_code}"
                )
                
        except requests.RequestException as e:
            self.is_connected = False
            return StatusResponse(
                success=False,
                error_message=f"Connection failed: {str(e)}"
            )
        except Exception as e:
            self.is_connected = False
            return StatusResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )
    
    def native_query(self, query: str) -> Response:
        """
        Execute a native query (not implemented for this API)
        """
        return Response(
            RESPONSE_TYPE.ERROR,
            error_message="Native queries are not supported for CRM API handler"
        )
    
    def call_application_api(self, method_name: str = None, params: Dict[str, Any] = None) -> pd.DataFrame:
        """
        Make API calls to the CRM system
        """
        if method_name == 'get_files':
            return self._get_files(params or {})
        else:
            raise ValueError(f"Unknown method: {method_name}")
    
    def _get_files(self, params: Dict[str, Any]) -> pd.DataFrame:
        """
        Get files from the CRM API
        """
        try:
            # Prepare request parameters
            location = params.get('location', 'documents')
            max_objects = params.get('max_objects', 10)
            offset = params.get('offset', 0)
            
            # Build the request URL
            url = f"{self.base_url.rstrip('/')}/getfiles"
            
            # Request parameters
            request_params = {
                'auth_token': self.auth_token,
                'location': location,
                'max_objects': max_objects,
                'offset': offset
            }
            
            logger.info(f"Making API request to {url} with params: {request_params}")
            
            # Make the API request
            response = self.session.get(
                url,
                params=request_params,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            # Handle response
            if response.status_code == 200:
                data = response.json()
                
                # Check API response status
                status = data.get('status', 0)
                
                if status == -1:
                    raise Exception("Authentication failed")
                elif status == -2:
                    raise Exception("Permission denied on file folder")
                elif status >= 0:
                    # Success - process the files
                    files = data.get('files', [])
                    
                    # Convert to DataFrame
                    df_data = []
                    for file_info in files:
                        df_data.append({
                            'id': file_info.get('id'),
                            'name': file_info.get('name'),
                            'size': file_info.get('size'),
                            'created': file_info.get('created'),
                            'location': location,
                            'next_offset': data.get('next_offset', -1)
                        })
                    
                    return pd.DataFrame(df_data)
                else:
                    raise Exception(f"Unknown API status: {status}")
                    
            else:
                # Handle HTTP errors
                try:
                    error_data = response.json()
                    error_message = error_data.get('message', f"HTTP {response.status_code}")
                except:
                    error_message = f"HTTP {response.status_code}"
                    
                raise Exception(f"API request failed: {error_message}")
                
        except Exception as e:
            logger.error(f"Error in _get_files: {e}")
            # Return empty DataFrame on error
            return pd.DataFrame(columns=[
                'id', 'name', 'size', 'created', 'location', 'next_offset'
            ])
    
    def get_tables(self) -> Response:
        """
        Return list of available tables
        """
        return Response(
            RESPONSE_TYPE.TABLE,
            data_frame=pd.DataFrame({
                'table_name': list(self._tables.keys()),
                'table_type': ['BASE TABLE'] * len(self._tables)
            })
        )
    
    def get_columns(self, table_name: str) -> Response:
        """
        Return columns for a specific table
        """
        if table_name not in self._tables:
            return Response(
                RESPONSE_TYPE.ERROR,
                error_message=f"Table '{table_name}' not found"
            )
            
        table = self._tables[table_name]
        columns = table.get_columns()
        
        return Response(
            RESPONSE_TYPE.TABLE,
            data_frame=pd.DataFrame({
                'column_name': columns,
                'data_type': ['VARCHAR'] * len(columns)  # Simplified type mapping
            })
        )

