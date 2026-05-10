from setuptools import setup, find_packages

setup(
    name="neurocli",
    version="0.1.0",
    py_modules=["neurocli"],
    install_requires=[],
    entry_points={
        "console_scripts": [
            "neuro=neurocli:main",
        ],
    },
    author="Aman Sachan",
    author_email="amansachan92905@gmail.com",
    description="AI Shell Copilot — natural language to shell commands",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: MIT License",
    ],
    python_requires=">=3.10",
)