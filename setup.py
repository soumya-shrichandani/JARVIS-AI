"""
JARVIS - Setup & Installation Package
# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="jarvis-autonomous-ai",
    version="85.2.0",
    author="Soumya shrichandani",
    author_email="soumya.shrichandani@example.com",
    description="The Ultimate Autonomous AI Assistant with 3D Holographic Cyber Core HUD",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Soumya-shrichandani/JARVIS-JARVIS",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "jarvis=main:main",
            "jarvis-cli=readme:main_menu",
        ],
    },
)
