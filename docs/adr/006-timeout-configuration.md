# ADR-006: Configure Extended Timeouts for AI Processing

**Status:** Accepted  
**Date:** 2026-03-07  
**Deciders:** Development Team  
**Technical Story:** Fix timeout issues when processing large clinical notes

## Context

During production testing, users experienced timeout errors when processing large or complex clinical notes. The default timeout configurations were insufficient for AI processing, which can take 10-15 seconds or more for comprehensive clinical documentation. This resulted in failed requests and poor user experience.

## Decision Drivers

- User reports of timeout errors with real clinical notes
- AI processing time varies based on note complexity (5-20 seconds)
- Need to balance responsiveness with reliability
- Frontend and backend timeout coordination
- AWS Bedrock client timeout limitations
- User experience requirements

## Considered Options

- Increase all timeouts to 120 seconds
- Implement progressive timeout strategy
- Use async processing with webhooks
- Keep default timeouts and optimize AI prompts

## Decision Outcome

**Chosen option:** "Increase all timeouts to 120 seconds"

Implement consistent 120-second timeouts across the entire stack (frontend, backend, AWS Bedrock client) to accommodate AI processing times while maintaining reasonable user expectations. This provides sufficient buffer for complex notes while preventing indefinite waits.

### Positive Consequences

- Eliminates timeout errors for typical clinical notes
- Provides buffer for complex processing
- Simple implementation across all layers
- Consistent timeout behavior
- Improved user experience
- Handles edge cases with very long notes

### Negative Consequences

- Users may wait longer for failed requests
- Increased resource usage for long-running requests
- May mask underlying performance issues
- Higher backend connection pool requirements

## Pros and Cons of the Options

### Increase all timeouts to 120 seconds

- **Good:** Simple and effective solution
- **Good:** Handles all typical use cases
- **Good:** Consistent across stack
- **Good:** Easy to implement and maintain
- **Bad:** Longer wait for failures
- **Bad:** May hide performance issues

### Progressive timeout strategy

- **Good:** Optimized for different request types
- **Good:** Better resource utilization
- **Bad:** Complex implementation
- **Bad:** Harder to debug
- **Bad:** Inconsistent user experience

### Async processing with webhooks

- **Good:** No timeout issues
- **Good:** Better scalability
- **Bad:** Significant architecture changes
- **Bad:** More complex error handling
- **Bad:** Requires polling or websockets

### Keep default timeouts

- **Good:** No changes needed
- **Good:** Faster failure detection
- **Bad:** Doesn't solve the problem
- **Bad:** Poor user experience

## Implementation Details

### Backend Changes (app/services/bedrock_client.py)

**Bedrock Client Configuration:**
```python
config = Config(
    read_timeout=120,
    connect_timeout=10,
    retries={
        'max_attempts': 3,
        'mode': 'adaptive'
    }
)
```

**Key Changes:**
- Increased read timeout from 60s to 120s
- Maintained 10s connect timeout
- Added adaptive retry strategy
- Configured for 3 retry attempts

### Frontend Changes (frontend/src/services/api.ts)

**Axios Configuration:**
```typescript
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 120000, // 120 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});
```

**Environment Variable (.env):**
```
VITE_API_TIMEOUT=120000
```

### Timeout Hierarchy

1. **Frontend Timeout:** 120 seconds (axios)
2. **Backend Timeout:** 120 seconds (Bedrock read timeout)
3. **Connect Timeout:** 10 seconds (quick failure for connection issues)

## Testing Results

**Before Changes:**
- ❌ Timeout errors with clinical notes > 500 words
- ❌ Inconsistent behavior
- ❌ Poor user experience

**After Changes:**
- ✅ Successfully processes notes up to 2000+ words
- ✅ Consistent behavior across all note sizes
- ✅ No timeout errors in testing
- ✅ Average processing time: 10-12 seconds
- ✅ Maximum observed time: 18 seconds

## Performance Metrics

**Typical Processing Times:**
- Short notes (< 200 words): 5-8 seconds
- Medium notes (200-800 words): 10-12 seconds
- Long notes (800-2000 words): 15-20 seconds

**Timeout Buffer:**
- 120-second timeout provides 6-10x buffer
- Handles network latency and retries
- Accommodates future model changes

## Monitoring and Alerts

**Recommended Monitoring:**
- Track request duration percentiles (p50, p95, p99)
- Alert on requests exceeding 60 seconds
- Monitor timeout error rates
- Track retry attempts

**CloudWatch Metrics:**
- API Gateway latency
- Lambda duration
- Bedrock invocation time

## Links

- [AWS Bedrock Timeout Configuration](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/configuration.html)
- [Axios Timeout Documentation](https://axios-http.com/docs/req_config)
- Related: [ADR-005: Amazon Nova Model Selection](005-amazon-nova-model-selection.md)
- Implementation: `app/services/bedrock_client.py`
- Implementation: `frontend/src/services/api.ts`

## Notes

The 120-second timeout was chosen based on:
- Observed maximum processing time of ~18 seconds
- 6x safety buffer for edge cases
- Industry standard for AI processing APIs
- User patience threshold (< 2 minutes)

Future optimizations could include:
- Streaming responses for real-time feedback
- Progress indicators during processing
- Caching for repeated requests
- Model optimization for faster inference

This configuration should be reviewed if:
- Processing times consistently exceed 60 seconds
- New models with different performance characteristics are adopted
- User feedback indicates timeout is too long

