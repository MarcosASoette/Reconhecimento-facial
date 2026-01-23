"""
Setup para distribuição do Sistema de Reconhecimento Facial
"""

from setuptools import setup, find_packages
from pathlib import Path

# Lê o README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="reconhecimento-facial-empresarial",
    version="1.0.0",
    author="Seu Nome/Empresa",
    author_email="seu_email@example.com",
    description="Sistema profissional de reconhecimento facial com IA para controle de acesso",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/seu_usuario/reconhecimento-facial",
    project_urls={
        "Bug Reports": "https://github.com/seu_usuario/reconhecimento-facial/issues",
        "Documentation": "https://github.com/seu_usuario/reconhecimento-facial/wiki",
        "Source Code": "https://github.com/seu_usuario/reconhecimento-facial",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: X11 Applications :: GTK",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: Portuguese (Brazilian)",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Graphics :: Viewers",
        "Topic :: System :: Monitoring",
        "Topic :: Office/Business",
    ],
    python_requires=">=3.7",
    install_requires=[
        "opencv-python>=4.13.0.0",
        "numpy>=2.0.0",
        "Pillow>=10.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov",
            "black",
            "pylint",
            "mypy",
        ],
        "docs": [
            "sphinx",
            "sphinx-rtd-theme",
        ],
        "build": [
            "pyinstaller>=6.0",
            "wheel",
            "twine",
        ],
    },
    entry_points={
        "console_scripts": [
            "reconhecimento-facial=app:main",
        ],
    },
    keywords=[
        "facial recognition",
        "reconhecimento facial",
        "access control",
        "computer vision",
        "machine learning",
        "biometrics",
        "security",
        "segurança",
    ],
    zip_safe=False,
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yaml", "*.yml"],
    },
)
