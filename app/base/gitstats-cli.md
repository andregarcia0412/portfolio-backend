# GitStats CLI

## Quick facts

- **What it is:** a lightweight command-line tool that shows GitHub statistics in the terminal: a user's most used programming languages, user profile info and repository info.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Type:** command-line application (CLI), distributed as a Linux package.
- **Started:** April 2026.
- **Main technologies:** C++17, libcurl, nlohmann/json, GitHub GraphQL API, Makefile.
- **Distribution:** AUR package for Arch Linux (`gitstats`) and a `.deb` package for Debian, Ubuntu and Linux Mint.
- **Repository:** https://github.com/andregarcia0412/gitstats-cli

## Summary

GitStats CLI is a small, fast C++ program that queries the GitHub GraphQL API and prints the results straight to the terminal. Its headline feature is the language breakdown of a GitHub user: it walks through all of the user's own repositories, adds up how many bytes of code they wrote in each language, and shows the top 10 languages as percentages. It can also show profile information about a user and details about a specific repository.

It is a single binary with no server or background process: you type a command, it calls the GitHub API, and it prints formatted text.

## Features and commands

```
gitstats <command> [options]
```

| Command | What it does |
|---|---|
| `gitstats help` | Shows the help message with all commands and examples |
| `gitstats user --languages <user>` (or `--langs`) | Top languages of a GitHub user |
| `gitstats languages <user>` | Shortcut for the command above |
| `gitstats user --info <user>` | Profile information of a GitHub user |
| `gitstats repository --info <owner> <repo>` | Information about a repository |
| `gitstats config --set-token <token>` | Saves the GitHub token in the local config file |
| `gitstats config --remove-token` | Removes the saved token |
| `gitstats config --list` | Lists config values |

Examples:

```bash
gitstats config --set-token ghp_xxxxx
gitstats languages torvalds
gitstats user --info torvalds
gitstats repository --info torvalds linux
```

A GitHub personal access token is required, because the GitHub GraphQL API needs authentication.

## How it works

### Architecture

- `main.cpp` creates two services once — `ConfigService` (reads and writes the local token file) and `GithubService` (makes the HTTP calls) — and passes them to the commands. This is manual dependency injection, without any framework.
- Each action is a **command object** that implements a common interface (`ICommand::execute`). Commands are registered in a lookup table (`map<string, function>`) that maps a verb (`user`, `repository`, `config`, `help`, `languages`) to the right command. This is the Command pattern applied to CLI subcommands.
- Commands are grouped by area in the source tree: `commands/user/`, `commands/repository/`, `commands/config/`.

### Why GraphQL instead of REST

Getting a user's language breakdown through the REST API would require listing every repository and then making one extra request per repository to fetch its languages (many round trips and a lot of unused data). With GraphQL, one query shape asks for exactly the fields needed — each repository, whether it is a fork, and its languages with their sizes — through a single endpoint (`https://api.github.com/graphql`).

### The language-distribution algorithm

1. Fetch all repositories **owned** by the user, page by page, using cursor-based pagination.
2. **Skip forks**, so the result measures code the user wrote, not code they copied.
3. Add up the bytes of each language across all repositories.
4. **Exclude "Jupyter Notebook"**, because notebooks are large JSON files that would distort the percentages.
5. Convert the byte totals to percentages, sort them in descending order and show the **top 10**.
6. If the user has no measurable code, return an empty result instead of dividing by zero.

### HTTP and JSON

- HTTP requests are made with **libcurl**; the response body is collected through a libcurl write callback.
- JSON is parsed and built with **nlohmann/json**, a header-only library included in the project.
- The token is sent as an `Authorization: Bearer` header.
- Errors such as "user not found" or "repository not found" are detected from the API response and shown as friendly messages. Optional fields (description, homepage, last push date) are checked before printing, and dates are formatted for display.

### Local configuration

The GitHub token is saved in a small JSON file (`{ "token": "..." }`) created by `gitstats config --set-token`. On Windows it lives under `%APPDATA%`, and on Linux and macOS under the user's home directory. Writing the token creates the file and folders if they do not exist and keeps any other keys in the file.

## Build and packaging

- Built with a hand-written **Makefile** (no CMake). Source files are discovered automatically, object files mirror the source tree, and header dependencies are tracked automatically with the compiler flags `-MMD -MP`, so only the affected files are recompiled.
- Compiler flags: `-std=c++17 -Wall -Wextra`, linked with `-lcurl`.
- **Cross-platform:** the same Makefile builds and installs on Linux, macOS and Windows (MSYS2/MinGW). It produces `bin/gitstats` (or `bin/gitstats.exe` on Windows) and installs to `~/.local/bin` (Unix) or `%USERPROFILE%/AppData/Local/Programs/gitstats` (Windows).
- Targets: `make`, `make install`, `make uninstall`, `make clean`, and a `deb` target.
- The `.deb` package is built by reusing `make install` with a `DESTDIR` staging folder. It declares `libc6` and `libcurl4` as dependencies, so `apt` installs libcurl automatically.
- Published on the **AUR** (Arch User Repository) as `gitstats`.

## Installation

Arch Linux:

```bash
yay -S gitstats
```

Ubuntu / Debian / Linux Mint (version 1.1.0):

```bash
wget https://github.com/andregarcia0412/gitstats-cli/releases/download/v1.1.0/gitstats_1.1.0_amd64.deb
sudo apt install ./gitstats_1.1.0_amd64.deb
```

From source: install a C++17 compiler, make and the libcurl development headers, then run `make` and `./bin/gitstats help`.

## Skills demonstrated

C++17, consuming a GraphQL API, HTTP with libcurl, JSON handling, cursor-based pagination, design patterns (Command pattern, dependency injection), Makefile build systems, cross-platform builds, and Linux packaging and distribution (AUR and .deb).

## Links

- Repository: https://github.com/andregarcia0412/gitstats-cli
- AUR package: https://aur.archlinux.org/packages/gitstats
- .deb release (v1.1.0): https://github.com/andregarcia0412/gitstats-cli/releases/download/v1.1.0/gitstats_1.1.0_amd64.deb
