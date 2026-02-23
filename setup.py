"""
Setup script for GEM Trading V2
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="gem-trading-v2",
    version="2.0.0-alpha",
    author="GEM Trading Team",
    description="Advanced ML Trading Bot for MetaTrader 5",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Financial and Insurance Industry",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "MetaTrader5>=5.0.45",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "xgboost>=2.0.0",
        "tensorflow>=2.13.0",
        "scikit-learn>=1.3.0",
        "lightgbm>=4.0.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "websockets>=12.0",
        "sqlalchemy>=2.0.0",
        "redis>=5.0.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "python-dateutil>=2.8.0",
        "loguru>=0.7.0",
        "pytest>=7.4.0",
        "pytest-cov>=4.1.0",
        "pytest-asyncio>=0.21.0",
    ],
    entry_points={
        "console_scripts": [
            "gem-trading=scripts.start_bot:main",
        ],
    },
)
