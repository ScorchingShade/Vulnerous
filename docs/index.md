# Vulnerous v3.0

Vulnerous is a Python-based security tool that aggregates network security and analysis features into an easy-to-use package. It provides a command-line interface best suited for beginners and security enthusiasts.

## Table of Contents

- [Getting Started](#getting-started)
- [Using Vulnerous](#using-vulnerous)
- [Available Modules](#available-modules)
- [Contributing Modules](#contributing-modules)
- [Prerequisites](#prerequisites)
- [License](#license)

## Getting Started

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/ScorchingShade/Vulnerous.git
   cd Vulnerous
   ```

2. Make the script executable:
   ```bash
   chmod u+x main.py
   ```

3. Run Vulnerous:
   ```bash
   python3 main.py
   ```

### First Run

On first run, Vulnerous will:
- Detect your private and public IP addresses
- Initialize the module system
- Display the main menu

## Using Vulnerous

### Main Menu

When you run Vulnerous, you'll see the main menu:

```
Please choose your suite below:
1) IP Finder suite
2) Reconnaissance Suite
3) Encryptor © by Ankush
4) Vulnerous-web © by Ankush
5) Module Browser
6) Exit Vulnerous
```

### Available Suites

#### 1) IP Finder Suite

Finds your private and public IP addresses.

#### 2) Reconnaissance Suite

Runs network reconnaissance and scanning tools. Options include:
- Simple port scan with `nmap -F`
- OS detection with `nmap -O`

#### 3) Encryptor ©

Provides AES 128 encryption with RSA key exchange. Features:
- Encrypt username and password files
- Decrypt existing files with a secret key
- Generate new RSA key pairs
- Password strength evaluation

#### 4) Vulnerous-web ©

Web vulnerability scanner that checks for over 50 different security issues including:
- XSS, SQL injection, and command injection
- Header analysis
- SSL/TLS vulnerability detection
- WAF detection
- Subdomain enumeration
- And more...

## Available Modules

Vulnerous uses a plugin module system. Contributors can add new modules to the `modules/` directory following the standard interface.

### Built-in Modules

| Module | Category | Description |
|--------|----------|-------------|
| **IP Finder** | ip | Find your private and public IP addresses |
| **Reconnaissance** | recon | Network scanning and reconnaissance |
| **Encryptor** | encryptor | AES 128 encryption with RSA key exchange |
| **Vulnerous-web** | web | Web vulnerability scanner |

### Module System

#### Adding a New Module

Contributors can add new modules by creating a Python file in the `modules/` directory. Each module must implement a `get_info()` function that returns a dictionary with `name`, `description`, and `category` keys, and a `run()` function that executes the module's main functionality.

#### Module Interface

```python
def get_info():
    """Return module metadata."""
    return {
        "name": "Module Name",
        "description": "Brief description",
        "category": "category_name",
    }


def run():
    """Execute the module's main functionality."""
    # Your code here
    pass
```

#### Module Categories

- `ip` - IP address and network information modules
- `recon` - Reconnaissance and scanning modules
- `encryptor` - Encryption and cryptography modules
- `web` - Web vulnerability scanning modules

## Project Structure

```
Vulnerous/
├── main.py              # Entry point (replaces killer.sh)
├── modules/
│   ├── __init__.py      # Module registry and loader
│   ├── ip_finder.py     # IP finder module
│   ├── recon.py         # Reconnaissance module
│   ├── encryptor.py     # Encryptor module
│   └── web_scanner.py   # Web vulnerability scanner module
├── docs/
│   └── index.md         # This documentation
├── requirements.txt     # Python dependencies
└── README.md            # Basic project overview
```

## Contributing

### Adding a Module

1. Create a new Python file in the `modules/` directory
2. Implement `get_info()` and `run()` functions
3. Follow the naming convention: lowercase, underscores, `.py` extension
4. Test your module thoroughly
5. Submit a pull request

### Requirements

- Python 3.8 or higher
- `pycryptodome` for encryption module: `pip install pycryptodome`
- `progress` for progress bars: `pip install progress`

## License

```
Copyright (C) 2024 ScorchingShade

This program is free software: you can redistribute it and/or modify
it under the terms of the MIT License as it is published.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
MIT License for more details.
```

You should have received a copy of the MIT License
along with this program.