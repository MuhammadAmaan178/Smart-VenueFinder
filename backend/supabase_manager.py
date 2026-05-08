import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()


class SupabaseManager:
    def __init__(self):
        # WARNING: This class uses the Supabase REST API (via supabase-py).
        # It is subject to Row-Level Security (RLS).
        # For direct PostgreSQL queries that bypass RLS, use utils/db.py (DATABASE_URL).
        
        self.url = os.getenv("SUPABASE_URL")
        # Prioritize SERVICE_ROLE_KEY to avoid RLS headaches, fallback to SUPABASE_KEY
        self.key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", os.getenv("SUPABASE_KEY"))
        self.client: Client = None

    def initialize(self):
        """Initialize Supabase client"""
        try:
            self.client = create_client(self.url, self.key)
            return True
        except Exception as e:
            print(f"Error initializing Supabase: {e}")
            return False

    def get_client(self):
        """Get Supabase client instance"""
        if not self.client:
            self.initialize()
        return self.client

    def execute_query(self, table, operation="select", **kwargs):
        """Execute query with error handling"""
        try:
            if operation == "select":
                query = self.client.table(table).select("*")
                if "where" in kwargs:
                    for key, value in kwargs["where"].items():
                        query = query.eq(key, value)
                return query.execute()
            elif operation == "insert":
                return self.client.table(table).insert(kwargs["data"]).execute()
            elif operation == "update":
                return (
                    self.client.table(table)
                    .update(kwargs["data"])
                    .eq(kwargs["column"], kwargs["value"])
                    .execute()
                )
            elif operation == "delete":
                return (
                    self.client.table(table)
                    .delete()
                    .eq(kwargs["column"], kwargs["value"])
                    .execute()
                )
        except Exception as e:
            return {"error": str(e), "data": None}


# Initialize
supabase_manager = SupabaseManager()
