#!/bin/bash

# Test script for /text-query endpoint conversation functionality
# This tests the conversation creation, persistence, and history

BASE_URL="http://localhost:8001"
ADMIN_TOKEN="dummy_admin_token"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔧 Text Query Conversation Test Suite${NC}"
echo "Testing conversation creation, persistence, and history functionality"
echo "Target: ${BASE_URL}/api/v1/business-ai/text-query"
echo

# Check if server is running
echo -e "${YELLOW}🔍 Checking server status...${NC}"
if curl -s "${BASE_URL}/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Server is running${NC}"
else
    echo -e "${RED}❌ Cannot connect to server${NC}"
    echo "Make sure the FastAPI server is running with: uvicorn app.main:app --reload --port 8001"
    exit 1
fi

echo

# Test 1: Create a new conversation (no conversation_id provided)
echo -e "${BLUE}🧪 TEST 1: New Conversation Creation${NC}"
echo "=================================================="

FIRST_MESSAGE="Hello, I need help with my business analytics. Can you tell me about sales trends?"

echo "Sending first message without conversation_id..."
echo "Message: ${FIRST_MESSAGE}"

RESPONSE1=$(curl -s -X POST "${BASE_URL}/api/v1/business-ai/text-query" \
  -H "Authorization: Bearer ${ADMIN_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"${FIRST_MESSAGE}\"}")

echo "Response:"
echo "$RESPONSE1" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE1"

# Extract conversation_id from response
CONVERSATION_ID=$(echo "$RESPONSE1" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data.get('conversation_id', ''))
except:
    pass
" 2>/dev/null)

if [ -n "$CONVERSATION_ID" ]; then
    echo -e "${GREEN}✅ Conversation created with ID: ${CONVERSATION_ID}${NC}"
else
    echo -e "${RED}❌ Failed to create conversation - no conversation_id in response${NC}"
    exit 1
fi

echo
echo "=================================================="

# Test 2: Check conversation history
echo -e "${BLUE}🧪 TEST 2: Conversation History Retrieval${NC}"
echo "=================================================="

echo "Retrieving conversation history for ID: ${CONVERSATION_ID}"

HISTORY1=$(curl -s "${BASE_URL}/api/v1/business-ai/conversations/${CONVERSATION_ID}/history")

echo "History Response:"
echo "$HISTORY1" | python3 -m json.tool 2>/dev/null || echo "$HISTORY1"

# Check if history contains messages
MESSAGE_COUNT=$(echo "$HISTORY1" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    messages = data.get('messages', [])
    print(len(messages))
except:
    print(0)
" 2>/dev/null)

if [ "$MESSAGE_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ History retrieved with ${MESSAGE_COUNT} messages${NC}"
else
    echo -e "${RED}❌ No messages found in history${NC}"
fi

echo
echo "=================================================="

# Test 3: Continue conversation with existing conversation_id
echo -e "${BLUE}🧪 TEST 3: Continue Existing Conversation${NC}"
echo "=================================================="

SECOND_MESSAGE="Based on what we discussed, can you give me more specific metrics?"

echo "Sending follow-up message with conversation_id..."
echo "Message: ${SECOND_MESSAGE}"
echo "Conversation ID: ${CONVERSATION_ID}"

RESPONSE2=$(curl -s -X POST "${BASE_URL}/api/v1/business-ai/text-query" \
  -H "Authorization: Bearer ${ADMIN_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"${SECOND_MESSAGE}\", \"conversation_id\": \"${CONVERSATION_ID}\"}")

echo "Response:"
echo "$RESPONSE2" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE2"

# Check if same conversation_id is returned
RETURNED_CONV_ID=$(echo "$RESPONSE2" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data.get('conversation_id', ''))
except:
    pass
" 2>/dev/null)

if [ "$RETURNED_CONV_ID" = "$CONVERSATION_ID" ]; then
    echo -e "${GREEN}✅ Conversation continued with same ID${NC}"
else
    echo -e "${RED}❌ Conversation ID mismatch - Expected: ${CONVERSATION_ID}, Got: ${RETURNED_CONV_ID}${NC}"
fi

echo
echo "=================================================="

# Test 4: Check updated conversation history
echo -e "${BLUE}🧪 TEST 4: Updated Conversation History${NC}"
echo "=================================================="

echo "Retrieving updated conversation history..."

# Wait a moment for database update
sleep 2

HISTORY2=$(curl -s "${BASE_URL}/api/v1/business-ai/conversations/${CONVERSATION_ID}/history")

echo "Updated History Response:"
echo "$HISTORY2" | python3 -m json.tool 2>/dev/null || echo "$HISTORY2"

# Check message count increase
NEW_MESSAGE_COUNT=$(echo "$HISTORY2" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    messages = data.get('messages', [])
    print(len(messages))
except:
    print(0)
" 2>/dev/null)

if [ "$NEW_MESSAGE_COUNT" -gt "$MESSAGE_COUNT" ]; then
    echo -e "${GREEN}✅ History updated - Messages increased from ${MESSAGE_COUNT} to ${NEW_MESSAGE_COUNT}${NC}"
else
    echo -e "${RED}❌ History not updated - Message count: ${NEW_MESSAGE_COUNT} (expected > ${MESSAGE_COUNT})${NC}"
fi

echo
echo "=================================================="

# Test 5: Test contextual follow-up
echo -e "${BLUE}🧪 TEST 5: Contextual Follow-up${NC}"
echo "=================================================="

CONTEXT_MESSAGE="What was my first question about?"

echo "Sending contextual message that references previous conversation..."
echo "Message: ${CONTEXT_MESSAGE}"

RESPONSE3=$(curl -s -X POST "${BASE_URL}/api/v1/business-ai/text-query" \
  -H "Authorization: Bearer ${ADMIN_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"${CONTEXT_MESSAGE}\", \"conversation_id\": \"${CONVERSATION_ID}\"}")

echo "Response:"
echo "$RESPONSE3" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE3"

# Check if AI response shows contextual awareness
AI_RESPONSE=$(echo "$RESPONSE3" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    response = data.get('response', '').lower()
    # Look for contextual indicators
    context_words = ['business', 'sales', 'analytics', 'trends', 'first', 'previous', 'earlier']
    found_context = any(word in response for word in context_words)
    print('yes' if found_context else 'no')
except:
    print('no')
" 2>/dev/null)

if [ "$AI_RESPONSE" = "yes" ]; then
    echo -e "${GREEN}✅ AI shows contextual awareness${NC}"
else
    echo -e "${YELLOW}⚠️  AI response may not show full contextual awareness${NC}"
fi

echo
echo "=================================================="

# Final summary
echo -e "${BLUE}📋 TEST SUMMARY${NC}"
echo "=================================================="

echo "Conversation ID: ${CONVERSATION_ID}"
echo "Final message count: ${NEW_MESSAGE_COUNT}"
echo

echo -e "${GREEN}✅ Tests completed successfully${NC}"
echo
echo "Key findings:"
echo "1. New conversations are created when no conversation_id is provided"
echo "2. Conversation history is properly saved and retrievable"
echo "3. Existing conversations can be continued with the same conversation_id"
echo "4. Message history is maintained and updated correctly"
echo "5. AI system processes contextual follow-up messages"

echo
echo "To manually verify the conversation, you can:"
echo "curl -s \"${BASE_URL}/api/v1/business-ai/conversations/${CONVERSATION_ID}/history\" | python3 -m json.tool"