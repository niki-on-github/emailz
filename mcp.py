"""Minimal stateless MCP endpoint (Streamable HTTP, JSON responses) serving one tool."""
from flask import abort, jsonify, request

PROTOCOL_VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26']


def add_mcp_endpoint(app, path, enabled, name, description, params, required, handler):
    tool = {
        'name': name,
        'description': description,
        'inputSchema': {
            'type': 'object',
            'properties': {p: {'type': 'string', 'description': d} for p, d in params.items()},
            'required': required,
        },
    }

    def call_tool(args):
        try:
            if not isinstance(args, dict):
                raise ValueError('arguments must be an object')
            args = {p: args[p] for p in params if args.get(p) is not None}
            for p, value in args.items():
                if not isinstance(value, str):
                    raise ValueError(f'{p} must be a string')
            for p in required:
                if not args.get(p, '').strip():
                    raise ValueError(f'{p} is required')
            text, is_error = handler(**args), False
        except Exception as e:
            text, is_error = f'Error: {e}', True
        return {'content': [{'type': 'text', 'text': text}], 'isError': is_error}

    def endpoint():
        if not enabled:
            abort(404)
        if request.method != 'POST':
            abort(405)

        msg = request.get_json()
        if not isinstance(msg, dict):
            abort(400)
        if 'id' not in msg:  # notification
            return '', 202

        method = msg.get('method')
        msg_params = msg.get('params') or {}
        if method == 'initialize':
            version = msg_params.get('protocolVersion')
            result = {
                'protocolVersion': version if version in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                'capabilities': {'tools': {}},
                'serverInfo': {'name': 'emailz', 'version': '1.0.0'},
            }
        elif method == 'ping':
            result = {}
        elif method == 'tools/list':
            result = {'tools': [tool]}
        elif method == 'tools/call' and msg_params.get('name') == name:
            result = call_tool(msg_params.get('arguments') or {})
        else:
            code, text = (-32602, 'Unknown tool') if method == 'tools/call' else (-32601, 'Method not found')
            return jsonify({'jsonrpc': '2.0', 'id': msg['id'], 'error': {'code': code, 'message': text}})
        return jsonify({'jsonrpc': '2.0', 'id': msg['id'], 'result': result})

    app.add_url_rule(path, endpoint=path, view_func=endpoint, methods=['GET', 'POST', 'DELETE'])
