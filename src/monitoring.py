"""Privacy-minimized, process-local operational telemetry via JSON logs."""
import json
import logging
import time
import uuid
from contextvars import ContextVar

logger = logging.getLogger('uvicorn.error')
request_id = ContextVar('monitoring_request_id', default=None)


def emit(event, **fields):
    logger.info(json.dumps({'event': event, 'request_id': request_id.get(), **fields}, separators=(',', ':')))


def provider_event(outcome, elapsed, *, fallback=False, code=None, recovered=False):
    code = code if isinstance(code, int) else None
    category = ('success' if outcome == 'success' else
                'timeout' if code in (408, 504) else
                'rate_limit_or_quota' if code == 429 else
                'provider_unavailable' if code in (500, 502, 503) else
                'permission' if code in (401, 403) else
                'invalid_request' if code == 400 else 'other')
    emit('provider_attempt', outcome=outcome, category=category, code=code,
         duration_ms=round(elapsed * 1000, 3), fallback=fallback, recovered=recovered)


def record_answer(result):
    status = result.get('status')
    if status not in {'SUPPORTED','PARTIAL','ABSTAINED','AMBIGUOUS','CONFLICT','ERROR'}:
        status = 'UNKNOWN'
    method = result.get('answer_method', 'RAG_OR_EARLY_EXIT')
    if result.get('cache_hit'):
        method = 'CACHE'
    if method not in {'CACHE','RAG','RAG_OR_EARLY_EXIT','VERIFIED_TABLE_LOOKUP','DETERMINISTIC_NUMERICAL_REASONING'}:
        method = 'OTHER'
    calls = result.get('usage', {}).get('api_calls')
    emit('answer_outcome', status=status, method=method,
         api_calls=calls if type(calls) is int and calls >= 0 else None)


class MonitoringMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        rid = uuid.uuid4().hex
        token = request_id.set(rid)
        start = time.perf_counter()
        status = 500
        failed = False

        async def monitored_send(message):
            nonlocal status
            if message['type'] == 'http.response.start':
                status = message['status']
                headers = [(k,v) for k,v in message.get('headers', []) if k.lower() != b'x-request-id']
                message = {**message, 'headers': headers + [(b'x-request-id', rid.encode('ascii'))]}
            await send(message)

        try:
            await self.app(scope, receive, monitored_send)
        except BaseException:
            failed = True
            raise
        finally:
            route = getattr(scope.get('route'), 'path', None) or 'UNMATCHED'
            method = scope.get('method')
            emit('http_request', route=route, method=method if method in {'GET','POST','DELETE','PUT','PATCH','HEAD','OPTIONS'} else 'OTHER',
                 status=status, failed=failed, duration_ms=round((time.perf_counter()-start)*1000,3))
            request_id.reset(token)
