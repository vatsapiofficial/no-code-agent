#!/usr/bin/env python3
"""Setup script for Codestral Assistant."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8') if (this_directory / "README.md").exists() else ""

# Read requirements
requirements = []
with open("requirements.txt", "r", encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="codestral-assistant",
    version="1.0.0",
    author="MiniMax Agent",
    author_email="agent@minimax.ai",
    description="Command-line coding assistant powered by Mistral's models for Termux",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/vatsapiofficial/codestral-assistant",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Code Generators",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Version Control :: Git",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "codestral=codestral_assistant.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "codestral_assistant": ["data/*"],
    },
    keywords=[
        "coding", "assistant", "ai", "code-analysis", "git", 
        "refactoring", "documentation", "termux", "cli", "mistral", "codestral"
    ],
    project_urls={
        "Bug Reports": "https://github.com/vatsapiofficial/codestral-assistant/issues",
        "Source": "https://github.com/vatsapiofficial/codestral-assistant",
        "Documentation": "https://github.com/vatsapiofficial/codestral-assistant/wiki",
    },
)