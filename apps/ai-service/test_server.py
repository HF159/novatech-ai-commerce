#!/usr/bin/env python3
"""
Minimal test server to verify FastAPI and WebSocket functionality
"""

from fastapi import FastAPI, WebSocket, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time
import json

# Create FastAPI app
app = FastAPI(title="Test Server")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Log the request
    print(f"\nREQUEST: {request.method} {request.url}")
    print(f"   Client: {request.client}")
    
    # Process request
    response = await call_next(request)
    
    # Log the response
    process_time = time.time() - start_time
    print(f"RESPONSE: {response.status_code} - {process_time:.3f}s\n")
    
    return response

# Simple test endpoints
@app.get("/")
async def root():
    print("=== ROOT ENDPOINT HIT ===")
    return {"message": "Test server is working!", "timestamp": time.time()}

@app.get("/test")
async def test():
    print("=== TEST ENDPOINT HIT ===")
    return {"status": "ok", "message": "This is a test endpoint"}

# Simple WebSocket endpoint
@app.websocket("/ws/test")
async def websocket_endpoint(websocket: WebSocket):
    print("\nWebSocket connection attempt...")
    
    await websocket.accept()
    print("WebSocket connected!")
    
    try:
        # Send welcome message
        await websocket.send_text(json.dumps({
            "type": "welcome",
            "message": "Connected to test WebSocket!"
        }))
        print("Welcome message sent")
        
        # Echo loop
        while True:
            # Receive message
            data = await websocket.receive_text()
            print(f"Received: {data}")
            
            # Send echo response
            response = json.dumps({
                "type": "echo",
                "original": data,
                "response": f"Echo: {data}",
                "timestamp": time.time()
            })
            
            await websocket.send_text(response)
            print(f"Sent: {response}")
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        print("WebSocket disconnected\n")

if __name__ == "__main__":
    print("Starting Test Server...")
    print("Server: http://localhost:3001")
    print("Docs: http://localhost:3001/docs")
    print("WebSocket: ws://localhost:3001/ws/test")
    print("-" * 50)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=3001,
        log_level="info"
    )