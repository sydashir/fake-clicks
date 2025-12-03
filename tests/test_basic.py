"""Simple test to verify imports and basic functionality"""
import sys
from pathlib import Path

# Add src to path - need parent directory
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))


def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from config import Settings
        print("✅ Config module imported")
    except Exception as e:
        print(f"❌ Config module failed: {e}")
        return False
    
    try:
        from proxy import ProxyManager, IPTracker
        print("✅ Proxy module imported")
    except Exception as e:
        print(f"❌ Proxy module failed: {e}")
        return False
    
    try:
        from browser import StealthBrowser, HumanBehavior
        print("✅ Browser module imported")
    except Exception as e:
        print(f"❌ Browser module failed: {e}")
        return False
    
    try:
        from serp import SERPSearcher, ListingDetector
        print("✅ SERP module imported")
    except Exception as e:
        print(f"❌ SERP module failed: {e}")
        return False
    
    try:
        from queue.keyword_queue import KeywordQueue, KeywordStatus
        print("✅ Queue module imported")
    except Exception as e:
        print(f"❌ Queue module failed: {e}")
        return False

    
    try:
        from logging import setup_logging
        print("✅ Logging module imported")
    except Exception as e:
        print(f"❌ Logging module failed: {e}")
        return False
    
    return True


def test_configuration():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        from config import Settings
        
        config = Settings('config.yaml')
        
        assert config.target_domain == "renaissancerecovery.com"
        assert config.proxy_monthly_limit == 2
        assert len(config.click_targets) > 0
        
        print("✅ Configuration loaded successfully")
        print(f"   - Target domain: {config.target_domain}")
        print(f"   - Proxy limit: {config.proxy_monthly_limit}")
        print(f"   - Click targets: {config.click_targets}")
        
        return True
    
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False


def test_database():
    """Test database initialization"""
    print("\nTesting database...")
    
    try:
        from proxy import IPTracker
        
        tracker = IPTracker('data/test_bot.db')
        
        # Test can_use_ip
        can_use = tracker.can_use_ip('1.2.3.4', monthly_limit=2)
        assert can_use == True
        
        # Record usage
        tracker.record_usage('1.2.3.4')
        
        # Get stats
        stats = tracker.get_usage_stats()
        assert len(stats) == 1
        
        print("✅ Database operations successful")
        print(f"   - IP usage tracked: {stats[0]['ip']}")
        
        return True
    
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False


def test_keyword_queue():
    """Test keyword queue loading"""
    print("\nTesting keyword queue...")
    
    try:
        from queue.keyword_queue import KeywordQueue

        
        queue = KeywordQueue('data/keywords.csv')
        count = queue.load_from_csv()
        
        assert count > 0
        
        # Get first keyword
        kw = queue.get_next()
        assert kw is not None
        
        print("✅ Keyword queue working")
        print(f"   - Keywords loaded: {count}")
        print(f"   - First keyword: {kw.keyword}")
        
        return True
    
    except Exception as e:
        print(f"❌ Keyword queue test failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Traffic Bot - Basic Tests")
    print("=" * 60)
    
    all_passed = True
    
    all_passed &= test_imports()
    all_passed &= test_configuration()
    all_passed &= test_database()
    all_passed &= test_keyword_queue()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)
    
    sys.exit(0 if all_passed else 1)
