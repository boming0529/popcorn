#!/bin/bash
# Quick API test script for Project Popcorn

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🍿 Project Popcorn - API Test Script"
echo "===================================="
echo ""

# Test 1: Health Check
echo -e "${YELLOW}Test 1: Health Check${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/health")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Server is healthy"
    echo "Response: $body"
else
    echo -e "${RED}✗ FAIL${NC} - Server health check failed (HTTP $http_code)"
    exit 1
fi
echo ""

# Test 2: API Info
echo -e "${YELLOW}Test 2: API Info${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/info")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - API info retrieved"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo -e "${RED}✗ FAIL${NC} - Failed to get API info (HTTP $http_code)"
fi
echo ""

# Test 3: Knowledge Stats
echo -e "${YELLOW}Test 3: Knowledge Base Stats${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/knowledge/stats")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Knowledge stats retrieved"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo -e "${RED}✗ FAIL${NC} - Failed to get knowledge stats (HTTP $http_code)"
fi
echo ""

# Test 4: Upload Example Data
echo -e "${YELLOW}Test 4: Upload Example Data${NC}"
if [ -f "scripts/example_data.txt" ]; then
    response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/knowledge/upload" \
        -F "file=@scripts/example_data.txt")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" = "200" ]; then
        echo -e "${GREEN}✓ PASS${NC} - Example data uploaded successfully"
        echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    else
        echo -e "${RED}✗ FAIL${NC} - Failed to upload data (HTTP $http_code)"
        echo "$body"
    fi
else
    echo -e "${YELLOW}⊘ SKIP${NC} - Example data file not found"
fi
echo ""

# Test 5: Search Knowledge
echo -e "${YELLOW}Test 5: Search Knowledge Base${NC}"
response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/knowledge/search" \
    -H "Content-Type: application/json" \
    -d '{"query": "什麼是 RAG？", "top_k": 3, "threshold": 0.5}')
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Knowledge search successful"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo -e "${YELLOW}⊘ WARN${NC} - Search may have no results (HTTP $http_code)"
    echo "$body"
fi
echo ""

# Test 6: Chat Message (Non-streaming)
echo -e "${YELLOW}Test 6: Chat Message (Non-streaming)${NC}"
response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/chat/message" \
    -H "Content-Type: application/json" \
    -d '{"message": "Hello! Can you introduce yourself?", "use_rag": false}')
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Chat message successful"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo -e "${RED}✗ FAIL${NC} - Chat message failed (HTTP $http_code)"
    echo "$body"
fi
echo ""

# Test 7: Chat Health
echo -e "${YELLOW}Test 7: Chat Service Health${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/chat/health")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✓ PASS${NC} - Chat service is healthy"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo -e "${RED}✗ FAIL${NC} - Chat service health check failed (HTTP $http_code)"
fi
echo ""

# Summary
echo "===================================="
echo -e "${GREEN}✓ API tests completed!${NC}"
echo ""
echo "📝 Next steps:"
echo "  1. Visit the frontend: $BASE_URL"
echo "  2. Check API docs: $BASE_URL/docs"
echo "  3. Try streaming chat: $BASE_URL/api/chat/stream"
echo ""
echo "💡 Tips:"
echo "  - Upload more documents to improve RAG quality"
echo "  - Adjust RAG parameters in .env file"
echo "  - Monitor logs: docker-compose logs -f app"
