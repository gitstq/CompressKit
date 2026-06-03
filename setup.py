"""
CompressKit 安装配置 / CompressKit Installation Configuration
"""

from setuptools import setup, find_packages

setup(
    name="compresskit",
    version="0.1.0",
    description="轻量级LLM输出智能压缩工具包 / Lightweight LLM Output Smart Compression Toolkit",
    long_description=open("README.md", "r", encoding="utf-8").read() if __import__('os').path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    author="CompressKit Team",
    license="MIT",
    python_requires=">=3.9",
    packages=find_packages(),
    package_dir={"": "."},
    entry_points={
        "console_scripts": [
            "compresskit=compresskit.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Text Processing",
        "Topic :: Utilities",
    ],
)
