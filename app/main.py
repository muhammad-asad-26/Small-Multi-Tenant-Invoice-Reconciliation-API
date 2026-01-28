from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter
from app.core.database import engine, Base
from app.api.routers import api_router
from app.graphql.schema import schema

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Multi-Tenant Invoice Reconciliation API")

# Mount REST API
app.include_router(api_router, prefix="/api/v1")

# Mount GraphQL API
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
def read_root():
    return {"message": "Invoice Reconciliation API is running"}
