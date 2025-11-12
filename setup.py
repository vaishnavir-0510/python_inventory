from setuptools import setup, find_packages

setup(
    name="inventory_management",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "python-dateutil>=2.8.2",
        "PyQt6>=6.4.0",
        "fastapi>=0.95.0",
        "uvicorn>=0.21.1",
        "pydantic>=1.10.7",
        "python-multipart>=0.0.6",
    ],
    python_requires=">=3.8",
)
