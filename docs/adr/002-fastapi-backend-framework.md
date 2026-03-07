# ADR-002: Use FastAPI as Backend Framework

**Status:** Accepted  
**Date:** 2026-03-01  
**Deciders:** Development Team  
**Technical Story:** Backend framework selection

## Context

We need a Python web framework for building the Clinical Documentation Assistant backend API that:
- Provides high performance for AI processing workloads
- Supports async/await for concurrent request handling
- Offers automatic API documentation
- Has strong type safety
- Integrates well with AWS services

## Decision Drivers

- **Performance**: Handle concurrent AI processing requests efficiently
- **Type Safety**: Reduce runtime errors with type checking
- **Documentation**: Auto-generate API documentation
- **Developer Experience**: Fast development with good tooling
- **Async Support**: Native async/await for I/O-bound operations
- **Ecosystem**: Good integration with Python ML/AI libraries

## Considered Options

1. **FastAPI** - Modern async Python web framework
2. **Flask** - Lightweight WSGI framework
3. **Django** - Full-featured web framework
4. **Tornado** - Async web framework

## Decision Outcome

**Chosen option:** "FastAPI"

FastAPI provides the best combination of performance, developer experience, and features needed for our AI-powered API.

### Positive Consequences

- **High Performance**: Comparable to Node.js and Go
- **Async Native**: Built-in async/await support
- **Type Safety**: Pydantic models with automatic validation
- **Auto Documentation**: OpenAPI/Swagger docs generated automatically
- **Fast Development**: Intuitive API design
- **Modern Python**: Uses Python 3.9+ features
- **Dependency Injection**: Built-in DI system
- **Testing**: Easy to test with pytest

### Negative Consequences

- **Newer Framework**: Smaller community compared to Flask/Django
- **Learning Curve**: Async concepts may be new to some developers
- **Breaking Changes**: Framework still evolving (though stable)

## Pros and Cons of the Options

### FastAPI

- **Good:** Excellent performance (async)
- **Good:** Automatic API documentation
- **Good:** Type safety with Pydantic
- **Good:** Modern Python features
- **Good:** Great for microservices
- **Good:** Built-in validation
- **Bad:** Smaller ecosystem than Flask
- **Bad:** Requires async understanding

### Flask

- **Good:** Large ecosystem and community
- **Good:** Simple and flexible
- **Good:** Well-documented
- **Good:** Many extensions available
- **Bad:** Synchronous by default
- **Bad:** No built-in validation
- **Bad:** Manual API documentation
- **Bad:** Lower performance

### Django

- **Good:** Batteries-included framework
- **Good:** Excellent ORM
- **Good:** Admin interface
- **Good:** Large community
- **Bad:** Overkill for API-only service
- **Bad:** Heavier framework
- **Bad:** Slower than FastAPI
- **Bad:** More opinionated structure

### Tornado

- **Good:** Async support
- **Good:** Good performance
- **Bad:** Less modern API design
- **Bad:** Smaller community
- **Bad:** No automatic documentation
- **Bad:** Less intuitive than FastAPI

## Implementation Details

### Key Features Used

**Pydantic Models:**
```python
class ProcessRequest(BaseModel):
    clinical_note: str
    user_id: str
    include_summary: bool
    include_terminology: bool
```

**Async Endpoints:**
```python
@app.post("/process")
async def process_clinical_note(request: ProcessRequest):
    # Async processing
```

**Automatic Documentation:**
- OpenAPI schema at `/docs`
- ReDoc at `/redoc`

**Dependency Injection:**
```python
def get_bedrock_client():
    return BedrockClient()
```

### Performance Optimizations

- Async I/O for Bedrock API calls
- Connection pooling for external services
- Request timeout configuration
- Concurrent request handling

### API Structure

```
/health          - Health check
/validate        - Privacy validation
/process         - Clinical note processing
/review/approve  - Approval workflow
/audit           - Audit log retrieval
```

## Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Implementation: app/api/main.py](../../app/api/main.py)
- [API Schemas: app/api/schemas.py](../../app/api/schemas.py)

## Notes

- FastAPI's automatic validation caught many input errors during development
- OpenAPI documentation has been valuable for frontend integration
- Async support crucial for handling long-running Bedrock API calls
- Type hints improved code quality and reduced bugs
