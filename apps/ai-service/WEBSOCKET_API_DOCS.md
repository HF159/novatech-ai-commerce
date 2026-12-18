# WebSocket API Documentation

## Connection

**Endpoint:** `ws://localhost:8005/ws/chat`

**Query Parameters:**
- `token` (optional): JWT authentication token
- `user_id` (optional): User identifier, defaults to "guest"

**Example Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8005/ws/chat?user_id=4');
```

## Message Format

All WebSocket messages must be JSON objects with a `type` field:

```json
{
  "type": "message_type",
  "...": "additional_fields"
}
```

## Supported Message Types

### 1. Chat Messages

**Send to server:**
```json
{
  "type": "chat",
  "content": "Hello, how can I find electronics?",
  "user_id": "4",
  "conversation_id": null,
  "timestamp": "2025-07-18T15:31:06.241812"
}
```

**Required fields:**
- `type`: Must be "chat"
- `content`: The user's message text

**Optional fields:**
- `user_id`: User identifier
- `conversation_id`: Conversation identifier (will be auto-generated if null)
- `timestamp`: Message timestamp

**Response from server:**
```json
{
  "type": "chat",
  "content": "I can help you find electronics! Here are some options...",
  "timestamp": "2025-07-18T15:31:07.123456",
  "recommendations": [
    {
      "id": "123",
      "name": "Product Name",
      "price": 99.99,
      "image": "image_url"
    }
  ],
  "conversation_id": "connection_id_or_provided_id",
  "message_id": "ai_message_id",
  "processing_time": 1.234,
  "tokens_used": 150,
  "user_intent": "product_search",
  "entities_found": ["electronics"]
}
```

### 2. Heartbeat Messages

**Send to server:**
```json
{
  "type": "heartbeat",
  "timestamp": "2025-07-18T15:31:26.913742"
}
```

**Response from server:**
```json
{
  "type": "heartbeat_response",
  "timestamp": "2025-07-18T15:31:26.914000",
  "status": "alive",
  "connection_id": "connection_uuid",
  "last_activity": "2025-07-18T15:31:26.913742"
}
```

### 3. Typing Indicators

**Send to server:**
```json
{
  "type": "typing",
  "is_typing": true,
  "user_id": "4",
  "conversation_id": null,
  "timestamp": "2025-07-18T15:31:06.241812"
}
```

**Response from server:**
```json
{
  "type": "typing_ack",
  "user_id": "4",
  "is_typing": true,
  "conversation_id": "connection_id_or_provided_id",
  "timestamp": "2025-07-18T15:31:06.242000"
}
```

**AI typing indicators (sent by server):**
```json
{
  "type": "typing",
  "is_typing": true,
  "message": "AI is thinking...",
  "conversation_id": "conversation_id"
}
```

### 4. System Messages

**Received from server:**
```json
{
  "type": "system",
  "content": "Connected to AI assistant. Send a message to start chatting.",
  "timestamp": "2025-07-18T15:31:06.000000",
  "system_type": "success"
}
```

**System types:**
- `success`: Green/positive messages
- `info`: Informational messages
- `warning`: Warning messages
- `error`: Error messages

### 5. Error Messages

**Received from server:**
```json
{
  "type": "error",
  "content": "Error description",
  "timestamp": "2025-07-18T15:31:06.000000",
  "error_code": "ERROR_CODE"
}
```

**Common error codes:**
- `INVALID_FORMAT`: Message format is invalid
- `MISSING_CONTENT`: Chat message missing content field
- `JSON_ERROR`: Invalid JSON format
- `PROCESSING_ERROR`: Error processing message
- `TOO_MANY_ERRORS`: Connection terminated due to repeated errors
- `RATE_LIMIT_EXCEEDED`: Rate limit exceeded

## Authentication

Authentication is optional and can be handled in two ways:

### 1. Query Parameter (Initial Connection)
```javascript
const ws = new WebSocket('ws://localhost:8005/ws/chat?token=your_jwt_token&user_id=4');
```

### 2. First Message Authentication
```json
{
  "type": "chat",
  "content": "Hello",
  "token": "your_jwt_token"
}
```

## Rate Limiting

- Maximum 20 messages per minute per connection
- Maximum 10 connections per IP address
- Connections with excessive errors (5+ consecutive) are automatically terminated

## Error Handling

The WebSocket connection includes circuit breaker protection:

- **Consecutive Error Limit**: 5 errors for chat, 3 for admin, 10 for voice
- **Automatic Termination**: Connections are terminated after too many errors
- **Rate Limiting**: High error rates trigger temporary blocks
- **Circuit Breaker**: Service temporarily rejects connections during high error periods

## Example JavaScript Client

```javascript
class WebSocketClient {
  constructor(userId) {
    this.userId = userId;
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect() {
    this.ws = new WebSocket(`ws://localhost:8005/ws/chat?user_id=${this.userId}`);
    
    this.ws.onopen = () => {
      console.log('Connected to WebSocket');
      this.reconnectAttempts = 0;
      this.startHeartbeat();
    };

    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };

    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.stopHeartbeat();
      this.reconnect();
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  sendMessage(content) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'chat',
        content: content,
        user_id: this.userId,
        conversation_id: null,
        timestamp: new Date().toISOString()
      }));
    }
  }

  sendTyping(isTyping) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'typing',
        is_typing: isTyping,
        user_id: this.userId,
        conversation_id: null,
        timestamp: new Date().toISOString()
      }));
    }
  }

  startHeartbeat() {
    this.heartbeatInterval = setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({
          type: 'heartbeat',
          timestamp: new Date().toISOString()
        }));
      }
    }, 30000); // Every 30 seconds
  }

  stopHeartbeat() {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }
  }

  handleMessage(message) {
    switch (message.type) {
      case 'chat':
        this.onChatMessage(message);
        break;
      case 'typing':
        this.onTypingIndicator(message);
        break;
      case 'heartbeat_response':
        this.onHeartbeatResponse(message);
        break;
      case 'system':
        this.onSystemMessage(message);
        break;
      case 'error':
        this.onErrorMessage(message);
        break;
      default:
        console.log('Unknown message type:', message.type);
    }
  }

  onChatMessage(message) {
    // Handle AI chat response
    console.log('AI Response:', message.content);
    if (message.recommendations) {
      console.log('Recommendations:', message.recommendations);
    }
  }

  onTypingIndicator(message) {
    // Handle typing indicators
    console.log('Typing:', message.is_typing);
  }

  onHeartbeatResponse(message) {
    // Handle heartbeat response
    console.log('Heartbeat:', message.status);
  }

  onSystemMessage(message) {
    // Handle system messages
    console.log('System:', message.content);
  }

  onErrorMessage(message) {
    // Handle error messages
    console.error('Error:', message.content, message.error_code);
  }

  reconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      setTimeout(() => {
        console.log(`Reconnecting... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
        this.connect();
      }, 1000 * this.reconnectAttempts);
    }
  }

  disconnect() {
    this.stopHeartbeat();
    if (this.ws) {
      this.ws.close();
    }
  }
}

// Usage
const client = new WebSocketClient('4');
client.connect();

// Send a message
client.sendMessage('Hello, I need help finding electronics');

// Send typing indicator
client.sendTyping(true);
setTimeout(() => client.sendTyping(false), 2000);
```

## Troubleshooting

### Common Issues

1. **"Invalid message format" errors**
   - Ensure all messages have a `type` field
   - Chat messages must have a `content` field
   - Send valid JSON objects

2. **Connection rejected**
   - Check if circuit breaker is open (too many errors)
   - Verify IP not blocked (max 10 connections per IP)
   - Wait for rate limits to reset

3. **Messages not received**
   - Check WebSocket connection state
   - Verify message format matches documentation
   - Check for error messages from server

4. **Authentication issues**
   - Verify JWT token is valid
   - Check token expiration
   - Ensure proper token format

### Debug Tips

- Check browser console for WebSocket errors
- Monitor server logs for detailed error messages
- Use the admin WebSocket endpoint for connection monitoring
- Verify the server is running on the correct port (8005)

## Admin Monitoring

Admin users can connect to `ws://localhost:8005/ws/chat/admin` for real-time monitoring of all connections and system statistics.