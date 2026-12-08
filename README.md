# DEVCHAT

**DEVCHAT** is an offline Python CLI chatbot, study vault, and engineering utility toolkit for terminal workflows without relying on external APIs.

## Overview
DEVCHAT combines local JSON knowledge search, offline quizzes, network and security helpers, file integrity checks, encoding utilities, and atomic Markdown note export in a fast local terminal workflow.

## Core Capabilities
- Offline JSON knowledge vault search and quiz recall
- IPv4 CIDR subnet checks (/subnet), port lookups (/port), and password strength checks (/pw)
- File digest and Shannon entropy inspection (/hash) plus base64, hex, binary, and URL conversion (/encode)
- Atomic Markdown session notes under data/exports (/export)
- Automated syntax, unit test, and vault validation checks

## Repository Structure
- bot.py: CLI entry point and command dispatcher
- src/: Modular core, command, and utility packages
- data/: Domain JSON knowledge packs and exported Markdown notes
- scripts/ and tests/: Repository validation and unit test suites

## Verification
Run py_compile, unittest, and scripts/check_repo.py before pushing to main.
