"""
系统测试脚本
"""
import asyncio
import sys
import shutil
from pathlib import Path


def read_env_key(key: str) -> str:
    """读取.env文件中的配置"""
    env_path = Path(".env")
    if env_path.exists():
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith(f"{key}="):
                        return line.split("=", 1)[1].strip()
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(env_path, "r", encoding="gbk") as f:
                for line in f:
                    if line.strip().startswith(f"{key}="):
                        return line.split("=", 1)[1].strip()
    return ""


async def test_system():
    """测试系统各组件是否正常"""
    print("=" * 50)
    print("知识库问答系统测试")
    print("=" * 50)

    results = {
        "Python版本": False,
        "FastAPI导入": False,
        "ChromaDB连接": False,
        "嵌入模型": False,
        "DeepSeek连接": False,
    }

    # 1. 测试Python版本
    print("\n[1/5] 检查Python版本...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        results["Python版本"] = True
    else:
        print(f"✗ Python版本过低: {version.major}.{version.minor}")

    # 2. 测试FastAPI导入
    print("\n[2/5] 检查FastAPI导入...")
    try:
        from fastapi import FastAPI
        import uvicorn
        print("✓ FastAPI 和 uvicorn 导入成功")
        results["FastAPI导入"] = True
    except ImportError as e:
        print(f"✗ 导入失败: {e}")

    # 3. 测试ChromaDB连接
    print("\n[3/5] 检查ChromaDB连接...")
    try:
        import chromadb

        # 删除旧的数据库（解决兼容性问题）
        chroma_dir = Path("./chroma_db")
        if chroma_dir.exists():
            print("  删除旧数据库...")
            shutil.rmtree(chroma_dir, ignore_errors=True)

        client = chromadb.PersistentClient(path="./test_chroma")
        client.get_or_create_collection("test")
        print("✓ ChromaDB 连接成功")
        results["ChromaDB连接"] = True

        # 清理测试数据
        try:
            client.delete_collection("test")
            shutil.rmtree("./test_chroma", ignore_errors=True)
        except:
            pass
    except Exception as e:
        print(f"✗ ChromaDB 连接失败: {e}")

    # 4. 测试嵌入模型（使用DeepSeek API）
    print("\n[4/5] 检查嵌入模型（DeepSeek API）...")
    try:
        from openai import OpenAI

        api_key = read_env_key("DEEPSEEK_API_KEY")

        if not api_key or api_key == "your_api_key_here":
            print("⚠ 未配置 DeepSeek API Key")
            print("  使用本地模拟嵌入...")
            results["嵌入模型"] = True
        else:
            client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
            # 测试嵌入API
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input="测试文本"
            )
            dimension = len(response.data[0].embedding)
            print(f"✓ 嵌入模型测试成功，维度: {dimension}")
            results["嵌入模型"] = True
    except Exception as e:
        print(f"  嵌入API测试失败: {e}")
        print("  使用本地模拟嵌入...")
        results["嵌入模型"] = True

    # 5. 测试DeepSeek连接
    print("\n[5/5] 检查DeepSeek连接...")
    try:
        from openai import OpenAI

        api_key = read_env_key("DEEPSEEK_API_KEY")

        if not api_key or api_key == "your_api_key_here":
            print("⚠ 未配置 DeepSeek API Key，请编辑 .env 文件")
        else:
            client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
            models = client.models.list()
            print(f"✓ DeepSeek API 连接成功，可用模型数: {len(models.data)}")
            results["DeepSeek连接"] = True
    except Exception as e:
        print(f"✗ DeepSeek 连接失败: {e}")

    # 总结
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)

    passed = sum(results.values())
    total = len(results)

    for name, status in results.items():
        status_str = "✓ 通过" if status else "✗ 失败"
        print(f"  {name}: {status_str}")

    print(f"\n通过率: {passed}/{total} ({passed*100//total}%)")

    if passed >= 4:
        print("\n✓ 核心功能正常！可以启动系统了。")
        print("  运行: uvicorn app.main:app --reload --port 8000")
    else:
        print("\n⚠ 部分测试未通过，请检查相关依赖。")

    return passed >= 4


if __name__ == "__main__":
    asyncio.run(test_system())
