#!/bin/bash
# Setup environment variables for Project Popcorn

echo "🍿 Project Popcorn - Environment Setup"
echo "======================================"
echo ""

# Check if .env already exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists!"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Keeping existing .env file."
        exit 0
    fi
fi

# Copy template
if [ -f "env.template" ]; then
    cp env.template .env
    echo "✓ Created .env from template"
else
    echo "❌ Error: env.template not found"
    exit 1
fi

# Ask for OpenRouter API Key
echo ""
echo "📝 Please enter your OpenRouter API Key"
echo "   (Get it from: https://openrouter.ai/keys)"
echo ""
read -p "OpenRouter API Key: " api_key

if [ -z "$api_key" ]; then
    echo ""
    echo "⚠️  No API key provided. You'll need to edit .env manually."
    echo "   Please set OPENROUTER_API_KEY in .env file"
else
    # Replace the placeholder in .env
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/your_openrouter_api_key_here/$api_key/" .env
    else
        # Linux
        sed -i "s/your_openrouter_api_key_here/$api_key/" .env
    fi
    echo ""
    echo "✓ OpenRouter API Key configured!"
fi

echo ""
echo "======================================"
echo "✅ Environment setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Review .env file if needed: nano .env"
echo "   2. Start services: docker-compose up -d"
echo "   3. Visit: http://localhost:8000"
echo ""
echo "💡 Tips:"
echo "   - All AI features use OpenRouter (only one API key needed!)"
echo "   - Models used:"
echo "     • Embeddings: openai/text-embedding-3-small"
echo "     • Guardrails: google/gemini-flash-1.5"
echo "     • Generation: openai/gpt-4-turbo"
