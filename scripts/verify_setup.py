#!/usr/bin/env python3
"""Verify Project Popcorn setup and dependencies."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 12:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} (需要 3.12+)")
        return False


def check_dependencies():
    """Check if all dependencies are installed."""
    print("\n📦 Checking dependencies...")
    
    required = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "pydantic_settings",
        "sqlalchemy",
        "asyncpg",
        "pgvector",
        "httpx",
        "openai",
        "python_dotenv",
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (未安裝)")
            missing.append(package)
    
    return len(missing) == 0


def check_env_file():
    """Check if .env file exists."""
    print("\n⚙️  Checking configuration...")
    
    env_path = Path(__file__).parent.parent / ".env"
    
    if env_path.exists():
        print(f"   ✅ .env file exists")
        
        # Check for required keys
        with open(env_path) as f:
            content = f.read()
            
        required_keys = [
            "OPENROUTER_API_KEY",
            "OPENAI_API_KEY",
            "DATABASE_URL",
        ]
        
        missing_keys = []
        for key in required_keys:
            if key in content and "your_" not in content.split(key)[1].split("\n")[0]:
                print(f"   ✅ {key} is set")
            else:
                print(f"   ⚠️  {key} needs to be configured")
                missing_keys.append(key)
        
        return len(missing_keys) == 0
    else:
        print(f"   ❌ .env file not found")
        print(f"      Run: cp .env.template .env")
        return False


def check_project_structure():
    """Check if project structure is correct."""
    print("\n📁 Checking project structure...")
    
    base_path = Path(__file__).parent.parent
    
    required_paths = [
        "src/main.py",
        "src/shared/config/settings.py",
        "src/features/chat/router.py",
        "src/features/knowledge/router.py",
        "src/static/index.html",
        "docker-compose.yml",
        "pyproject.toml",
    ]
    
    all_exist = True
    for path in required_paths:
        full_path = base_path / path
        if full_path.exists():
            print(f"   ✅ {path}")
        else:
            print(f"   ❌ {path} (missing)")
            all_exist = False
    
    return all_exist


def test_imports():
    """Test if core modules can be imported."""
    print("\n🔬 Testing module imports...")
    
    modules = [
        "src.shared.config",
        "src.shared.infrastructure",
        "src.features.chat.router",
        "src.features.knowledge.router",
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except Exception as e:
            print(f"   ❌ {module}: {e}")
            all_ok = False
    
    return all_ok


def main():
    """Run all checks."""
    print("=" * 60)
    print("🍿 Project Popcorn - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Configuration", check_env_file),
        ("Project Structure", check_project_structure),
        ("Module Imports", test_imports),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error during {name} check: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("📊 Summary")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! You're ready to start Popcorn!")
        print("\n📝 Next steps:")
        print("   1. Start services: docker-compose up -d")
        print("   2. Visit: http://localhost:8000")
        print("   3. Check API docs: http://localhost:8000/docs")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\n💡 Quick fixes:")
        print("   - Install dependencies: uv pip install -e .")
        print("   - Create .env: cp .env.template .env")
        print("   - Configure API keys in .env")
        return 1


if __name__ == "__main__":
    sys.exit(main())
