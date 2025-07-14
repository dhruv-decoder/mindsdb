import pandas as pd
from typing import List, Dict, Any, Optional
from mindsdb.integrations.libs.api_handler import APITable
from mindsdb.integrations.utilities.sql_utils import FilterCondition
from mindsdb_sql.parser import ast

class CrmFilesTable(APITable):
    """
    Table for CRM files data
    """
    
    def __init__(self, handler):
        super().__init__(handler)
        self.handler = handler
        self.name = "files"
        
    def get_columns(self) -> List[str]:
        """
        Returns the columns of the files table
        """
        return [
            "id",
            "name", 
            "size",
            "created",
            "location",
            "next_offset"
        ]
    
    def select(self, query: ast.Select) -> pd.DataFrame:
        """
        Handles SELECT queries for files
        """
        # Extract conditions from the query
        conditions = {}
        limit = None
        offset = 0
        
        if query.where:
            conditions = self._extract_conditions(query.where)
            
        if query.limit:
            limit = query.limit.value
            
        if query.offset:
            offset = query.offset.value
            
        # Default values
        location = conditions.get('location', 'documents')
        max_objects = limit if limit else 10
        
        # Call the API
        try:
            result = self.handler.call_application_api(
                method_name='get_files',
                params={
                    'location': location,
                    'max_objects': max_objects,
                    'offset': offset
                }
            )
            return result
        except Exception as e:
            # Return empty DataFrame on error
            return pd.DataFrame(columns=self.get_columns())
    
    def _extract_conditions(self, where_clause) -> Dict[str, Any]:
        """
        Extract conditions from WHERE clause
        """
        conditions = {}
        
        if isinstance(where_clause, ast.BinaryOperation):
            if where_clause.op == '=' and isinstance(where_clause.args[0], ast.Identifier):
                column_name = where_clause.args[0].parts[-1]
                if isinstance(where_clause.args[1], ast.Constant):
                    conditions[column_name] = where_clause.args[1].value
                    
        return conditions
    
    def insert(self, query: ast.Insert) -> None:
        """
        Files table is read-only, insert not supported
        """
        raise NotImplementedError("INSERT operation is not supported for files table")
    
    def update(self, query: ast.Update) -> None:
        """
        Files table is read-only, update not supported
        """
        raise NotImplementedError("UPDATE operation is not supported for files table")
    
    def delete(self, query: ast.Delete) -> None:
        """
        Files table is read-only, delete not supported
        """
        raise NotImplementedError("DELETE operation is not supported for files table")