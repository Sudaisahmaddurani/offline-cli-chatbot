# DEVCHAT

DEVCHAT is an offline Python command-line chatbot, personal study vault, and everyday engineering toolkit. It runs completely on your own computer inside the terminal with no internet connection, API keys, or cloud accounts required.

## Why I Built DEVCHAT

Most modern AI and study tools stop working when your connection drops, require paid subscriptions, or send your notes to external servers. DEVCHAT keeps everything local, fast, and lightweight.

- 100% Offline: Works anywhere without network access.
- Fast and Lightweight: Runs smoothly on modest hardware and Linux containers such as ChromeOS Flex.
- Private by Design: Study notes, files, and password checks stay on your machine.

## What DEVCHAT Can Do

- Local Knowledge Vault and Study Search: Query local JSON knowledge packs across cybersecurity, networking, Linux and Git cheatsheets, Python, data structures and algorithms, physics, chemistry, English literature, and general knowledge, plus practice with offline quizzes.
- Built-In Networking and Security Utilities: Calculate IPv4 CIDR subnets (/subnet), look up TCP and UDP ports and services (/port), and check password character variety, entropy bits, and estimated crack resistance locally (/pw).
- File Integrity and Text Encoding Tools: Inspect file byte size, MD5, SHA-1, and SHA-256 digests, and Shannon byte entropy (/hash), or convert text across Base64, hex, binary, and URL encoding (/encode).
- Session Note Exporting: Save study summaries and notes atomically as timestamped Markdown files inside data/exports (/export).
- Repository and Vault Checks: Validate JSON packs, catch duplicate tags, and run unit and smoke tests.

## Quick Command Guide

- /find <topic>: Search local JSON knowledge packs (example: /find binary search)
- /subnet <cidr>: Show IPv4 network, broadcast, mask, host count, and range (example: /subnet 10.0.0.0/28)
- /port <num or name>: Look up TCP/UDP ports and default services (example: /port 443)
- /hash <filepath>: Show byte size, Shannon entropy, and MD5, SHA-1, and SHA-256 hashes (example: /hash bot.py)
- /encode <mode> <text>: Encode or decode b64, b64d, hex, hexd, bin, url, and urld (example: /encode b64 hello world)
- /pw <password>: Check character classes, entropy bits, and crack-time estimate (example: /pw MyS3cure!Pass2026)
- /calc <expression>: Evaluate math expressions locally (example: /calc (128 * 4) / 16)
- /export <note>: Save a timestamped Markdown note under data/exports (example: /export Reviewed DNS ports)

## Project Structure

- bot.py: Main CLI entry point and command dispatcher
- src/: Modular Python packages for core logic, commands, and utilities
- data/: JSON knowledge packs (networking, cheatsheets, general) and Markdown exports
- scripts/ and tests/: Repository health checks, unit tests, and vault smoke tests

## Getting Started

1. Clone the repository: git clone https://github.com/Sudaisahmaddurani/offline-cli-chatbot.git
2. Enter the project folder: cd offline-cli-chatbot
3. Start the chatbot: python3 bot.py
4. Run checks and tests: python3 -W error -m py_compile bot.py && python3 -m unittest discover -s tests -v && python3 scripts/check_repo.py

## License

Open-source for personal study, experimentation, and terminal productivity.
