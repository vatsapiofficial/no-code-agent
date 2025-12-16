"""
Browser Automation Examples for the No-Code Agent System

This module demonstrates Chrome DevTools MCP and Playwright MCP integration
with mobile optimization for lightweight devices like Android Termux.
"""

import asyncio
import json
from pathlib import Path

# Add the project root to Python path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.agent_coordinator import AgentCoordinator
from src.agents.browser_automation_agent import BrowserAutomationAgent
from src.utils.mobile_optimization import MobileOptimizer, get_mobile_config
from config.settings import Settings


async def example_basic_browser_automation():
    """Example: Basic browser automation using both MCP servers"""
    print("=== Basic Browser Automation Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Get browser automation agent
        browser_agent = coordinator.agents.get('browser')
        if not browser_agent:
            print("❌ Browser automation agent not available")
            return
        
        # Test basic navigation
        print("🌐 Testing basic navigation...")
        result = await browser_agent.process({
            'action': 'navigate',
            'url': 'https://httpbin.org/html',
            'preferred_agent': 'playwright'
        })
        
        if result['status'] == 'success':
            print("✅ Navigation successful")
            print(f"   Title: {result.get('title', 'N/A')}")
            print(f"   URL: {result.get('final_url', 'N/A')}")
        else:
            print(f"❌ Navigation failed: {result}")
        
        # Test accessibility tree extraction
        print("\n♿ Testing accessibility tree extraction...")
        a11y_result = await browser_agent.process({
            'action': 'get_accessibility_tree',
            'url': 'https://httpbin.org/html',
            'preferred_agent': 'playwright'
        })
        
        if a11y_result['status'] == 'success':
            print("✅ Accessibility tree extracted")
            tree = a11y_result.get('accessibility_tree', {})
            print(f"   Element count: {a11y_result.get('element_count', 0)}")
            nav_elements = a11y_result.get('navigation_elements', [])
            print(f"   Navigation elements: {len(nav_elements)}")
        else:
            print(f"❌ Accessibility extraction failed: {a11y_result}")
        
        # Test page metrics
        print("\n📊 Testing page metrics...")
        metrics_result = await browser_agent.process({
            'action': 'get_page_metrics',
            'url': 'https://httpbin.org/html',
            'preferred_agent': 'playwright'
        })
        
        if metrics_result['status'] == 'success':
            print("✅ Page metrics collected")
            metrics = metrics_result.get('metrics', {})
            print(f"   Performance score: {metrics_result.get('performance_score', 0)}")
        else:
            print(f"❌ Metrics collection failed: {metrics_result}")
            
    except Exception as e:
        print(f"❌ Browser automation failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_chrome_devtools_integration():
    """Example: Chrome DevTools MCP integration for debugging"""
    print("\n=== Chrome DevTools MCP Integration Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        browser_agent = coordinator.agents.get('browser')
        if not browser_agent:
            print("❌ Browser automation agent not available")
            return
        
        # Test performance trace
        print("⚡ Testing performance trace...")
        perf_result = await browser_agent.process({
            'action': 'start_performance_trace',
            'url': 'https://example.com',
            'duration': 5,
            'preferred_agent': 'chrome'
        })
        
        if perf_result['status'] == 'success':
            print("✅ Performance trace started")
            print(f"   URL: {perf_result.get('url', 'N/A')}")
            print(f"   Duration: {perf_result.get('duration', 'N/A')}s")
        else:
            print(f"❌ Performance trace failed: {perf_result}")
        
        # Test page debugging
        print("\n🐛 Testing page debugging...")
        debug_result = await browser_agent.process({
            'action': 'debug_page',
            'url': 'https://example.com',
            'preferred_agent': 'chrome'
        })
        
        if debug_result['status'] == 'success':
            print("✅ Page debugging completed")
            debug_info = debug_result.get('debug_info', {})
            issues = debug_result.get('issues_found', [])
            print(f"   Issues found: {len(issues)}")
            for issue in issues[:3]:  # Show first 3 issues
                print(f"     - {issue}")
        else:
            print(f"❌ Page debugging failed: {debug_result}")
        
        # Test console logs
        print("\n📝 Testing console log extraction...")
        console_result = await browser_agent.process({
            'action': 'console_logs',
            'url': 'https://example.com',
            'preferred_agent': 'chrome'
        })
        
        if console_result['status'] == 'success':
            print("✅ Console logs extracted")
            console_data = console_result.get('console_data', {})
            errors = console_result.get('errors', [])
            print(f"   Errors found: {len(errors)}")
        else:
            print(f"❌ Console log extraction failed: {console_result}")
            
    except Exception as e:
        print(f"❌ Chrome DevTools integration failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_mobile_optimization():
    """Example: Mobile optimization for lightweight devices"""
    print("\n=== Mobile Optimization Example ===")
    
    # Test mobile optimizer
    optimizer = MobileOptimizer()
    device_info = optimizer.device_info
    
    print(f"📱 Device Information:")
    print(f"   Platform: {device_info.get('platform', 'Unknown')}")
    print(f"   Termux detected: {device_info.get('is_termux', False)}")
    print(f"   Android detected: {device_info.get('is_android', False)}")
    
    # Get resource limits
    resource_limits = optimizer.get_resource_limits()
    print(f"\n⚙️  Optimized Resource Limits:")
    print(f"   Max memory: {resource_limits.get('max_memory_mb', 'N/A')} MB")
    print(f"   Max CPU %: {resource_limits.get('max_cpu_percent', 'N/A')}%")
    print(f"   Concurrent sessions: {resource_limits.get('concurrent_sessions', 'N/A')}")
    print(f"   Browser cache: {resource_limits.get('browser_cache_size_mb', 'N/A')} MB")
    
    # Test browser launch configuration
    browser_config = optimizer.get_browser_launch_config()
    print(f"\n🌐 Browser Launch Configuration:")
    print(f"   Headless: {browser_config.get('headless', False)}")
    print(f"   Args count: {len(browser_config.get('args', []))}")
    
    # Test Termux optimizations
    if optimizer.is_termux:
        termux_opts = optimizer.get_termux_optimizations()
        print(f"\n🔧 Termux Optimizations:")
        print(f"   Storage path: {termux_opts.get('storage_paths', {}).get('tmp', 'N/A')}")
        print(f"   Recommended packages: {len(termux_opts.get('recommended_packages', []))}")
        
        # Show package recommendations
        packages = termux_opts.get('recommended_packages', [])
        print(f"   Packages to install: {', '.join(packages[:5])}")
    
    # Test mobile configuration
    mobile_config = get_mobile_config()
    print(f"\n📋 Mobile Configuration Summary:")
    print(f"   Mobile optimized: {mobile_config.get('mobile_optimized', False)}")
    print(f"   Termux mode: {mobile_config.get('termux_mode', False)}")
    
    # Test resource monitoring
    resource_usage = optimizer.monitor_resource_usage()
    if 'error' not in resource_usage:
        print(f"\n📊 Current Resource Usage:")
        memory = resource_usage.get('memory', {})
        print(f"   Memory used: {memory.get('used_gb', 0):.1f}GB / {memory.get('total_gb', 0):.1f}GB")
        print(f"   Memory usage: {memory.get('percent', 0):.1f}%")
        print(f"   CPU usage: {resource_usage.get('cpu_percent', 0):.1f}%")
    else:
        print(f"\n⚠️  Resource monitoring unavailable: {resource_usage.get('error')}")


async def example_comprehensive_web_analysis():
    """Example: Comprehensive web analysis using both agents"""
    print("\n=== Comprehensive Web Analysis Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        browser_agent = coordinator.agents.get('browser')
        if not browser_agent:
            print("❌ Browser automation agent not available")
            return
        
        # Test comprehensive analysis
        test_url = "https://example.com"
        print(f"🔍 Analyzing {test_url} comprehensively...")
        
        result = await browser_agent.comprehensive_web_analysis(
            url=test_url,
            analysis_type="full"
        )
        
        if result['status'] == 'success':
            print("✅ Comprehensive analysis completed")
            
            # Show results summary
            results = result.get('results', {})
            report = result.get('comprehensive_report', {})
            
            print(f"\n📈 Analysis Results:")
            print(f"   Performance score: {report.get('performance_score', 0):.1f}/100")
            print(f"   Accessibility score: {report.get('accessibility_score', 0):.1f}/100")
            print(f"   Overall score: {report.get('overall_score', 0):.1f}/100")
            
            # Show issues found
            issues = report.get('issues_found', [])
            if issues:
                print(f"\n🐛 Issues Found ({len(issues)}):")
                for issue in issues[:5]:  # Show first 5 issues
                    print(f"     - {issue}")
            
            # Show recommendations
            recommendations = report.get('recommendations', [])
            if recommendations:
                print(f"\n💡 Recommendations:")
                for rec in recommendations[:3]:  # Show first 3 recommendations
                    print(f"     - {rec}")
            
            # Show agent results
            chrome_results = results.get('chrome_devtools', {})
            playwright_results = results.get('playwright', {})
            
            print(f"\n🔧 Agent Results:")
            print(f"   Chrome DevTools: {'✅' if chrome_results and 'error' not in chrome_results else '❌'}")
            print(f"   Playwright: {'✅' if playwright_results and 'error' not in playwright_results else '❌'}")
        
        else:
            print(f"❌ Comprehensive analysis failed: {result}")
            
    except Exception as e:
        print(f"❌ Comprehensive analysis failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_mobile_browser_testing():
    """Example: Mobile-specific browser testing"""
    print("\n=== Mobile Browser Testing Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        browser_agent = coordinator.agents.get('browser')
        if not browser_agent:
            print("❌ Browser automation agent not available")
            return
        
        # Test mobile testing on different devices
        test_url = "https://example.com"
        devices = ["iPhone", "Android", "iPad"]
        
        for device in devices:
            print(f"\n📱 Testing on {device}...")
            
            result = await browser_agent.mobile_browser_testing(
                url=test_url,
                device_type=device
            )
            
            if result['status'] == 'success':
                print(f"✅ Mobile testing completed for {device}")
                
                # Show mobile report
                mobile_report = result.get('mobile_report', {})
                print(f"   Responsive design score: {mobile_report.get('responsive_design_score', 0):.1f}/100")
                print(f"   Touch friendliness score: {mobile_report.get('touch_friendliness_score', 0):.1f}/100")
                print(f"   Mobile performance: {mobile_report.get('performance_on_mobile', 0):.1f}/100")
                
                # Show mobile issues
                mobile_issues = mobile_report.get('mobile_issues', [])
                if mobile_issues:
                    print(f"   Mobile issues found: {len(mobile_issues)}")
                    for issue in mobile_issues[:3]:
                        print(f"     - {issue}")
            else:
                print(f"❌ Mobile testing failed for {device}: {result}")
        
    except Exception as e:
        print(f"❌ Mobile browser testing failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_termux_setup():
    """Example: Termux-specific setup and optimization"""
    print("\n=== Termux Setup and Optimization Example ===")
    
    # Check if we're in Termux
    optimizer = MobileOptimizer()
    
    if not optimizer.is_termux:
        print("ℹ️  This example is designed for Termux environment")
        print("   To test Termux optimizations, run this on an Android device with Termux")
        print("\n📋 Termux Setup Instructions:")
        print("1. Install Termux from F-Droid or GitHub")
        print("2. Install required packages:")
        print("   pkg install nodejs npm python git curl wget openssh")
        print("3. Clone the repository and run this example")
        return
    
    print("✅ Running in Termux environment")
    
    # Show Termux-specific optimizations
    termux_opts = optimizer.get_termux_optimizations()
    
    print(f"\n📦 Termux Package Recommendations:")
    packages = termux_opts.get('recommended_packages', [])
    for package in packages:
        print(f"   - {package}")
    
    print(f"\n💾 Termux Storage Paths:")
    storage = termux_opts.get('storage_paths', {})
    for key, path in storage.items():
        print(f"   {key}: {path}")
    
    print(f"\n⚡ Termux Performance Settings:")
    perf = termux_opts.get('performance', {})
    ulimit = perf.get('ulimit_settings', {})
    print(f"   File descriptors: {ulimit.get('nofile', 'N/A')}")
    print(f"   Process limit: {ulimit.get('nproc', 'N/A')}")
    print(f"   Node options: {perf.get('node_options', 'N/A')}")
    
    # Test Node.js configuration
    node_config = optimizer.configure_nodejs_for_mobile({})
    print(f"\n🟢 Node.js Configuration:")
    print(f"   Node options: {node_config.get('node_options', 'N/A')}")
    npm_config = node_config.get('npm_config', {})
    print(f"   NPM cache: {npm_config.get('cache', 'N/A')}")
    
    # Test Python configuration
    python_config = optimizer.configure_python_for_mobile({})
    print(f"\n🐍 Python Configuration:")
    print(f"   Python flags: {python_config.get('python_flags', [])}")
    
    # Show browser optimizations
    browser_opts = termux_opts.get('browser_optimizations', {})
    chromium_flags = browser_opts.get('chromium_flags', [])
    print(f"\n🌐 Browser Optimizations:")
    print(f"   Chromium flags: {len(chromium_flags)} flags configured")
    
    print(f"\n🎯 Next Steps for Termux:")
    print("1. Install required packages with: pkg install <package>")
    print("2. Configure the agent with mobile optimization enabled")
    print("3. Run browser automation tasks with resource constraints")
    print("4. Monitor resource usage to ensure optimal performance")


async def example_auto_device_optimization():
    """Example: Automatic device optimization detection"""
    print("\n=== Auto Device Optimization Example ===")
    
    optimizer = MobileOptimizer()
    
    # Get device capabilities
    device_info = optimizer.device_info
    resource_limits = optimizer.get_resource_limits()
    
    print(f"🔍 Device Capability Assessment:")
    
    # Memory assessment
    memory_info = device_info.get('memory', {})
    total_memory = memory_info.get('total_gb', 0)
    
    if total_memory <= 2:
        memory_tier = "Very Constrained"
        recommendation = "Use minimal resource settings, headless-only browsing"
    elif total_memory <= 4:
        memory_tier = "Moderately Constrained"
        recommendation = "Use balanced resource settings, limit concurrent operations"
    elif total_memory <= 8:
        memory_tier = "Well-Equipped"
        recommendation = "Use standard resource settings, moderate concurrency"
    else:
        memory_tier = "High-End"
        recommendation = "Use full resource settings, high concurrency possible"
    
    print(f"   Memory: {total_memory:.1f}GB ({memory_tier} device)")
    print(f"   CPU cores: {device_info.get('cpu', {}).get('count', 'Unknown')}")
    print(f"   Recommendation: {recommendation}")
    
    # Check if resource limits should be applied
    should_limit = optimizer.should_apply_resource_limits()
    print(f"\n⚙️  Resource Management:")
    print(f"   Apply resource limits: {'Yes' if should_limit else 'No'}")
    print(f"   Max memory limit: {resource_limits.get('max_memory_mb', 'N/A')} MB")
    print(f"   Concurrent sessions: {resource_limits.get('concurrent_sessions', 'N/A')}")
    print(f"   Timeout multiplier: {resource_limits.get('timeout_multiplier', 'N/A')}x")
    
    # Show battery optimization recommendations
    battery_opts = optimizer.get_battery_optimization_config()
    power_saving = battery_opts.get('power_saving', {})
    
    print(f"\n🔋 Battery Optimization Recommendations:")
    print(f"   Reduce CPU usage: {'Yes' if power_saving.get('reduce_cpu_usage') else 'No'}")
    print(f"   Batch operations: {'Yes' if power_saving.get('batch_operations') else 'No'}")
    print(f"   Aggressive caching: {'Yes' if power_saving.get('cache_aggressively') else 'No'}")
    
    # Generate optimized configuration
    optimized_config = optimizer.get_optimized_config()
    
    print(f"\n📋 Generated Configuration Summary:")
    print(f"   Mobile optimized: {optimized_config.get('mobile_optimized', False)}")
    print(f"   Termux mode: {optimized_config.get('termux_mode', False)}")
    print(f"   Resource limits configured: {len(optimized_config.get('resource_limits', {}))} settings")
    print(f"   Battery optimization: {optimized_config.get('battery_optimization', {}) != {}}")


async def main():
    """Run all browser automation examples"""
    print("No-Code Agent System - Browser Automation Examples")
    print("=" * 60)
    
    # Check configuration
    config_path = Path("config/settings.yaml")
    if not config_path.exists():
        print("❌ Configuration file not found")
        return
    
    settings = Settings("config/settings.yaml")
    browser_config = settings.get('browser_automation', {})
    mobile_config = settings.get('mobile_optimization', {})
    
    if not browser_config.get('enabled', False):
        print("⚠️  Browser automation is disabled")
        print("   To enable it, set 'browser_automation.enabled: true' in config/settings.yaml")
        print("   You also need Node.js 18+ installed for MCP servers")
        return
    
    print("🚀 Running browser automation examples...\n")
    
    # Run examples
    await example_basic_browser_automation()
    await example_chrome_devtools_integration()
    await example_mobile_optimization()
    await example_comprehensive_web_analysis()
    await example_mobile_browser_testing()
    await example_termux_setup()
    await example_auto_device_optimization()
    
    print("\n🎯 All browser automation examples completed!")
    print("\n📝 Note: Some examples require:")
    print("   - Node.js 18+ installed")
    print("   - Chrome DevTools MCP server: npx chrome-devtools-mcp@latest")
    print("   - Playwright MCP server: npx @playwright/mcp@latest")
    print("   - For mobile testing: Android device with Termux")


if __name__ == "__main__":
    asyncio.run(main())