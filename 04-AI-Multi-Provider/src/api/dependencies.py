from fastapi import Request

def get_clients(request: Request):
    return request.app.state.clients

def get_request_history(request: Request):
    return request.app.state.request_history