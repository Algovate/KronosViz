#!/usr/bin/env python3
"""
启动 Kronos 图表查看器 Web UI
"""

import sys
import argparse
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Parse command line arguments
parser = argparse.ArgumentParser(description="启动 KronosViz Web UI")
parser.add_argument("--share", action="store_true", help="启用公共链接分享")
parser.add_argument("--port", type=int, default=7860, help="指定端口号 (默认: 7860)")
args = parser.parse_args()

try:
    from web.app import create_app
    import gradio as gr

    print("🚀 启动 KronosViz Web UI...")
    print(f"🌐 访问地址: http://localhost:{args.port}")
    if args.share:
        print("🔗 公共链接分享已启用")

    # Create and launch the app
    app = create_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=args.port,
        share=args.share,
        show_error=True
    )

except ImportError as e:
    print(f"❌ 依赖错误: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ 启动失败: {e}")
    sys.exit(1)
